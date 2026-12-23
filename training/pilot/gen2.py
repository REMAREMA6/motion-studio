#!/usr/bin/env python3
"""Batch 2 generators (picture effects). Same contract as gen.py: g(src, t0, rng, out) -> (params, test).
usage: gen2.py SRC_DIR OUT_DIR N_PER_NAME [name ...]   (no names = all batch-2 names)"""
import sys, math
import numpy as np, cv2
import gen
from gen import W, H, FPS, DUR, BASE, encode, luma

N = int(DUR * FPS)


def sat(x):
    mx = x.max(axis=-1); mn = x.min(axis=-1)
    return float(((mx - mn) / np.maximum(mx, 1)).mean())


def lap(x):
    l = luma(x)
    return float(np.mean([cv2.Laplacian(a, cv2.CV_32F).var() for a in l[::6]]))


def small(fr):
    return cv2.resize(luma(fr[None])[0], (112, 63), interpolation=cv2.INTER_AREA)


def corr(a, b):
    a = a - a.mean(); b = b - b.mean()
    d = np.sqrt((a * a).sum() * (b * b).sum())
    return float((a * b).sum() / d) if d > 1e-6 else 0.0


def est_scale(fr, rf):
    a, b = small(fr), small(rf); best = (-2, 1.0)
    for s in np.arange(1.0, 2.01, 0.05):
        w, h = 112 / s, 63 / s; x0, y0 = (112 - w) / 2, (63 - h) / 2
        M = np.float32([[s, 0, -x0 * s], [0, s, -y0 * s]])
        c = corr(a, cv2.warpAffine(b, M, (112, 63), flags=cv2.INTER_LINEAR))
        if c > best[0]: best = (c, float(s))
    return best[1], best[0]


def est_angle(fr, rf):
    a, b = small(fr), small(rf); best = (-2, 0.0)
    for ang in range(-30, 31, 2):
        for s in (1.0, 1.2, 1.4, 1.6):
            M = cv2.getRotationMatrix2D((56, 31.5), ang, s)
            c = corr(a, cv2.warpAffine(b, M, (112, 63)))
            if c > best[0]: best = (c, float(ang))
    return best[1], best[0]


def hv(x):
    l = luma(x)
    h = np.abs(l[:, :, 1:] - l[:, :, :-1]).mean(); v = np.abs(l[:, 1:, :] - l[:, :-1, :]).mean()
    return float(h), float(v)


def shift_series(f):
    g = [a for a in luma(f)]
    out = []
    for i in range(1, len(g)):
        (dx, dy), _ = cv2.phaseCorrelate(g[i - 1].astype(np.float64), g[i].astype(np.float64))
        out.append((dx, dy))
    return np.array(out)


# ------------------------------------------------------------------ colour
def g_saturation(src, t0, rng, out):
    s = rng.uniform(1.9, 2.8)
    encode(f"{BASE},eq=saturation={s:.2f}", src, t0, out)
    return {"s": s}, lambda f, r: sat(f) > 1.35 * sat(r) and sat(r) > 0.08


def g_bw(src, t0, rng, out):
    encode(f"{BASE},hue=s=0", src, t0, out)
    return {}, lambda f, r: sat(f) < 0.03 and sat(r) > 0.06


def g_tint(src, t0, rng, out):
    ch = rng.choice(["red", "green", "blue"]); k = rng.randint(35, 60)
    lut = {"red": f"r=val+{k}", "green": f"g=val+{k}", "blue": f"b=val+{k}"}[ch]
    encode(f"{BASE},format=rgb24,lutrgb={lut}", src, t0, out)
    ci = {"red": 0, "green": 1, "blue": 2}[ch]
    def t(f, r):
        d = f.mean(axis=(0, 1, 2)) - r.mean(axis=(0, 1, 2))
        o = [d[i] for i in range(3) if i != ci]
        return d[ci] > 15 and max(o) < 0.5 * d[ci]
    return {"ch": ch, "k": k}, t


