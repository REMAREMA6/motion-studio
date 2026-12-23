#!/usr/bin/env python3
"""Batch 4 generators (round 3 names). Same contract as gen.py / gen2.py / gen3.py: g(src, t0, rng, out) -> (params, test).
usage: gen4.py SRC_DIR OUT_DIR N_PER_NAME [name ...]"""
import sys, os, math, glob, subprocess
import numpy as np, cv2
import gen, gen2, gen3
from gen import W, H, FPS, DUR, BASE, encode, luma, run, frames, src_ref, probe_dur
from gen2 import sat, lap, corr, est_scale
from gen3 import mid, p, pick2, xfade_gen

N = int(DUR * FPS)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p"]


def others(src, rng, k):
    files = sorted(glob.glob(os.path.join(os.path.dirname(src), "*.mp4"))); files = [f for f in files if os.path.basename(f) != os.path.basename(src)]
    rng.shuffle(files); out = []
    for f in files[:k]: out.append((f, rng.uniform(0.0, max(probe_dur(f) - 3.3, 0.05))))
    return out


def multi(srcs, fc, out):
    """srcs: [(file, t0)]; fc: filter_complex ending in [v]"""
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for f, t in srcs: cmd += ["-ss", f"{t:.3f}", "-t", f"{DUR + 1.0:.2f}", "-i", f]
    cmd += ["-filter_complex", fc, "-map", "[v]", "-an", "-t", f"{DUR:.2f}"] + ENC + [out]
    run(cmd)


def hsv(f): return cv2.cvtColor(np.ascontiguousarray(np.clip(f, 0, 255).astype(np.uint8)), cv2.COLOR_RGB2HSV)


# ============================================================ grades / looks
def g_highkey(src, t0, rng, out):
    lift = rng.uniform(0.08, 0.14); m = rng.uniform(0.72, 0.8)
    encode(f"{BASE},curves=all='0/{lift:.2f} 0.5/{m:.2f} 1/1'", src, t0, out)
    return {}, lambda f, r: luma(f).mean() > luma(r).mean() + 30 and p(f, 10) > p(r, 10) + 25 and p(r, 50) < 170


def g_lowkey(src, t0, rng, out):
    encode(f"{BASE},curves=all='0/0 0.5/0.2 0.8/0.55 1/0.9'", src, t0, out)
    return {}, lambda f, r: luma(r).mean() > 50 and luma(f).mean() < 0.65 * luma(r).mean() and p(f, 90) < p(r, 90) - 30


