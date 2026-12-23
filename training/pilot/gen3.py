#!/usr/bin/env python3
"""Batch 3 generators (round 2 names). Same contract as gen.py / gen2.py: g(src, t0, rng, out) -> (params, test).
usage: gen3.py SRC_DIR OUT_DIR N_PER_NAME [name ...]"""
import sys, os, math, glob, subprocess
import numpy as np, cv2
import gen, gen2
from gen import W, H, FPS, DUR, BASE, encode, luma, run, frames, src_ref, probe_dur
from gen2 import sat, lap, hv, small, corr, est_scale, est_angle, shift_series

N = int(DUR * FPS)


def mid(f): return f[len(f) // 2]
def p(x, q): return float(np.percentile(luma(x), q))


# ---------------------------------------------------------------- two-clip transitions (xfade)
def pick2(src, rng):
    files = sorted(glob.glob(os.path.join(os.path.dirname(src), "*.mp4"))); files = [f for f in files if os.path.basename(f) != os.path.basename(src)]
    s2 = files[rng.randrange(len(files))]; t2 = rng.uniform(0.0, max(probe_dur(s2) - 3.3, 0.05)); return s2, t2


def xfade_gen(kind, dmin=0.6, dmax=1.0):
    def g(src, t0, rng, out):
        a = rng.uniform(0.9, 1.3); d = rng.uniform(dmin, dmax); s2, t2 = pick2(src, rng)
        fc = (f"[0:v]{BASE},trim=0:{a + d + 0.1:.2f},setpts=PTS-STARTPTS[v0];[1:v]{BASE},trim=0:{DUR - a + 0.4:.2f},setpts=PTS-STARTPTS[v1];"
              f"[v0][v1]xfade=transition={kind}:duration={d:.2f}:offset={a:.2f}[v]")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{a + d + 0.3:.2f}", "-i", src, "-ss", f"{t2:.3f}", "-t", f"{DUR - a + 0.7:.2f}", "-i", s2,
               "-filter_complex", fc, "-map", "[v]", "-an", "-t", f"{DUR:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", out]
        run(cmd)
        r2 = src_ref(s2, t2)
        def t(f, r):
            ia = int(a * FPS); ib = int((a + d) * FPS)
            pre = np.mean([corr(luma(f[i]), luma(r[i])) for i in range(2, max(3, ia - 2), 3)])
            post = np.mean([corr(luma(f[i]), luma(r2[i - ia])) for i in range(ib + 2, N - 1, 3) if 0 <= i - ia < len(r2)])
            im = int((a + d / 2) * FPS)
            differs = np.abs(luma(f[im]) - luma(r[im])).mean() > 4 and np.abs(luma(f[im]) - luma(r2[im - ia])).mean() > 4
            clipdiff = np.abs(luma(r[ib]) - luma(r2[ib - ia])).mean() > 12
            return pre > 0.9 and post > 0.9 and differs and clipdiff
        return {"a": a, "d": d, "kind": kind, "src2": os.path.basename(s2)}, t
    return g


# ---------------------------------------------------------------- reveals from / to black with geq masks
def geq_reveal(cond):
    return (f"geq=lum='if({cond},lum(X,Y),16)':cb='if({cond},cb(X,Y),128)':cr='if({cond},cr(X,Y),128)'")