def g_teal_orange(src, t0, rng, out):
    k = rng.uniform(0.35, 0.55)
    encode(f"{BASE},colorbalance=rs={-k:.2f}:bs={k:.2f}:gs={k / 3:.2f}:rh={k:.2f}:bh={-k:.2f}", src, t0, out)
    def t(f, r):
        def rb(x, lo):
            m = x[len(x) // 2]; l = luma(m[None])[0]
            sel = (l < 85) if lo else (l > 150)
            if sel.sum() < 400: return None
            return float((m[..., 2] - m[..., 0])[sel].mean())
        a, b = rb(f, True), rb(r, True); c, d = rb(f, False), rb(r, False)
        if None in (a, b, c, d): return False
        return (a - b) > 10 and (d - c) > 10
    return {"k": k}, t


def g_scurve(src, t0, rng, out):
    k = rng.uniform(0.10, 0.18)
    encode(f"{BASE},curves=all='0/0 0.25/{0.25 - k:.2f} 0.75/{0.75 + k:.2f} 1/1'", src, t0, out)
    return {"k": k}, lambda f, r: luma(f).std() > 1.12 * luma(r).std() and abs(luma(f).mean() - luma(r).mean()) < 14


def g_black_point(src, t0, rng, out):
    lift = rng.random() < 0.5
    if lift:
        v = rng.uniform(0.10, 0.18); vf = f"curves=all='0/{v:.2f} 1/1'"
    else:
        v = rng.uniform(0.12, 0.22); vf = f"curves=all='0/0 {v:.2f}/0 1/1'"
    encode(f"{BASE},{vf}", src, t0, out)
    return {"lift": lift, "v": v}, lambda f, r: abs(np.percentile(luma(f), 2) - np.percentile(luma(r), 2)) > 12


def g_white_point(src, t0, rng, out):
    clip = rng.random() < 0.5
    if clip:
        v = rng.uniform(0.7, 0.82); vf = f"curves=all='0/0 {v:.2f}/1 1/1'"
    else:
        v = rng.uniform(0.7, 0.85); vf = f"curves=all='0/0 1/{v:.2f}'"
    encode(f"{BASE},{vf}", src, t0, out)
    return {"clip": clip, "v": v}, lambda f, r: abs(np.percentile(luma(f), 98) - np.percentile(luma(r), 98)) > 12


def g_high_contrast(src, t0, rng, out):
    c = rng.uniform(1.7, 2.3)
    encode(f"{BASE},eq=contrast={c:.2f}", src, t0, out)
    return {"c": c}, lambda f, r: luma(f).std() > 1.3 * luma(r).std()


def g_sepia(src, t0, rng, out):
    encode(f"{BASE},colorchannelmixer=.393:.769:.189:0:.349:.686:.168:0:.272:.534:.131", src, t0, out)
    def t(f, r):
        m = f.mean(axis=(0, 1, 2))
        return m[0] > m[1] > m[2] and m[2] < 0.85 * m[0] and sat(f) > 0.12 and luma(f).mean() > 25
    return {}, t


def g_duotone(src, t0, rng, out):
    encode(f"{BASE},hue=s=0,format=rgb24,curves=r='0/0.05 1/1':g='0/0.1 1/0.65':b='0/0.45 1/0.25'", src, t0, out)
    def t(f, r):
        m = f[len(f) // 2]; l = luma(m[None])[0]
        lo, hi = l < 70, l > 140
        if lo.sum() < 300 or hi.sum() < 300: return False
        return (m[..., 2] - m[..., 0])[lo].mean() > 20 and (m[..., 0] - m[..., 2])[hi].mean() > 20
    return {}, t


def g_invert(src, t0, rng, out):
    encode(f"{BASE},negate", src, t0, out)
    return {}, lambda f, r: corr(luma(f[24]), luma(r[24])) < -0.6


def exposure_gen(sign):
    def g(src, t0, rng, out):
        s = sign if sign else rng.choice([-1, 1])
        b = rng.uniform(0.2, 0.32) * s
        encode(f"{BASE},eq=brightness={b:.2f}", src, t0, out)
        def t(f, r):
            d = luma(f).mean() - luma(r).mean()
            return d > 22 if s > 0 else d < -22
        return {"b": b}, t
    return g


# ------------------------------------------------------------------ blur / sharpen / mosaic / mirror
def g_gblur(src, t0, rng, out):
    s = rng.uniform(4, 9)
    encode(f"{BASE},gblur=sigma={s:.1f}", src, t0, out)
    return {"sigma": s}, lambda f, r: lap(f) < 0.25 * lap(r) and lap(r) > 15


def g_dblur(src, t0, rng, out):
    s = rng.uniform(14, 28)
    encode(f"{BASE},gblur=sigma={s:.1f}:sigmaV=0.2", src, t0, out)
    def t(f, r):
        hf, vf = hv(f); hr, vr = hv(r)
        return hf < 0.35 * hr and (hf / max(vf, 0.1)) < 0.5 * (hr / max(vr, 0.1)) and hr > 2
    return {"sigma": s}, t


def g_sharpen(src, t0, rng, out):
    a = rng.uniform(2.2, 3.5)
    encode(f"{BASE},unsharp=7:7:{a:.1f}:7:7:0", src, t0, out)
    return {"a": a}, lambda f, r: lap(f) > 1.5 * lap(r) and lap(r) > 8


def g_mosaic(src, t0, rng, out):
    b = rng.choice([12, 16, 20])
    encode(f"{BASE},scale={W // b}:{H // b}:flags=area,scale={W}:{H}:flags=neighbor", src, t0, out)
    def t(f, r):
        l = luma(f[24]); within = np.abs(l[:, 1:] - l[:, :-1])
        mask = np.ones(W - 1, bool); mask[b - 1::b] = False
        return within[:, mask].mean() < 0.35 * np.abs(luma(r[24])[:, 1:] - luma(r[24])[:, :-1])[:, mask].mean() + 0.6
    return {"b": b}, t


def g_mirror(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[a]crop={W // 2}:{H}:0:0[l];[b]crop={W // 2}:{H}:0:0,hflip[m];[l][m]hstack[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        l = luma(f[24]); left, right = l[:, :W // 2], l[:, W // 2:][:, ::-1]
        lr = luma(r[24]); rl, rr = lr[:, :W // 2], lr[:, W // 2:][:, ::-1]
        return corr(left, right) > 0.9 and corr(rl, rr) < 0.8
    return {}, t


# ------------------------------------------------------------------ zoom / transform
def g_punch_in(src, t0, rng, out):
    a = rng.uniform(1.0, 1.7); s = rng.uniform(1.35, 1.7)
    fc = (f"[0:v]{BASE},split=2[a][b];[a]trim=0:{a:.2f},setpts=PTS-STARTPTS[v1];"
          f"[b]trim={a:.2f}:{DUR + 0.2},setpts=PTS-STARTPTS,crop=iw/{s:.2f}:ih/{s:.2f},scale={W}:{H}[v2];[v1][v2]concat=n=2:v=1:a=0[v]")
    encode(fc, src, t0, out, fc=True, af=None)
    def t(f, r):
        i0, i1 = 2, N - 3
        s0, c0 = est_scale(f[i0], r[i0]); s1, c1 = est_scale(f[i1], r[i1])
        return s0 < 1.1 and s1 > 1.25 and c1 > 0.5
    return {"a": a, "s": s}, t


def g_creep(src, t0, rng, out):
    z = rng.uniform(0.18, 0.3)
    encode(f"{BASE},zoompan=z='1+{z:.2f}*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}", src, t0, out)
    def t(f, r):
        s0, _ = est_scale(f[2], r[2]); sm, _ = est_scale(f[N // 2], r[N // 2]); s1, c1 = est_scale(f[N - 3], r[N - 3])
        return s0 < 1.08 and s1 > 1.12 and s0 <= sm + 0.05 <= s1 + 0.1 and c1 > 0.5
    return {"z": z}, t


def g_zoom_pulse(src, t0, rng, out):
    a = rng.uniform(0.8, 1.6); z = rng.uniform(0.2, 0.32)
    expr = f"1+{z:.2f}*max(0,sin(PI*min(max(on/{FPS}-{a:.2f},0)/0.5,1)))"
    encode(f"{BASE},zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}", src, t0, out)
    def t(f, r):
        ip = int((a + 0.25) * FPS)
        s0, _ = est_scale(f[2], r[2]); sp, cp = est_scale(f[ip], r[ip]); s1, _ = est_scale(f[N - 3], r[N - 3])
        return s0 < 1.08 and sp > 1.15 and s1 < 1.1 and cp > 0.5
    return {"a": a, "z": z}, t


def g_scale_down(src, t0, rng, out):
    e = rng.uniform(0.5, 0.7)
    fc = (f"[0:v]{BASE},scale=w='2*trunc({W}*(1-(1-{e:.2f})*min(t/2.0,1))/2)':h='2*trunc({H}*(1-(1-{e:.2f})*min(t/2.0,1))/2)':eval=frame[s];"
          f"color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5}[k];[k][s]overlay=x='(W-w)/2':y='(H-h)/2':shortest=1[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        def frac(x): return float((luma(x[None])[0] > 8).mean())
        return frac(f[1]) > 0.8 and frac(f[N - 2]) < 0.6 and frac(r[N - 2]) > 0.8
    return {"end": e}, t


def g_rotation(src, t0, rng, out):
    ang = rng.choice([-1, 1]) * rng.uniform(12, 25)
    encode(f"{BASE},rotate=a='{math.radians(ang):.4f}*min(t/2.0,1)':fillcolor=black:ow={W}:oh={H}", src, t0, out)
    def t(f, r):
        a0, _ = est_angle(f[2], r[2]); a1, c1 = est_angle(f[N - 3], r[N - 3])
        return abs(a0) <= 4 and abs(a1) >= 8 and c1 > 0.4
    return {"deg": ang}, t


def g_canted(src, t0, rng, out):
    ang = rng.choice([-1, 1]) * rng.uniform(9, 16)
    r_ = math.radians(abs(ang)); s = math.cos(r_) + (W / H) * math.sin(r_)
    encode(f"{BASE},rotate=a={math.radians(ang):.4f}:fillcolor=black:ow={W}:oh={H},scale=iw*{s:.3f}:ih*{s:.3f},crop={W}:{H}", src, t0, out)
    def t(f, r):
        a, c = est_angle(f[24], r[24]); a0, _ = est_angle(r[24], r[24])
        return abs(a) >= 6 and c > 0.4 and abs(a0) <= 2
    return {"deg": ang}, t


def g_translate(src, t0, rng, out):
    d = rng.uniform(1.0, 1.5)
    fc = f"[0:v]{BASE},pad={2 * W}:{H}:{W // 2}:0:black,crop={W}:{H}:x='{W // 2}*min(t/{d:.2f},1)':y=0[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        def blackcols(x):
            return float((luma(x[None])[0].mean(axis=0) < 6).mean())
        return blackcols(f[1]) > 0.25 and blackcols(f[N - 2]) < 0.03 and blackcols(r[1]) < 0.05
    return {"d": d}, t


def g_wipe_on(src, t0, rng, out):
    d = rng.uniform(1.0, 1.6)
    fc = (f"[0:v]{BASE}[v0];color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5}[k];"
          f"[v0][k]overlay=x='W*min(t/{d:.2f},1)':y=0:shortest=1[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        def edge(x):
            c = luma(x[None])[0].mean(axis=0)
            on = c > 8
            return float(on.mean()), bool(on[: max(1, int(on.sum()))].mean() > 0.8)
        e1, _ = edge(f[2]); e2, ok2 = edge(f[int(d * FPS * 0.5)]); e3, _ = edge(f[N - 2])
        return e1 < 0.2 and 0.25 < e2 < 0.8 and e3 > 0.93 and e1 < e2 < e3
    return {"d": d}, t


# ------------------------------------------------------------------ flashes, fades, transitions
def g_flash(src, t0, rng, out):
    a = rng.uniform(0.9, 2.0)
    encode(f"{BASE},eq=brightness=1:enable='between(t,{a:.2f},{a + 0.07:.2f})'", src, t0, out)
    def t(f, r):
        L = luma(f).mean(axis=(1, 2)); bright = np.where(L > 235)[0]
        return 1 <= len(bright) <= 3 and L[:int(a * FPS) - 1].max() < 225 and L[-5:].max() < 225
    return {"a": a}, t


def g_fade_white(src, t0, rng, out):
    d = rng.uniform(0.8, 1.6)
    encode(f"{BASE},fade=t=out:st={DUR - d:.2f}:d={d:.2f}:color=white", src, t0, out, af=f"afade=t=out:st={DUR - d:.2f}:d={d:.2f}")
    def t(f, r):
        L = luma(f).mean(axis=(1, 2))
        return L[-1] > 235 and L[0] < 215 and L[0] > 0.7 * luma(r[0:1]).mean()
    return {"d": d}, t


def g_whip(src, t0, rng, out):
    a = rng.uniform(1.0, 1.6); sg = rng.uniform(40, 70)
    bw = 0.3
    fc = (f"[0:v]{BASE},split=2[a][b];"
          f"[a]trim=0:{a + bw / 2:.2f},setpts=PTS-STARTPTS,gblur=sigma={sg:.0f}:sigmaV=0.3:enable='gte(t,{a - bw / 2:.2f})'[v1];"
          f"[b]trim={a + 0.7:.2f}:{DUR + 1.2},setpts=PTS-STARTPTS,gblur=sigma={sg:.0f}:sigmaV=0.3:enable='lte(t,{bw / 2:.2f})'[v2];"
          f"[v1][v2]concat=n=2:v=1:a=0[v]")
    encode(fc, src, t0, out, fc=True, af=None, extra_in_dur=DUR + 1.3)
    def t(f, r):
        hs = np.array([hv(f[i:i + 1])[0] for i in range(len(f))]); vs = np.array([hv(f[i:i + 1])[1] for i in range(len(f))])
        ratio = hs / np.maximum(vs, 0.3)
        i = int(a * FPS); seg = ratio[max(0, i - 3): i + 3]
        base = np.median(ratio[:4].tolist() + ratio[-4:].tolist())
        return seg.min() < 0.45 * base and vs[max(0, i - 3): i + 3].max() > 0.4 * np.median(vs)
    return {"a": a, "sigma": sg}, t


def g_light_leak(src, t0, rng, out):
    p = rng.uniform(1.0, 2.0); w = rng.uniform(0.5, 0.8)
    col = rng.choice(["0xFF7A18", "0xFFB347", "0xFF4D6D"])
    fc = (f"[0:v]{BASE},format=gbrp[v0];gradients=s={W}x{H}:c0={col}:c1=0x000000:x0=0:y0={H // 2}:x1={W}:y1={H // 2}:r={FPS}:d={DUR + 0.5}:speed=0.0001,format=gbrp,"
          f"fade=t=in:st={p - w:.2f}:d={w:.2f},fade=t=out:st={p:.2f}:d={w:.2f}[k];[v0][k]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = f - r[: len(f)]
        i = int(p * FPS)
        peak = d[max(0, i - 2): i + 3, :, :, 0].mean()
        return peak > 14 and d[0].mean() < 3 and d[-1].mean() < 4 and peak > d[max(0, i - 2): i + 3, :, :, 2].mean() + 6
    return {"p": p, "col": col}, t


def g_shake(src, t0, rng, out):
    m = rng.randint(10, 16)
    encode(f"{BASE},crop={W - 2 * m}:{H - 2 * m}:x='{m}+{m}*sin(43*t)':y='{m}+{m}*cos(57*t)',scale={W}:{H}", src, t0, out)
    def t(f, r):
        sf = shift_series(f); sr = shift_series(r)
        return np.abs(sf).std() > 3.0 and np.abs(sf).std() > 3 * np.abs(sr).std() + 0.5
    return {"m": m}, t


def g_strobe(src, t0, rng, out):
    hz = rng.choice([6, 8, 10])
    encode(f"{BASE},eq=brightness=-1:enable='lt(mod(t*{hz},1),0.5)'", src, t0, out)
    def t(f, r):
        L = luma(f).mean(axis=(1, 2)); dark = L < 12
        flips = int(np.abs(np.diff(dark.astype(int))).sum())
        return 0.3 < dark.mean() < 0.65 and flips >= 2 * hz * 2
    return {"hz": hz}, t


def g_trails(src, t0, rng, out):
    k = rng.choice([6, 8, 10])
    encode(f"{BASE},tmix=frames={k}", src, t0, out)
    def t(f, r):
        df = np.abs(np.diff(luma(f), axis=0)).mean(); dr = np.abs(np.diff(luma(r), axis=0)).mean()
        return dr > 1.5 and df < 0.7 * dr
    return {"k": k}, t


def alias(fn):
    return fn


GEN2 = {
    "saturation": g_saturation, "black and white": g_bw, "tint": g_tint, "teal and orange": g_teal_orange, "S-curve": g_scurve,
    "black point": g_black_point, "white point": g_white_point, "high contrast": g_high_contrast, "sepia": g_sepia, "duotone": g_duotone,
    "invert": g_invert, "overexposure": exposure_gen(1), "underexposure": exposure_gen(-1), "exposure": exposure_gen(0),
    "gaussian blur": g_gblur, "directional blur": g_dblur, "sharpen": g_sharpen, "mosaic": g_mosaic, "mirror effect": g_mirror,
    "punch-in": g_punch_in, "creeping zoom": g_creep, "zoom pulse": g_zoom_pulse, "scale": g_scale_down, "rotation": g_rotation,
    "canted frame": g_canted, "position/translation": g_translate, "wipe-on": g_wipe_on, "flash frame": g_flash, "fade to white": g_fade_white,
    "whip-pan transition": g_whip, "swish transition": g_whip, "light leak transition": g_light_leak, "light leak": g_light_leak,
    "screen shake": g_shake, "strobe": g_strobe, "motion trails": g_trails, "echo/trails": g_trails,
    "fade to black": gen.g_fade_out, "fade from black": gen.g_fade_in, "RGB split": gen.g_chroma, "film grain overlay": gen.g_grain,
}

if __name__ == "__main__":
    gen.GEN.update(GEN2)
    if len(sys.argv) < 5:
        sys.argv += list(GEN2)
    gen.main()