def g_selcol(src, t0, rng, out):
    r0 = src_ref(src, t0)[::6]; hv_ = np.concatenate([hsv(x)[..., :].reshape(-1, 3) for x in r0]); m = (hv_[:, 1] > 70) & (hv_[:, 2] > 60)
    if m.sum() > 500:
        hist = np.bincount(hv_[m][:, 0] // 6, minlength=30); hb = int(np.argmax(hist)); mm = m & (hv_[:, 0] // 6 == hb)
        rgbs = cv2.cvtColor(hv_[mm][:2000].reshape(1, -1, 3).astype(np.uint8), cv2.COLOR_HSV2RGB)[0]; rgb = rgbs.mean(axis=0)
    else:
        rgb = np.array([rng.randint(60, 255) for _ in range(3)], float)
    col = "0x%02X%02X%02X" % tuple(int(c) for c in rgb)
    encode(f"{BASE},colorhold=color={col}:similarity=0.08:blend=0.05", src, t0, out)
    def t(f, r):
        if sat(r) < 0.12: return False
        S = hsv(mid(f))[..., 1] / 255.0; frac = float((S > 0.3).mean())
        return sat(f) < 0.65 * sat(r) and 0.004 < frac < 0.4
    return {"col": col}, t


def g_splittone(src, t0, rng, out):
    encode(f"{BASE},colorbalance=bs=0.3:rh=0.25:gh=0.1:bh=-0.3", src, t0, out)
    def t(f, r):
        l = luma(mid(r)[None])[0]; lo, hi = l < 70, l > 170
        if lo.sum() < 400 or hi.sum() < 400: return False
        d = mid(f).astype(np.float32) - mid(r).astype(np.float32)
        return d[..., 2][lo].mean() > 5 and d[..., 0][hi].mean() > 5 and d[..., 2][hi].mean() < -2
    return {}, t


def g_hueshift(src, t0, rng, out):
    h = rng.choice([100, 140, 180, 220])
    encode(f"{BASE},hue=h={h}", src, t0, out)
    def t(f, r):
        a, b = hsv(mid(f)), hsv(mid(r)); m = (b[..., 1] > 35) & (b[..., 2] > 40)
        if m.sum() < 200: return False
        d = ((a[..., 0].astype(np.float32) - b[..., 0].astype(np.float32)) * 2) % 360
        return abs(float(np.median(d[m])) - h) < 25
    return {"h": h}, t


def g_clarity(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[b]gblur=sigma=14[bl];[a][bl]blend=c0_expr='min(255\\,max(0\\,A+0.5*(A-B)))':c1_expr='A':c2_expr='A'[v]"
    encode(fc, src, t0, out, fc=True)
    def blk(x):
        l = luma(mid(x)[None])[0].astype(np.float32)
        return float(np.mean([l[y:y + 32, xx:xx + 32].std() for y in range(0, H - 32, 32) for xx in range(0, W - 32, 32)]))
    return {}, lambda f, r: blk(f) > 1.12 * blk(r) and lap(f) < 2.8 * lap(r) and corr(luma(mid(f)), luma(mid(r))) > 0.9
    

def g_filmemu(src, t0, rng, out):
    encode(f"{BASE},curves=all='0/0.06 0.25/0.22 0.75/0.8 1/0.94',colorbalance=rs=0.05:bs=-0.05:rh=0.06:bh=-0.08,noise=alls=9:allf=t,vignette=a=0.45", src, t0, out)
    def t(f, r):
        l, lr = luma(f).mean(axis=0), luma(r).mean(axis=0)
        e = lambda a: np.concatenate([a[:25, :25].ravel(), a[-25:, :25].ravel(), a[:25, -25:].ravel(), a[-25:, -25:].ravel()]).mean() / max(a[H // 2 - 20: H // 2 + 20, W // 2 - 20: W // 2 + 20].mean(), 1)
        return p(f, 2) > p(r, 2) + 6 and p(f, 98) < p(r, 98) - 4 and e(l) < 0.9 * e(lr)
    return {}, t


def g_halation(src, t0, rng, out):
    e = "'if(gt(val\\,195)\\,(val-195)*6\\,0)'"
    fc = f"[0:v]{BASE},format=gbrp,split=2[a][b];[b]lutrgb=r={e}:g=0:b=0,gblur=sigma=9[g];[a][g]blend=all_mode=screen,format=yuv420p[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = mid(f).astype(np.float32) - mid(r).astype(np.float32); lr = luma(mid(r)[None])[0]; br = lr > 195
        near = cv2.dilate(br.astype(np.uint8), np.ones((17, 17), np.uint8)).astype(bool) & ~br
        far = ~cv2.dilate(br.astype(np.uint8), np.ones((41, 41), np.uint8)).astype(bool)
        if br.sum() < 150 or near.sum() < 300 or far.sum() < 3000: return False
        return d[..., 0][near].mean() > d[..., 2][near].mean() + 3 and d[..., 0][near].mean() > 4 and np.abs(d[far]).mean() < 6
    return {}, t


# ============================================================ artefacts / graphics overlays
def blockiness(x, per=32):
    l = luma(x).astype(np.float32); g = np.abs(l[:, :, 1:] - l[:, :, :-1]).mean(axis=(0, 1))
    idx = np.arange(len(g)); bd = ((idx + 1) % per == 0)
    return float(g[bd].mean() / max(g[~bd].mean(), 1e-3))


def g_compress(src, t0, rng, out):
    tmp = out + ".lo.mp4"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{DUR + 0.2:.2f}", "-i", src, "-vf", f"{BASE},scale={W // 2}:{H // 2}", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "51", "-pix_fmt", "yuv420p", tmp]
    run(cmd)
    run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-vf", f"scale={W}:{H}:flags=bicubic", "-an", "-t", f"{DUR:.2f}"] + ENC + [out]); os.remove(tmp)
    return {}, lambda f, r: blockiness(f) > 1.12 and blockiness(f) > blockiness(r) + 0.08 and lap(f) < 0.7 * lap(r)


def overlay_test(f, r, box, opaque):
    x0, y0, x1, y1 = box; d = np.abs(luma(f) - luma(r[: len(f)]))
    inner = d[:, y0:y1, x0:x1]; mask = np.ones((H, W), bool); mask[y0:y1, x0:x1] = False
    outer = d[:, mask].mean()
    return inner.mean() > (30 if opaque else 8) and inner.mean() < (200 if opaque else 70) and outer < 2.5 and inner.mean(axis=(1, 2)).std() < 0.35 * inner.mean()


def g_watermark(src, t0, rng, out):
    x, y = rng.choice([(W - 128, H - 44), (16, H - 44), (W - 128, 16)]); a = rng.uniform(0.3, 0.45)
    vf = f"{BASE},drawbox=x={x}:y={y}:w=112:h=26:color=white@{a:.2f}:t=fill,drawbox=x={x + 6}:y={y + 6}:w=14:h=14:color=black@{a:.2f}:t=fill,drawbox=x={x + 28}:y={y + 8}:w=76:h=4:color=black@{a:.2f}:t=fill,drawbox=x={x + 28}:y={y + 15}:w=52:h=4:color=black@{a:.2f}:t=fill"
    encode(vf, src, t0, out)
    return {}, lambda f, r: overlay_test(f, r, (x, y, x + 112, y + 26), False)


def g_logo(src, t0, rng, out):
    x, y = rng.choice([(W - 76, 14), (14, 14), (W - 76, H - 52)]); c = rng.choice(["red", "blue", "orange", "green"])
    vf = f"{BASE},drawbox=x={x}:y={y}:w=60:h=36:color={c}:t=fill,drawbox=x={x + 6}:y={y + 6}:w=48:h=24:color=white:t=fill,drawbox=x={x + 14}:y={y + 12}:w=32:h=12:color={c}:t=fill"
    encode(vf, src, t0, out)
    return {}, lambda f, r: overlay_test(f, r, (x, y, x + 60, y + 36), True)


def g_scoreboard(src, t0, rng, out):
    x, y = 16, rng.choice([14, H - 46])
    vf = (f"{BASE},drawbox=x={x}:y={y}:w=176:h=30:color=0x101830:t=fill,drawbox=x={x}:y={y}:w=8:h=30:color=red:t=fill,drawbox=x={x + 14}:y={y + 6}:w=44:h=18:color=white:t=fill,"
          f"drawbox=x={x + 66}:y={y + 6}:w=44:h=18:color=0xF0C020:t=fill,drawbox=x={x + 122}:y={y + 8}:w=14:h=14:color=white:t=fill,drawbox=x={x + 142}:y={y + 8}:w=14:h=14:color=white:t=fill")
    encode(vf, src, t0, out)
    return {}, lambda f, r: overlay_test(f, r, (x, y, x + 176, y + 30), True)


# ============================================================ camera / crop / framing
def zoom_gen(a_rng, dur_rng, zmax_rng, blur):
    def g(src, t0, rng, out):
        a = rng.uniform(*a_rng); d = rng.uniform(*dur_rng); zm = rng.uniform(*zmax_rng)
        expr = f"1+{zm - 1:.3f}*min(max(on/{FPS}-{a:.2f},0)/{d:.2f},1)"
        encode(f"{BASE},zoompan=z='{expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}" + (",tmix=frames=2" if blur else ""), src, t0, out)
        def t(f, r):
            s0, _ = est_scale(f[1], r[1]); i1 = min(N - 2, int((a + d + 0.3) * FPS)); s1, _ = est_scale(f[i1], r[i1])
            return s0 < 1.1 and s1 > min(zm - 0.2, 1.9) and s1 > s0 + 0.35
        return {"a": a, "d": d, "z": zm}, t
    return g


def g_kenburns(src, t0, rng, out):
    z = rng.uniform(1.25, 1.4); dirn = rng.choice([0, 1])
    xe = f"(iw-iw/zoom)*{'on/' + str(N) if dirn else '1-on/' + str(N)}"
    fc = f"[0:v]{BASE},select='eq(n,0)',loop=loop={N + 4}:size=1,setpts=N/{FPS}/TB,zoompan=z='1+{z - 1:.2f}*on/{N}':x='{xe}':y='ih/2-ih/zoom/2':d=1:s={W}x{H}:fps={FPS}[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        s_end, _ = est_scale(f[N - 2], f[1]); d = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2))
        return s_end > 1.12 and d.mean() > 0.4 and d.min() > 0.1 and corr(luma(f[1]), luma(r[1])) > 0.9 and corr(luma(f[N - 2]), luma(r[N - 2])) < 0.8
    return {"z": z}, t


def blur_blend(expr, sigma):
    return f"[0:v]{BASE},split=2[a][b];[b]gblur=sigma={sigma}[bl];[a][bl]blend=all_expr='{expr}'[v]"


def g_blurin(src, t0, rng, out):
    d = rng.uniform(1.0, 1.5)
    encode(blur_blend(f"if(lt(T\\,{d:.2f})\\,A*T/{d:.2f}+B*(1-T/{d:.2f})\\,A)", 12), src, t0, out, fc=True)
    return {"d": d}, lambda f, r: lap(f[:3]) < 0.35 * lap(r[:3]) and lap(f[-8:]) > 0.85 * lap(r[-8:]) and lap(r[:3]) > 15


def half_lap(x, left):
    l = luma(x).astype(np.float32); s = l[:, :, : W // 2] if left else l[:, :, W // 2:]
    return float(np.mean([cv2.Laplacian(a, cv2.CV_32F).var() for a in s[::4]]))


def g_rack(src, t0, rng, out):
    a = rng.uniform(0.9, 1.3); dd = rng.uniform(0.6, 0.9); k = f"min(max((T-{a:.2f})/{dd:.2f}\\,0)\\,1)"
    encode(blur_blend(f"if(lt(X\\,W/2)\\,A*(1-{k})+B*{k}\\,B*(1-{k})+A*{k})", 7), src, t0, out, fc=True)
    def t(f, r):
        s0 = half_lap(f[:6], True) / max(half_lap(f[:6], False), 1e-3); s1 = half_lap(f[-6:], True) / max(half_lap(f[-6:], False), 1e-3)
        return s0 > 1.8 and s1 < 0.55 and half_lap(r[:6], True) > 15 and half_lap(r[:6], False) > 15
    return {"a": a}, t


def band_lap(x, y0, y1):
    l = luma(x).astype(np.float32)[:, y0:y1]
    return float(np.mean([cv2.Laplacian(a, cv2.CV_32F).var() for a in l[::4]]))


def g_tiltshift(src, t0, rng, out):
    w = f"min(max((abs(Y-H/2)-H*0.1)/(H*0.14)\\,0)\\,1)"
    encode(blur_blend(f"A*(1-{w})+B*{w}", 9), src, t0, out, fc=True)
    def t(f, r):
        c = lambda x: band_lap(x, H // 2 - 20, H // 2 + 20) / max((band_lap(x, 0, 36) + band_lap(x, H - 36, H)) / 2, 1e-3)
        return c(f) > 2.0 * c(r) and c(f) > 2.5
    return {}, t


def g_splitdiop(src, t0, rng, out):
    side = rng.choice([0, 1])
    w = f"min(max((X-W*0.5)/(W*0.05)\\,0)\\,1)" if side else f"min(max((W*0.5-X)/(W*0.05)\\,0)\\,1)"
    encode(blur_blend(f"A*(1-{w})+B*{w}", 8), src, t0, out, fc=True)
    def t(f, r):
        rt = half_lap(f, True) / max(half_lap(f, False), 1e-3); rr = half_lap(r, True) / max(half_lap(r, False), 1e-3)
        return (rt > 2.0 * rr and rt > 2.5) if side else (rt < 0.5 * rr and rt < 0.4)
    return {"side": side}, t


def bars_gen(cw, ch, ow, oh):
    """crop the centre cw x ch (px at frame size) then pad back to the frame; ow,oh = size of the kept picture"""
    def g(src, t0, rng, out):
        encode(f"{BASE},crop={cw}:{ch}:(iw-{cw})/2:(ih-{ch})/2,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black", src, t0, out)
        def t(f, r):
            l = luma(f).mean(axis=0); x0, y0 = (W - cw) // 2, (H - ch) // 2
            border = np.concatenate([l[:, : max(x0 - 2, 1)].ravel(), l[:, W - max(x0 - 2, 1):].ravel(), l[: max(y0 - 2, 1), :].ravel(), l[H - max(y0 - 2, 1):, :].ravel()]) if (x0 > 2 or y0 > 2) else np.array([0.0])
            inner = l[y0 + 4: H - y0 - 4, x0 + 4: W - x0 - 4].mean()
            c = corr(luma(mid(f))[y0:H - y0, x0:W - x0], luma(mid(r))[y0:H - y0, x0:W - x0])
            return border.mean() < 5 and inner > 20 and c > 0.9
        return {}, t
    return g


def g_windowbox(src, t0, rng, out):
    k = rng.uniform(0.74, 0.8); w = int(W * k) // 2 * 2; h = int(H * k) // 2 * 2
    encode(f"{BASE},scale={w}:{h},pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:black", src, t0, out)
    def t(f, r):
        l = luma(f).mean(axis=0); x0, y0 = (W - w) // 2, (H - h) // 2
        b = np.concatenate([l[:, : x0 - 2].ravel(), l[:, W - x0 + 2:].ravel(), l[: y0 - 2, :].ravel(), l[H - y0 + 2:, :].ravel()])
        return b.mean() < 5 and l[y0 + 6: H - y0 - 6, x0 + 6: W - x0 - 6].mean() > 20
    return {"k": k}, t


def g_panscan(src, t0, rng, out):
    zz = 1.6; dirn = rng.choice([0, 1]); cw, ch = int(W / zz), int(H / zz)
    xe = f"(iw-ow)*{'t' if dirn else '(1-t' }/{DUR}" + ("" if dirn else ")")
    encode(f"{BASE},crop=w={cw}:h={ch}:x='{xe}':y='(ih-oh)/2',scale={W}:{H}", src, t0, out)
    def t(f, r):
        ok = 0
        for i in (4, 24, 44):
            frac = i / (N - 1); x0 = int((W - cw) * (frac if dirn else 1 - frac)); y0 = (H - ch) // 2
            ref = cv2.resize(luma(r[i][None])[0][y0:y0 + ch, x0:x0 + cw], (W, H)); ok += corr(luma(f[i][None])[0], ref) > 0.85
        return ok == 3 and corr(luma(f[24]), luma(r[24])) < 0.75
    return {"dir": dirn}, t


def g_skew(src, t0, rng, out):
    sh = rng.choice([-0.3, 0.3])
    encode(f"{BASE},shear=shx={sh}:shy=0:fillcolor=black", src, t0, out)
    def t(f, r):
        a = luma(mid(f)); b = luma(mid(r)); best = max(corr(a, cv2.warpAffine(b, np.float32([[1, s, -s * H / 2], [0, 1, 0]]), (W, H))) for s in (sh, -sh))
        return best > 0.85 and corr(a, b) < 0.8
    return {"sh": sh}, t


def g_perspective(src, t0, rng, out):
    k = rng.uniform(0.18, 0.26)
    cond = f"between(X\\,{k}*W*(1-Y/H)\\,W-{k}*W*(1-Y/H))"
    encode(f"{BASE},perspective=x0={W * k:.0f}:y0=0:x1={W * (1 - k):.0f}:y1=0:x2=0:y2={H}:x3={W}:y3={H}:sense=destination,geq=lum='if({cond}\\,lum(X\\,Y)\\,16)':cb='if({cond}\\,cb(X\\,Y)\\,128)':cr='if({cond}\\,cr(X\\,Y)\\,128)'", src, t0, out)
    def t(f, r):
        l = luma(mid(f)[None])[0]; lr = luma(mid(r)[None])[0]
        return l[2:14, 2:14].mean() < 8 and l[H - 14:H - 2, 2:14].mean() > 8 and lr[2:14, 2:14].mean() > 8 and l[8:22, W // 2 - 8: W // 2 + 8].mean() > 8
    return {"k": k}, t


def g_wave(src, t0, rng, out):
    amp = rng.choice([6, 9, 12]); per = rng.choice([12, 18]); sp = 4
    ex = lambda c: f"{c}(X+{amp}*sin(Y/{per}+T*{sp})\\,Y)"
    encode(f"{BASE},format=gbrp,geq=r='{ex('r')}':g='{ex('g')}':b='{ex('b')}',format=yuv420p", src, t0, out)
    def t(f, r):
        i = 20; a = luma(f[i]); b = luma(r[i]); ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        mp = (xs + amp * np.sin(ys / per + (i / FPS) * sp)).astype(np.float32)
        warped = cv2.remap(b, mp, ys, cv2.INTER_LINEAR)
        return corr(a, warped) > 0.9 and corr(a, b) < 0.9 and corr(a, warped) > corr(a, b) + 0.05
    return {"amp": amp}, t


# ============================================================ layouts
def g_pip(src, t0, rng, out):
    (s2, t2), = others(src, rng, 1); pos = rng.choice(["W-w-14:H-h-14", "14:14", "W-w-14:14"])
    multi([(src, t0), (s2, t2)], f"[0:v]{BASE}[a];[1:v]{BASE},scale={int(W * 0.3)}:{int(H * 0.3)},drawbox=x=0:y=0:w=iw:h=ih:color=white:t=2[b];[a][b]overlay={pos}[v]", out)
    r2 = src_ref(s2, t2); w, h = int(W * 0.3), int(H * 0.3)
    xx = {"W-w-14:H-h-14": (W - w - 14, H - h - 14), "14:14": (14, 14), "W-w-14:14": (W - w - 14, 14)}[pos]
    def t(f, r):
        i = 24; x, y = xx; reg = luma(f[i])[y + 3:y + h - 3, x + 3:x + w - 3]; ref2 = cv2.resize(luma(r2[i][None])[0], (w, h))[3:h - 3, 3:w - 3]
        outside = np.ones((H, W), bool); outside[y:y + h, x:x + w] = False
        return corr(reg, ref2) > 0.85 and np.abs(luma(f[i])[outside] - luma(r[i])[outside]).mean() < 3
    return {"pos": pos}, t


def g_triptych(src, t0, rng, out):
    two = others(src, rng, 2); srcs = [(src, t0)] + two; cw = W // 3
    parts = ";".join(f"[{i}:v]{BASE},crop={cw}:{H}:(iw-{cw})/2:0[p{i}]" for i in range(3))
    multi(srcs, parts + f";[p0][p1][p2]hstack=inputs=3,pad={W}:{H}:0:0:black[v]", out)
    refs = [src_ref(s, tt) for s, tt in srcs]
    def t(f, r):
        i = 24; ok = 0
        for j in range(3):
            fr = luma(f[i])[:, j * cw:(j + 1) * cw]; rf = luma(refs[j][i])[:, (W - cw) // 2:(W - cw) // 2 + cw]; ok += corr(fr, rf) > 0.85
        return ok == 3 and corr(luma(refs[0][i]), luma(refs[1][i])) < 0.6
    return {}, t


def g_multiscreen(src, t0, rng, out):
    three = others(src, rng, 3); srcs = [(src, t0)] + three
    sc = ";".join(f"[{i}:v]{BASE},scale={W // 2}:{H // 2}[q{i}]" for i in range(4))
    multi(srcs, sc + ";[q0][q1]hstack[t];[q2][q3]hstack[b];[t][b]vstack[v]", out)
    refs = [src_ref(s, tt) for s, tt in srcs]
    def t(f, r):
        i = 24; ok = 0; q = [(0, 0), (W // 2, 0), (0, H // 2), (W // 2, H // 2)]
        for j, (x, y) in enumerate(q):
            fr = luma(f[i])[y:y + H // 2, x:x + W // 2]; rf = cv2.resize(luma(refs[j][i][None])[0], (W // 2, H // 2), interpolation=cv2.INTER_AREA); ok += corr(fr, rf) > 0.85
        return ok == 4 and np.mean([corr(luma(refs[0][i]), luma(refs[j][i])) for j in (1, 2, 3)]) < 0.6
    return {}, t


def g_mirrorfill(src, t0, rng, out):
    cw = int(H * 9 / 16) // 2 * 2
    fc = f"[0:v]{BASE},crop={cw}:{H}:(iw-{cw})/2:0,split=3[a][b][c];[a]hflip[l];[c]hflip[r];[l][b][r]hstack=inputs=3,scale={W}:{H}[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        i = 24; l = luma(f[i]); third = W // 3
        cen = l[:, third + 6:2 * third - 6]; ref = cv2.resize(luma(r[i])[:, (W - cw) // 2:(W - cw) // 2 + cw], (W // 3 * 1, H))[:, 6:W // 3 - 6]
        left = l[:, 6:third - 6]; rc = np.ascontiguousarray(l[:, third + 6: 2 * third - 6][:, ::-1])
        return corr(cen, ref) > 0.85 and corr(left, rc[:, : left.shape[1]]) > 0.97
    return {}, t


def g_reflect(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[a]crop={W}:{H // 2}:0:0[top];[b]crop={W}:{H // 2}:0:0,vflip,eq=brightness=-0.12:saturation=0.8,gblur=sigma=1.2[bot];[top][bot]vstack[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        l = luma(mid(f)); top, bot = l[: H // 2], l[H // 2:][::-1]
        return corr(top, bot) > 0.93 and top.std() > 12 and corr(l, luma(mid(r))) < 0.8
    return {}, t


# ============================================================ time
def seg_speed(speeds, ts_out=None):
    """piecewise constant speeds, equal output segments of DUR/len(speeds); returns a filter_complex ending in [v]"""
    n = len(speeds); seg = DUR / n; pos = 0.0; parts = []
    for i, v in enumerate(speeds):
        ln = seg * v
        parts.append(f"[0:v]{BASE},trim=start={pos:.3f}:end={pos + ln:.3f},setpts=(PTS-STARTPTS)/{v}[s{i}]"); pos += ln
    return ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,fps={FPS},tpad=stop_mode=clone:stop_duration=0.3[v]", pos


def motion_profile(f):
    d = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2)); k = len(d) // 3
    return d[:k].mean(), d[k:2 * k].mean(), d[2 * k:].mean()


def ramp_gen(speeds, kind):
    def g(src, t0, rng, out):
        fc, need = seg_speed(speeds)
        encode(fc, src, t0, out, fc=True, extra_in_dur=need + 0.25)
        def t(f, r):
            a, b, c = motion_profile(f); base = np.abs(np.diff(luma(r), axis=0)).mean()
            if base < 1.0: return False
            if kind == "up": return c > 2.0 * a and c > 1.3 * b
            if kind == "down": return a > 2.0 * c and a > 1.3 * b
            return b > 2.0 * a and b > 2.0 * c
        return {}, t
    return g


def g_rewind(src, t0, rng, out):
    fc = f"[0:v]{BASE},trim=0:4.2,setpts=PTS-STARTPTS,reverse,setpts=PTS/1.5,noise=alls=26:allf=t,eq=saturation=0.7:brightness=-0.03,geq=lum='if(lt(abs(Y-mod(T*160\\,H))\\,5)\\,min(255\\,lum(X\\,Y)+70)\\,lum(X\\,Y))':cb='cb(X\\,Y)':cr='cr(X\\,Y)'[v]"
    encode(fc, src, t0, out, fc=True, extra_in_dur=4.4)
    def t(f, r):
        d = np.abs(np.diff(luma(f), axis=0)).mean(); dr = np.abs(np.diff(luma(r), axis=0)).mean()
        band = luma(f).mean(axis=2)  # frames x rows: bright scan band moves
        pk = [int(np.argmax(band[i] - np.median(band[i]))) for i in range(4, 44, 5)]
        return d > 1.3 * dr + 0.5 and len(set(pk)) >= 5
    return {}, t


def g_exthold(src, t0, rng, out):
    d = rng.uniform(1.5, 2.0)
    encode(f"{BASE},tpad=start_mode=clone:start_duration={d:.2f}", src, t0, out)
    def t(f, r):
        k = int((d - 0.15) * FPS); ls = luma(f); still = np.abs(ls[1:k] - ls[:k - 1]).max(axis=(1, 2)).mean()
        later = np.abs(np.diff(ls[k + 4:], axis=0)).mean()
        return still < 2.0 and later > 0.8
    return {"d": d}, t


def g_impact(src, t0, rng, out):
    a = rng.uniform(0.9, 2.0)
    encode(f"{BASE},negate=enable='between(t,{a:.2f},{a + 0.14:.2f})',eq=contrast=2.2:enable='between(t,{a:.2f},{a + 0.14:.2f})'", src, t0, out)
    def t(f, r):
        i = int(a * FPS) + 1; c_in = corr(luma(f[i]), luma(r[i])); c_out = corr(luma(f[max(i - 5, 0)]), luma(r[max(i - 5, 0)])); c_after = corr(luma(f[min(i + 5, N - 1)]), luma(r[min(i + 5, N - 1)]))
        return c_in < -0.5 and c_out > 0.95 and c_after > 0.95
    return {"a": a}, t


def g_flashcut(src, t0, rng, out):
    a = rng.uniform(1.0, 1.8); (s2, t2), = others(src, rng, 1)
    fc = (f"[0:v]{BASE},trim=0:{a:.2f},setpts=PTS-STARTPTS[v0];color=c=white:s={W}x{H}:r={FPS}:d=0.13[w];[1:v]{BASE},trim=0:{DUR:.2f},setpts=PTS-STARTPTS[v1];[v0][w][v1]concat=n=3:v=1:a=0[v]")
    multi([(src, t0), (s2, t2)], fc, out); r2 = src_ref(s2, t2)
    def t(f, r):
        i = int(round(a * FPS)); ml = luma(f).mean(axis=(1, 2)); wh = np.where(ml > 235)[0]
        return 1 <= len(wh) <= 3 and abs(int(wh[0]) - i) <= 1 and corr(luma(f[max(i - 4, 0)]), luma(r[max(i - 4, 0)])) > 0.9 and corr(luma(f[i + 5]), luma(r2[3])) > 0.85
    return {"a": a}, t


def g_pulse(src, t0, rng, out):
    amp = rng.uniform(0.22, 0.3)
    encode(f"{BASE},eq=brightness='{amp:.2f}*exp(-9*mod(t\\,0.5))':eval=frame", src, t0, out)
    def t(f, r):
        d = luma(f).mean(axis=(1, 2)) - luma(r).mean(axis=(1, 2))
        pk = [i for i in range(1, N - 1) if d[i] > d[i - 1] and d[i] >= d[i + 1] and d[i] > 0.5 * d.max()]
        return d.max() > 14 and 4 <= len(pk) <= 7 and np.median(np.diff(pk)) in (7, 8, 9)
    return {"amp": amp}, t


def g_glowpulse(src, t0, rng, out):
    fc = f"[0:v]{BASE},split=2[a][b];[b]gblur=sigma=9,eq=brightness=0.1[g];[a][g]blend=all_expr='min(255\\,A+B*0.9*exp(-9*mod(T\\,0.5)))'[v]"
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        d = luma(f).mean(axis=(1, 2)) - luma(r).mean(axis=(1, 2))
        pk = [i for i in range(1, N - 1) if d[i] > d[i - 1] and d[i] >= d[i + 1] and d[i] > 0.5 * d.max()]
        i_pk = int(np.argmax(d)); i_lo = int(np.argmin(d))
        return d.max() > 8 and 4 <= len(pk) <= 7 and lap(f[i_pk:i_pk + 1]) < 0.9 * lap(f[i_lo:i_lo + 1])
    return {}, t


# ============================================================ layer animations (the whole picture animates in on black)
def bbox(l):
    cols = np.where(l.max(axis=0) > 12)[0]; rows = np.where(l.max(axis=1) > 12)[0]
    return (int(cols[0]), int(cols[-1]), int(rows[0]), int(rows[-1])) if len(cols) and len(rows) else None


def scale_overlay(e):
    return (f"color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5}[bg];[0:v]{BASE},scale=w='trunc(max(8\\,{W}*({e}))/2)*2':h='trunc(max(8\\,{H}*({e}))/2)*2':eval=frame[s];"
            f"[bg][s]overlay=x='(W-w)/2':y='(H-h)/2':shortest=1[v]")


def g_scalein(src, t0, rng, out):
    d = rng.uniform(0.7, 1.0)
    encode(scale_overlay(f"min(t/{d:.2f}\\,1)"), src, t0, out, fc=True)
    def t(f, r):
        b0 = bbox(luma(f[1])); bm = bbox(luma(f[int(d * FPS / 2)])); b1 = bbox(luma(f[N - 2]))
        return b0 is not None and (b0[1] - b0[0]) < 0.3 * W and bm is not None and 0.3 * W < (bm[1] - bm[0]) < 0.8 * W and b1 is not None and (b1[1] - b1[0]) > 0.95 * W
    return {"d": d}, t


def g_popup(src, t0, rng, out):
    fin = 0.82; pk = 0.98
    e = f"if(lt(t\\,0.35)\\,{pk}*t/0.35\\,{pk}-{pk - fin:.2f}*min((t-0.35)/0.25\\,1))"
    encode(scale_overlay(e), src, t0, out, fc=True)
    def t(f, r):
        ws = []
        for i in (1, 3, 5, 6, 8, 14, 30):
            b = bbox(luma(f[i])); ws.append((b[1] - b[0]) if b else 0)
        return ws[0] < 0.3 * W and max(ws[:5]) > 0.9 * W and abs(ws[-1] - ws[-2]) < 6 and 0.7 * W < ws[-1] < 0.9 * W
    return {}, t


def anim_overlay(xexpr, yexpr):
    return f"color=c=black:s={W}x{H}:r={FPS}:d={DUR + 0.5}[bg];[0:v]{BASE}[v0];[bg][v0]overlay=x='{xexpr}':y='{yexpr}':shortest=1[v]"


def shift_xy(fr, rf):
    (dx, dy), _ = cv2.phaseCorrelate(luma(rf[None])[0].astype(np.float64), luma(fr[None])[0].astype(np.float64)); return dx, dy


def g_slidein(src, t0, rng, out):
    d = rng.uniform(0.6, 0.9); side = rng.choice([-1, 1])
    encode(anim_overlay(f"{side}*{W}*(1-min(t/{d:.2f}\\,1))*(1-min(t/{d:.2f}\\,1))", "0"), src, t0, out, fc=True)
    def t(f, r):
        b0 = bbox(luma(f[1])); l = luma(f[int(d * FPS * 0.5)]); bm = bbox(l); b1 = bbox(luma(f[N - 2]))
        if bm is None or b1 is None: return False
        wd = bm[1] - bm[0]
        return (b0 is None or (b0[1] - b0[0]) < 0.6 * W) and wd < 0.95 * W and (bm[0] > 0 if side > 0 else bm[1] < W - 2) and (b1[1] - b1[0]) > 0.95 * W
    return {"d": d, "side": side}, t


def g_dropin(src, t0, rng, out):
    d = rng.uniform(0.5, 0.7)
    encode(anim_overlay("0", f"-{H}*(1-min(t/{d:.2f}\\,1)*min(t/{d:.2f}\\,1))"), src, t0, out, fc=True)
    def t(f, r):
        b = bbox(luma(f[int(d * FPS * 0.5)])); b1 = bbox(luma(f[N - 2]))
        if b is None or b1 is None: return False
        late = [abs(shift_xy(f[i], r[i])[1]) for i in range(int((d + 0.25) * FPS), N - 2, 4)]
        return (b[3] - b[2]) < 0.95 * H and b1[3] - b1[2] > 0.95 * H and max(late) < 3
    return {"d": d}, t


def g_bouncein(src, t0, rng, out):
    y = ("if(lt(t\\,0.5)\\,-H*(1-pow(t/0.5\\,2))\\,if(lt(t\\,0.72)\\,-H*0.14*(1-pow((t-0.61)/0.11\\,2))\\,if(lt(t\\,0.88)\\,-H*0.04*(1-pow((t-0.8)/0.08\\,2))\\,0)))").replace("H*", f"{H}*")
    encode(anim_overlay("0", y), src, t0, out, fc=True)
    def t(f, r):
        dys = [shift_xy(f[i], r[i])[1] for i in range(int(0.55 * FPS), int(0.95 * FPS))]
        return min(dys) < -8 and abs(shift_xy(f[N - 3], r[N - 3])[1]) < 3 and bbox(luma(f[N - 2])) is not None
    return {}, t


def g_nearfreeze(src, t0, rng, out):
    k = rng.uniform(9, 14)
    encode(f"setpts={k:.1f}*PTS,{BASE}", src, t0, out, extra_in_dur=DUR / k + 0.3)
    def t(f, r):
        d = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2)); ch = (d > 0.3).sum()
        dr = np.abs(np.diff(luma(r), axis=0)).mean()
        return dr > 1.0 and 2 <= ch <= 14 and (d < 0.3).mean() > 0.7 and np.abs(luma(f[0]) - luma(f[-1])).mean() > 0.5
    return {"k": k}, t


GEN4 = {
    "high-key": g_highkey, "low-key": g_lowkey, "selective colour": g_selcol, "split toning": g_splittone, "hue shift": g_hueshift, "clarity": g_clarity,
    "film emulation": g_filmemu, "halation": g_halation, "compression artefacts": g_compress, "watermark": g_watermark, "channel logo": g_logo,
    "scoreboard graphic": g_scoreboard,
    "snap zoom": zoom_gen((0.9, 1.6), (0.22, 0.3), (1.45, 1.6), False), "crash zoom": zoom_gen((0.9, 1.6), (0.1, 0.14), (1.9, 2.0), False),
    "Ken Burns effect": g_kenburns, "blur-in": g_blurin, "rack focus": g_rack, "tilt-shift lens": g_tiltshift, "split diopter": g_splitdiop,
    "windowbox": g_windowbox, "1:1 square": bars_gen(H // 2 * 2, H, W, H), "4:5": bars_gen(int(H * 0.8) // 2 * 2, H, W, H), "4:3": bars_gen(int(H * 4 / 3) // 2 * 2, H, W, H),
    "pan-and-scan": g_panscan, "skew": g_skew, "perspective": g_perspective, "distortion": g_wave,
    "picture-in-picture": g_pip, "triptych": g_triptych, "multi-screen": g_multiscreen, "mirrored fill": g_mirrorfill, "reflections": g_reflect,
    "rewind effect": g_rewind, "speed ramp up": ramp_gen([0.5, 0.75, 1.1, 1.5, 1.9, 2.2], "up"), "speed ramp down": ramp_gen([2.2, 1.9, 1.5, 1.1, 0.75, 0.5], "down"),
    "slow-fast-slow": ramp_gen([0.5, 1.1, 2.0, 2.0, 1.1, 0.5], "sfs"), "extended hold": g_exthold, "impact frame": g_impact, "flash cut": g_flashcut,
    "luma fade": xfade_gen("fadegrays", 0.7, 1.1), "dissolve": xfade_gen("dissolve", 0.7, 1.1), "zoom transition": xfade_gen("zoomin", 0.7, 1.0),
    "near-freeze": g_nearfreeze, "pulse": g_pulse, "glow pulse": g_glowpulse,
    "scale-in": g_scalein, "pop-up": g_popup, "slide-in": g_slidein, "drop-in": g_dropin, "bounce-in": g_bouncein,
}

if __name__ == "__main__":
    gen.GEN.update(GEN4)
    if len(sys.argv) < 5: sys.argv += list(GEN4)
    gen.main()