def g_iris_in(src, t0, rng, out):
    d = rng.uniform(1.0, 1.6)
    encode(f"{BASE}," + geq_reveal(f"lte(hypot(X-W/2,Y-H/2),hypot(W/2,H/2)*min(T/{d:.2f},1))"), src, t0, out)
    def t(f, r):
        def dark(x): return float((luma(x[None])[0] < 22).mean())
        c = luma(f[int(d * FPS * 0.45)][None])[0]
        return dark(f[1]) > 0.9 and dark(f[N - 2]) < 0.1 and c[H // 2 - 10: H // 2 + 10, W // 2 - 10: W // 2 + 10].mean() > 25 and c[:12, :12].mean() < 25
    return {"d": d}, t


def g_iris_out(src, t0, rng, out):
    a = rng.uniform(0.6, 1.0); d = rng.uniform(1.0, 1.5)
    encode(f"{BASE}," + geq_reveal(f"lte(hypot(X-W/2,Y-H/2),hypot(W/2,H/2)*max(1-max(T-{a:.2f},0)/{d:.2f},0))"), src, t0, out)
    def t(f, r):
        def dark(x): return float((luma(x[None])[0] < 22).mean())
        return dark(f[1]) < 0.1 and dark(f[N - 2]) > 0.9
    return {"a": a, "d": d}, t


def g_barn(src, t0, rng, out):
    d = rng.uniform(1.0, 1.6)
    encode(f"{BASE}," + geq_reveal(f"lt(abs(X-W/2),W/2*min(T/{d:.2f},1))"), src, t0, out)
    def t(f, r):
        def dark(x): return float((luma(x[None])[0] < 22).mean())
        m = luma(f[int(d * FPS * 0.5)][None])[0]
        return dark(f[1]) > 0.9 and dark(f[N - 2]) < 0.1 and m[:, W // 2 - 20: W // 2 + 20].mean() > 25 and m[:, :25].mean() < 25 and m[:, -25:].mean() < 25
    return {"d": d}, t


def g_radial(src, t0, rng, out):
    d = rng.uniform(1.2, 1.8)
    encode(f"{BASE}," + geq_reveal(f"lte(mod(atan2(Y-H/2,X-W/2)+PI/2+2*PI,2*PI),2*PI*min(T/{d:.2f},1))"), src, t0, out)
    def t(f, r):
        def dark(x): return float((luma(x[None])[0] < 22).mean())
        dm = dark(f[int(d * FPS * 0.5)])
        return dark(f[1]) > 0.9 and dark(f[N - 2]) < 0.1 and 0.3 < dm < 0.7
    return {"d": d}, t


# ---------------------------------------------------------------- colour flashes / film burn
def screen_flash(col, p_, w):
    return (f"[0:v]{BASE},format=gbrp[v0];color=c={col}:s={W}x{H}:r={FPS}:d={DUR + 0.5},format=gbrp,"
            f"fade=t=in:st={p_ - w:.2f}:d={w:.2f},fade=t=out:st={p_:.2f}:d={w:.2f}[k];[v0][k]blend=all_mode=screen:shortest=1,format=yuv420p[v]")


def g_film_burn(src, t0, rng, out):
    p_ = rng.uniform(1.0, 2.0); w = rng.uniform(0.35, 0.6); col = rng.choice(["0xFF7A18", "0xFFA040", "0xFF5A20"])
    fc = (f"[0:v]{BASE},format=gbrp[v0];gradients=s={W}x{H}:c0={col}:c1=0xFFE0A0:x0=0:y0=0:x1={W}:y1={H}:r={FPS}:d={DUR + 0.5}:speed=0.0001,format=gbrp,"
          f"fade=t=in:st={p_ - w:.2f}:d={w:.2f},fade=t=out:st={p_:.2f}:d={w:.2f}[k];[v0][k]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = f - r[: len(f)]; i = int(p_ * FPS)
        pk = d[max(0, i - 1): i + 2].mean(axis=(0, 1, 2))
        return pk[0] > 70 and pk[0] > pk[2] + 20 and d[0].mean() < 3 and d[-1].mean() < 4
    return {"p": p_, "col": col}, t


def g_colour_flash(src, t0, rng, out):
    p_ = rng.uniform(1.0, 2.0); col = rng.choice(["0xFF0040", "0x00C8FF", "0xFFD000", "0x60FF40"])
    encode(screen_flash(col, p_, 0.18), src, t0, out, fc=True)
    c = [int(col[2:4], 16), int(col[4:6], 16), int(col[6:8], 16)]; dom = int(np.argmax(c))
    def t(f, r):
        d = f - r[: len(f)]; i = int(p_ * FPS)
        pk = d[max(0, i - 1): i + 2].mean(axis=(0, 1, 2))
        return pk.max() > 60 and int(np.argmax(pk)) == dom and d[0].mean() < 3 and d[-1].mean() < 4
    return {"p": p_, "col": col}, t


# ---------------------------------------------------------------- colour treatment
def g_bleach(src, t0, rng, out):
    s = rng.uniform(0.35, 0.55); c = rng.uniform(1.25, 1.5)
    encode(f"{BASE},eq=saturation={s:.2f}:contrast={c:.2f}", src, t0, out)
    return {"s": s, "c": c}, lambda f, r: sat(f) < 0.65 * sat(r) and luma(f).std() > 1.12 * luma(r).std() and sat(r) > 0.1


def g_cross(src, t0, rng, out):
    encode(f"{BASE},curves=r='0/0 0.5/0.64 1/1':g='0/0 0.5/0.52 1/1':b='0/0.14 0.5/0.42 1/0.82'", src, t0, out)
    def t(f, r):
        l = luma(mid(f)[None])[0]; lr = luma(mid(r)[None])[0]
        lo, hi = l < 90, l > 150
        if lo.sum() < 400 or hi.sum() < 400: return False
        d = mid(f) - mid(r)
        return d[..., 2][lo].mean() > 8 and (d[..., 0] - d[..., 2])[hi].mean() > 10
    return {}, t


def g_faded(src, t0, rng, out):
    v = rng.uniform(0.10, 0.16); s = rng.uniform(0.55, 0.75)
    encode(f"{BASE},curves=all='0/{v:.2f} 1/1',eq=saturation={s:.2f}", src, t0, out)
    return {"lift": v, "s": s}, lambda f, r: p(f, 2) > p(r, 2) + 14 and sat(f) < 0.85 * sat(r)


def g_matte(src, t0, rng, out):
    v = rng.uniform(0.07, 0.12); h = rng.uniform(0.90, 0.94)
    encode(f"{BASE},curves=all='0/{v:.2f} 1/{h:.2f}'", src, t0, out)
    return {"lift": v, "hi": h}, lambda f, r: p(f, 2) > p(r, 2) + 9 and p(f, 98) < p(r, 98) - 7


def g_mono(src, t0, rng, out):
    col = rng.choice([(0.35, 0.8, 1.0), (1.0, 0.7, 0.35), (0.5, 1.0, 0.5)])
    encode(f"{BASE},hue=s=0,format=rgb24,colorchannelmixer=rr={col[0]}:gg={col[1]}:bb={col[2]}", src, t0, out)
    def t(f, r):
        m = mid(f).reshape(-1, 3); l = m.mean(axis=1)
        c = [corr(m[:, i].astype(np.float64), m[:, 1].astype(np.float64)) for i in (0, 2)]
        return min(c) > 0.97 and abs(m[:, 0].mean() - m[:, 2].mean()) > 12
    return {"mix": col}, t


def g_solarize(src, t0, rng, out):
    th = rng.randint(110, 150)
    encode(f"{BASE},lutyuv=y='if(gt(val\\,{th})\\,255-val\\,val)'", src, t0, out)
    def t(f, r):
        a, b = luma(mid(f)[None])[0], luma(mid(r)[None])[0]; hi = b > th + 40
        return hi.sum() > 500 and (a[hi] < 255 - th).mean() > 0.9 and np.abs(a[~(b > th)] - b[~(b > th)]).mean() < 8
    return {"th": th}, t


def g_threshold(src, t0, rng, out):
    th = rng.randint(100, 150)
    encode(f"{BASE},lutyuv=y='if(gt(val\\,{th})\\,235\\,16)':u=128:v=128", src, t0, out)
    def t(f, r):
        l = luma(mid(f)[None])[0]
        return float(((l < 40) | (l > 215)).mean()) > 0.94 and 0.08 < float((l > 128).mean()) < 0.92
    return {"th": th}, t


def g_tritone(src, t0, rng, out):
    encode(f"{BASE},hue=s=0,format=rgb24,curves=r='0/0.05 0.5/0.85 1/1':g='0/0 0.5/0.25 1/0.8':b='0/0.4 0.5/0.35 1/0.15'", src, t0, out)
    def t(f, r):
        m = mid(f).astype(np.float32); l = luma(mid(r)[None])[0]
        zones = [(l < 60, lambda m: (m[..., 2] - m[..., 0]), 25), ((l > 100) & (l < 160), lambda m: (m[..., 0] - m[..., 1]), 20), (l > 190, lambda m: (m[..., 0] - m[..., 2]), 20)]
        ok = [fn(m)[z].mean() > th for z, fn, th in zones if z.sum() >= 300]
        return len(ok) >= 2 and all(ok)
    return {}, t


# ---------------------------------------------------------------- texture looks
def chan_shift(f, r, c):
    a = f[len(f) // 2][..., c].astype(np.float32); b = r[len(r) // 2][..., c].astype(np.float32)
    return max(range(-8, 9), key=lambda s: corr(a[:, 10:-10], np.roll(b, s, axis=1)[:, 10:-10]))


def resid(x):
    l = luma(x).astype(np.float32); return float(np.mean([np.abs(l[i] - cv2.GaussianBlur(l[i], (0, 0), 1.5)).mean() for i in range(0, len(l), 6)]))


def g_vhs(src, t0, rng, out):
    encode(f"{BASE},format=rgb24,rgbashift=rh=-4:bh=4,noise=alls=34:allf=t,gblur=sigma=0.7,eq=saturation=1.25:contrast=0.92", src, t0, out)
    def t(f, r):
        sr, sb = chan_shift(f, r, 0), chan_shift(f, r, 2)
        return sr * sb < 0 and abs(sr - sb) >= 4
    return {}, t


def scan_ratio(x, per):
    l = luma(x).mean(axis=(0, 2)); rows = np.arange(len(l)) % per == 0
    return float(l[rows].mean() / max(l[~rows].mean(), 1))


def g_scanlines(src, t0, rng, out):
    per = rng.choice([3, 4]); k = rng.uniform(0.5, 0.65)
    encode(f"{BASE},geq=lum='if(mod(Y\\,{per})\\,lum(X,Y)\\,lum(X,Y)*{k:.2f})':cb='cb(X,Y)':cr='cr(X,Y)'", src, t0, out)
    return {"per": per, "k": k}, lambda f, r: scan_ratio(f, per) < 0.9 and scan_ratio(r, per) > 0.96


def g_crt(src, t0, rng, out):
    encode(f"{BASE},lenscorrection=k1=-0.16:k2=-0.05,geq=lum='if(mod(Y\\,3)\\,lum(X,Y)\\,lum(X,Y)*0.6)':cb='cb(X,Y)':cr='cr(X,Y)',vignette=a=0.5", src, t0, out)
    def t(f, r):
        l = luma(f).mean(axis=0); lr = luma(r).mean(axis=0)
        corner = lambda a: np.concatenate([a[:25, :25].ravel(), a[-25:, :25].ravel(), a[:25, -25:].ravel(), a[-25:, -25:].ravel()]).mean() / max(a[H // 3: 2 * H // 3, W // 3: 2 * W // 3].mean(), 1)
        return scan_ratio(f, 3) < 0.92 and corner(l) < 0.75 * corner(lr)
    return {}, t


def g_static(src, t0, rng, out):
    o = rng.uniform(0.4, 0.6)
    fc = (f"[0:v]{BASE}[a];nullsrc=s={W}x{H}:r={FPS},geq=lum='random(1)*255':cb=128:cr=128[n];[a][n]blend=all_mode=normal:all_opacity={o:.2f}:shortest=1[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        def hf(x): l = luma(x); return np.abs(l[:, 1:, :] - l[:, :-1, :]).mean()
        return hf(f) > 3 * hf(r) + 5 and corr(luma(mid(f)), luma(mid(r))) > 0.25
    return {"o": o}, t


def g_dust(src, t0, rng, out):
    k = rng.uniform(0.0008, 0.0016)
    encode(f"{BASE},geq=lum='if(lt(random(1)\\,{k:.4f})\\,235\\,lum(X,Y))':cb='cb(X,Y)':cr='cr(X,Y)'", src, t0, out)
    def t(f, r):
        d = luma(f) - luma(r[: len(f)]); sp = (d > 60).mean(axis=(1, 2))
        return 0.0003 < sp.mean() < 0.01 and (sp > 0).mean() > 0.9
    return {"k": k}, t


# ---------------------------------------------------------------- layouts
def g_tile(src, t0, rng, out):
    n = 2
    encode(f"{BASE},split=4[a][b][c][d];[a]scale={W // 2}:{H // 2}[a1];[b]scale={W // 2}:{H // 2}[b1];[c]scale={W // 2}:{H // 2}[c1];[d]scale={W // 2}:{H // 2}[d1];[a1][b1]hstack[t];[c1][d1]hstack[bm];[t][bm]vstack[v]", src, t0, out, fc=True)
    def t(f, r):
        l = luma(mid(f)); q = [l[:H // 2, :W // 2], l[:H // 2, W // 2:], l[H // 2:, :W // 2], l[H // 2:, W // 2:]]
        rs = cv2.resize(luma(mid(r)), (W // 2, H // 2), interpolation=cv2.INTER_AREA)
        return min(corr(a_, rs) for a_ in q) > 0.9 and corr(l, luma(mid(r))) < 0.85
    return {}, t


def g_split(src, t0, rng, out):
    s2, t2 = pick2(src, rng)
    fc = (f"[0:v]{BASE},crop={W // 2}:{H}:{W // 4}:0[l];[1:v]{BASE},crop={W // 2}:{H}:{W // 4}:0[r];[l][r]hstack[v]")
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{DUR + 0.2:.2f}", "-i", src, "-ss", f"{t2:.3f}", "-t", f"{DUR + 0.2:.2f}", "-i", s2,
           "-filter_complex", fc, "-map", "[v]", "-an", "-t", f"{DUR:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", out]
    run(cmd); r2 = src_ref(s2, t2)
    def t(f, r):
        i = 24; L, Rr = luma(f[i]), luma(f[i])
        l_ref = luma(r[i])[:, W // 4: 3 * W // 4]; r_ref = luma(r2[i])[:, W // 4: 3 * W // 4]
        return corr(L[:, : W // 2], l_ref) > 0.9 and corr(L[:, W // 2:], r_ref) > 0.9 and corr(l_ref, r_ref) < 0.6
    return {"src2": os.path.basename(s2)}, t


def g_double_exp(src, t0, rng, out):
    s2, t2 = pick2(src, rng)
    fc = f"[0:v]{BASE}[a];[1:v]{BASE}[b];[a][b]blend=all_mode=average[v]"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{DUR + 0.2:.2f}", "-i", src, "-ss", f"{t2:.3f}", "-t", f"{DUR + 0.2:.2f}", "-i", s2,
           "-filter_complex", fc, "-map", "[v]", "-an", "-t", f"{DUR:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", out]
    run(cmd); r2 = src_ref(s2, t2)
    def t(f, r):
        i = 24; avg = 0.5 * (luma(r[i]) + luma(r2[i]))
        return corr(luma(f[i]), avg) > 0.93 and corr(luma(f[i]), luma(r[i])) < 0.9 and corr(luma(r[i]), luma(r2[i])) < 0.7
    return {"src2": os.path.basename(s2)}, t


def g_bgfill(src, t0, rng, out):
    fc = (f"[0:v]{BASE},split=2[a][b];[a]gblur=sigma=14,eq=brightness=-0.08[bg];[b]crop=ih*9/16:ih:(iw-ih*9/16)/2:0[fg];[bg][fg]overlay=(W-w)/2:0[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        fw = int(H * 9 / 16); x0 = (W - fw) // 2
        l, lr = luma(mid(f)), luma(mid(r))
        centre_ok = corr(l[:, x0 + 6: x0 + fw - 6], lr[:, x0 + 6: x0 + fw - 6]) > 0.88
        side = l[:, : x0 - 6]; side_ref = lr[:, : x0 - 6]
        return centre_ok and side.mean() > 12 and float(np.abs(cv2.Laplacian(side.astype(np.float32), cv2.CV_32F)).mean()) < 0.5 * float(np.abs(cv2.Laplacian(side_ref.astype(np.float32), cv2.CV_32F)).mean()) + 0.3
    return {}, t


def g_pillar(src, t0, rng, out):
    k = rng.uniform(0.7, 0.8); w = int(W * k) // 2 * 2
    encode(f"{BASE},scale={w}:{H},pad={W}:{H}:{(W - w) // 2}:0:black", src, t0, out)
    def t(f, r):
        l = luma(f).mean(axis=0); b = (W - w) // 2
        return l[:, : b - 4].mean() < 6 and l[:, W - b + 4:].mean() < 6 and l[:, b + 10: W - b - 10].mean() > 18
    return {"k": k}, t


# ---------------------------------------------------------------- time
def g_boomerang(src, t0, rng, out):
    h = DUR / 2
    fc = f"[0:v]{BASE},trim=0:{h:.2f},setpts=PTS-STARTPTS,split=2[a][b];[b]reverse[c];[a][c]concat=n=2:v=1:a=0[v]"
    encode(fc, src, t0, out, fc=True, af=None)
    def t(f, r):
        n = len(f); e = np.mean([np.abs(luma(f[i]) - luma(f[n - 1 - i])).mean() for i in range(4, n // 2, 4)])
        er = np.mean([np.abs(luma(r[i]) - luma(r[n - 1 - i])).mean() for i in range(4, n // 2, 4)])
        return e < 2.5 and er > 1.8 * e + 1.0
    return {}, t


def g_speed_up(src, t0, rng, out):
    k = rng.uniform(1.8, 2.0) if False else rng.uniform(1.35, 1.4)
    encode(f"setpts=PTS/{k:.2f},{BASE}", src, t0, out, extra_in_dur=DUR * k + 0.2)
    def t(f, r):
        df = np.abs(np.diff(luma(f), axis=0)).mean(); dr = np.abs(np.diff(luma(r), axis=0)).mean()
        return dr > 1.2 and df > 1.2 * dr
    return {"k": k}, t


def g_ultra_slow(src, t0, rng, out):
    k = rng.uniform(3.0, 4.0)
    encode(f"setpts={k:.2f}*PTS,{BASE},minterpolate=fps={FPS}:mi_mode=blend", src, t0, out, extra_in_dur=DUR / k + 0.2, af=None)
    def t(f, r):
        df = np.abs(np.diff(luma(f), axis=0)).mean(); dr = np.abs(np.diff(luma(r), axis=0)).mean()
        return dr > 1.2 and df < 0.55 * dr
    return {"k": k}, t


def dup_gen(kmin, kmax):
    def g(src, t0, rng, out):
        k = rng.randint(kmin, kmax)
        encode(f"{BASE},fps={FPS / k:.3f},fps={FPS}", src, t0, out)
        def t(f, r):
            d = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2)); dr = np.abs(np.diff(luma(r), axis=0)).mean(axis=(1, 2))
            return float((d < 0.6).mean()) > 0.5 * (1 - 1 / k) + 0.05 and float((dr < 0.6).mean()) < 0.35
        return {"k": k}, t
    return g


def g_stutter(src, t0, rng, out):
    a = rng.uniform(0.8, 1.4); reps = rng.randint(3, 5)
    encode(f"{BASE},loop=loop={reps}:size=3:start={int(a * FPS)}", src, t0, out)
    def t(f, r):
        i0 = int(a * FPS); seg = luma(f[i0: i0 + 3 + 3 * reps])
        if len(seg) < 3 * reps: return False
        eq = [np.abs(seg[i] - seg[i + 3]).mean() for i in range(0, 3 * (reps - 1))]
        return max(eq) < 1.0 and np.abs(luma(r[i0]) - luma(r[i0 + 1])).mean() > 0.05
    return {"a": a, "reps": reps}, t


# ---------------------------------------------------------------- camera / lens
def g_lens_dist(src, t0, rng, out):
    k = rng.uniform(-0.6, -0.45)
    encode(f"{BASE},lenscorrection=k1={k:.2f}:k2={k / 3:.2f}", src, t0, out)
    def t(f, r):
        a, b = luma(mid(f)), luma(mid(r)); cy, cx = slice(H // 3, 2 * H // 3), slice(W // 3, 2 * W // 3)
        return corr(a[cy, cx], b[cy, cx]) > 0.8 and corr(a[:40, :], b[:40, :]) < 0.55
    return {"k": k}, t


def g_zoom_blur(src, t0, rng, out):
    fc = (f"[0:v]{BASE},split=5[a][b][c][d][e];[b]scale={int(W * 1.04)}:{int(H * 1.04)},crop={W}:{H}[b1];[c]scale={int(W * 1.08)}:{int(H * 1.08)},crop={W}:{H}[c1];"
          f"[d]scale={int(W * 1.12)}:{int(H * 1.12)},crop={W}:{H}[d1];[e]scale={int(W * 1.16)}:{int(H * 1.16)},crop={W}:{H}[e1];[a][b1][c1][d1][e1]mix=inputs=5[v]")
    encode(fc, src, t0, out, fc=True)
    def ratio(x):
        l = luma(mid(x)).astype(np.float32); c = cv2.Laplacian(l[H // 3: 2 * H // 3, W // 3: 2 * W // 3], cv2.CV_32F).var()
        e = np.mean([cv2.Laplacian(l[:50, :], cv2.CV_32F).var(), cv2.Laplacian(l[-50:, :], cv2.CV_32F).var()]); return c / max(e, 1e-3)
    return {}, lambda f, r: ratio(f) > 1.7 * ratio(r) and lap(f) < 0.7 * lap(r)


def g_selective(src, t0, rng, out):
    rr = rng.uniform(0.28, 0.36)
    fc = (f"[0:v]{BASE},split=2[a][b];[b]gblur=sigma=7[bl];[a][bl]blend=all_expr='if(lte(hypot(X-W/2,Y-H/2)\\,{rr:.2f}*W)\\,A\\,B)'[v]")
    encode(fc, src, t0, out, fc=True)
    def ratio(x):
        l = luma(mid(x)).astype(np.float32); c = cv2.Laplacian(l[H // 3: 2 * H // 3, W // 2 - 40: W // 2 + 40], cv2.CV_32F).var()
        e = np.mean([cv2.Laplacian(l[:50, :], cv2.CV_32F).var(), cv2.Laplacian(l[-50:, :], cv2.CV_32F).var()]); return c / max(e, 1e-3)
    return {"r": rr}, lambda f, r: ratio(f) > 2.2 * ratio(r) and lap(r) > 12


def g_spotlight(src, t0, rng, out):
    rr = rng.uniform(0.22, 0.3)
    fc = f"[0:v]{BASE},split=2[a][b];[b]eq=brightness=-0.45[d];[a][d]blend=all_expr='if(lte(hypot(X-W/2\\,Y-H/2)\\,{rr:.2f}*W)\\,A\\,B)'[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        l = luma(f).mean(axis=0); lr = luma(r).mean(axis=0)
        e = lambda a: np.concatenate([a[:25, :25].ravel(), a[-25:, :25].ravel(), a[:25, -25:].ravel(), a[-25:, -25:].ravel()]).mean() / max(a[H // 2 - 20: H // 2 + 20, W // 2 - 20: W // 2 + 20].mean(), 1)
        return e(l) < 0.6 * e(lr) and e(l) < 0.55
    return {"r": rr}, t


def g_wobble(src, t0, rng, out):
    amp = rng.uniform(0.05, 0.08)
    r_ = amp; s = math.cos(r_) + (W / H) * math.sin(r_) + 0.02
    encode(f"{BASE},rotate=a='{amp:.3f}*sin(9*t)':fillcolor=black:ow={W}:oh={H},scale=iw*{s:.3f}:ih*{s:.3f},crop={W}:{H}", src, t0, out)
    def t(f, r):
        ang = [est_angle(f[i], r[i])[0] for i in range(2, N, 6)]
        return np.std(ang) > 1.6 and max(ang) - min(ang) > 4
    return {"amp": amp}, t


def g_spin360(src, t0, rng, out):
    encode(f"{BASE},rotate=a='2*PI*t/{DUR:.1f}':fillcolor=black:ow={W}:oh={H}", src, t0, out)
    def t(f, r):
        i = N // 2; rr = np.rot90(luma(r[i]), 2); rr = cv2.resize(np.ascontiguousarray(rr), (W, H))
        return corr(luma(f[i]), rr) > 0.5 and corr(luma(f[i]), luma(r[i])) < 0.4 and corr(luma(f[1]), luma(r[1])) > 0.6
    return {}, t


def g_whip_zoom(src, t0, rng, out):
    a = rng.uniform(1.0, 1.6)
    expr = f"1+1.2*min(max(on/{FPS}-{a:.2f},0)/0.35,1)"
    encode(f"{BASE},zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},tmix=frames=3", src, t0, out)
    def t(f, r):
        i = int((a + 0.55) * FPS); s0, _ = est_scale(f[2], r[2])
        return s0 < 1.1 and lap(f[i - 6: i - 3]) < 0.7 * lap(r[i - 6: i - 3]) + 1 and np.abs(f[i + 8] - f[i + 5]).mean() >= 0
    return {"a": a}, t


def g_shine(src, t0, rng, out):
    w = rng.uniform(26, 40)
    encode(f"{BASE},geq=lum='min(255\\,lum(X,Y)+150*exp(-pow((X+Y*0.5-T*{W}*0.55+60)/{w:.0f}\\,2)))':cb='cb(X,Y)':cr='cr(X,Y)'", src, t0, out)
    def t(f, r):
        d = luma(f) - luma(r[: len(f)]); pk = [int(np.argmax(d[i].mean(axis=0))) for i in (8, 24, 40)]
        return d[24].max() > 60 and pk[0] < pk[1] < pk[2] and pk[2] - pk[0] > 120
    return {"w": w}, t


def g_interlace(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[b]trim=start_frame=2,setpts=PTS-STARTPTS[b2];[a][b2]blend=all_expr='if(eq(mod(Y\\,2)\\,0)\\,A\\,B)':shortest=1[v]"
    encode(fc, src, t0, out, fc=True)
    def comb(x):
        l = luma(x); a_ = np.abs(l[:, 1:, :] - l[:, :-1, :]).mean(); b_ = np.abs(l[:, 2:, :] - l[:, :-2, :]).mean(); return a_ / max(b_, 1e-3)
    def t(f, r):
        mot = np.abs(np.diff(luma(r), axis=0)).mean()
        return mot > 1.0 and comb(f) > comb(r) + 0.15
    return {}, t



# ---------------------------------------------------------------- extra 8 for round 2
def g_fisheye(src, t0, rng, out):
    k = rng.uniform(0.35, 0.5)
    encode(f"{BASE},lenscorrection=k1={k:.2f}:k2={k / 3:.2f}", src, t0, out)
    def t(f, r):
        a, b = luma(mid(f)), luma(mid(r)); cy, cx = slice(H // 3, 2 * H // 3), slice(W // 3, 2 * W // 3)
        return corr(a[cy, cx], b[cy, cx]) > 0.6 and corr(a[:40, :], b[:40, :]) < 0.55 and corr(a, b) < 0.9
    return {"k": k}, t


def g_softfocus(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[b]gblur=sigma=5,eq=brightness=0.04[bl];[a][bl]blend=all_mode=average,eq=contrast=0.95[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        return lap(f) < 0.7 * lap(r) and lap(f) > 0.25 * lap(r) and corr(luma(mid(f)), luma(mid(r))) > 0.85 and p(f, 2) >= p(r, 2) - 2
    return {}, t


def g_bloom(src, t0, rng, out):
    fc = f"[0:v]{BASE},format=gbrp,split=2[a][b];[b]lutrgb=r='if(gt(val\\,200)\\,(val-200)*3\\,0)':g='if(gt(val\\,200)\\,(val-200)*3\\,0)':b='if(gt(val\\,200)\\,(val-200)*3\\,0)',gblur=sigma=10[g];[a][g]blend=all_mode=screen,format=yuv420p[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        l, lr = luma(mid(f)), luma(mid(r)); d = l - lr; br = lr > 190
        # halo: pixels just outside bright areas get brighter
        near = cv2.dilate(br.astype(np.uint8), np.ones((15, 15), np.uint8)).astype(bool) & ~br
        far = ~cv2.dilate(br.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
        return br.sum() > 150 and near.sum() > 300 and far.sum() > 3000 and d[near].mean() > d[far].mean() + 3 and d[near].mean() > 6 and d[far].mean() < 15
    return {}, t


def g_halftone(src, t0, rng, out):
    c = rng.choice([6, 8])
    encode(f"{BASE},hue=s=0,geq=lum='if(lt(hypot(mod(X\\,{c})-{c / 2 - 0.5}\\,mod(Y\\,{c})-{c / 2 - 0.5})\\,lum(X-mod(X\\,{c})+{c // 2}\\,Y-mod(Y\\,{c})+{c // 2})/255*{c * 0.78:.2f})\\,235\\,20)':cb=128:cr=128", src, t0, out)
    def t(f, r):
        l = luma(mid(f)[None])[0]; bi = float(((l < 60) | (l > 200)).mean())
        sm = cv2.resize(l, (W // c, H // c), interpolation=cv2.INTER_AREA); rs = cv2.resize(luma(mid(r)[None])[0], (W // c, H // c), interpolation=cv2.INTER_AREA)
        return bi > 0.9 and corr(sm, rs) > 0.9
    return {"c": c}, t


def g_glitch(src, t0, rng, out):
    amp = rng.choice([18, 26, 34])
    expr = f"lum(X+if(lt(abs(sin(floor(Y/14)*12.9898+floor(T*10)*78.233))\\,0.2)\\,{amp}\\,0)\\,Y)"
    cb_ = expr.replace("lum(", "cb(").replace("\\,Y)", "\\,Y)")
    cr_ = expr.replace("lum(", "cr(")
    encode(f"{BASE},geq=lum='{expr}':cb='{cb_}':cr='{cr_}'", src, t0, out)
    def t(f, r):
        d = np.abs(luma(f) - luma(r[: len(f)])); rowdiff = d.mean(axis=2)  # frames x rows
        bands = (rowdiff > 6).mean(axis=1)
        return 0.05 < bands.mean() < 0.4 and (bands > 0.02).mean() > 0.8 and d.mean() < 25
    return {"amp": amp}, t


def g_lensflare(src, t0, rng, out):
    cx, cy = rng.uniform(0.25, 0.75), rng.uniform(0.2, 0.5); rr = rng.uniform(26, 38)
    fc = (f"[0:v]{BASE},format=gbrp[a];color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5},format=gbrp,"
          f"geq=r='255*exp(-hypot(X-{cx * W:.0f}\\,Y-{cy * H:.0f})/{rr:.0f})+120*exp(-pow(hypot(X-{W - cx * W:.0f}\\,Y-{H - cy * H:.0f})-22\\,2)/60)':g='170*exp(-hypot(X-{cx * W:.0f}\\,Y-{cy * H:.0f})/{rr:.0f})+60*exp(-pow(hypot(X-{W - cx * W:.0f}\\,Y-{H - cy * H:.0f})-22\\,2)/60)':b='90*exp(-hypot(X-{cx * W:.0f}\\,Y-{cy * H:.0f})/{rr:.0f})'[k];"
          f"[a][k]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = f[len(f) // 2].astype(np.float32) - r[len(r) // 2].astype(np.float32); y, x = int(cy * H), int(cx * W)
        return d[y - 3:y + 4, x - 3:x + 4].mean() > 60 and np.abs(d[:12, :12]).mean() < 12 and d[y - 3:y + 4, x - 3:x + 4, 0].mean() > d[y - 3:y + 4, x - 3:x + 4, 2].mean() + 25
    return {"cx": cx, "cy": cy}, t


def g_anamorphic(src, t0, rng, out):
    cy = rng.uniform(0.25, 0.7); hh = rng.uniform(5, 9)
    fc = (f"[0:v]{BASE},format=gbrp[a];color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5},format=gbrp,"
          f"geq=r='70*exp(-pow((Y-{cy * H:.0f})/{hh:.0f}\\,2))':g='120*exp(-pow((Y-{cy * H:.0f})/{hh:.0f}\\,2))':b='255*exp(-pow((Y-{cy * H:.0f})/{hh:.0f}\\,2))'[k];"
          f"[a][k]blend=all_mode=screen:shortest=1,format=yuv420p[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = (f[len(f) // 2].astype(np.float32) - r[len(r) // 2].astype(np.float32)); y = int(cy * H)
        band = d[y - 2:y + 3].mean(axis=(0, 1)); away = np.abs(d[: max(y - 60, 1)]).mean() if y > 70 else np.abs(d[y + 60:]).mean()
        return band[2] > 40 and band[2] > band[0] + 20 and away < 8
    return {"cy": cy}, t


GEN3 = {
    "lap dissolve": xfade_gen("fade"), "iris": xfade_gen("circleopen"), "slide edit": xfade_gen("slideleft", 0.4, 0.7),
    "iris in": g_iris_in, "iris out": g_iris_out, "barn door wipe": g_barn, "radial wipe": g_radial,
    "film burn": g_film_burn, "colour flash": g_colour_flash,
    "bleach bypass": g_bleach, "cross processing": g_cross, "faded look": g_faded, "matte look": g_matte, "monochrome": g_mono,
    "solarize": g_solarize, "threshold": g_threshold, "tritone": g_tritone,
    "VHS effect": g_vhs, "scanlines": g_scanlines, "CRT effect": g_crt, "TV static": g_static, "dust and scratches": g_dust,
    "tile effect": g_tile, "split-screen montage": g_split, "double exposure": g_double_exp, "blurred background fill": g_bgfill, "black bars": g_pillar,
    "boomerang": g_boomerang, "speed up": g_speed_up, "ultra slow motion": g_ultra_slow, "step printing": dup_gen(3, 4), "frame skipping": dup_gen(2, 2), "stutter edit": g_stutter,
    "lens distortion": g_lens_dist, "zoom blur": g_zoom_blur, "selective focus": g_selective, "spotlight": g_spotlight, "wobble": g_wobble,
    "360-degree rotation": g_spin360, "whip zoom": g_whip_zoom, "shine sweep": g_shine, "interlacing artefacts": g_interlace,
    "fisheye lens": g_fisheye, "soft focus": g_softfocus, "bloom": g_bloom, "halftone": g_halftone, "glitch": g_glitch, "lens flare": g_lensflare, "anamorphic flare": g_anamorphic, "flip transition": xfade_gen("squeezeh", 0.5, 0.8),
}

if __name__ == "__main__":
    gen.GEN.update(GEN3)
    if len(sys.argv) < 5: sys.argv += list(GEN3)
    gen.main()
