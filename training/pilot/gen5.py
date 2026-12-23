#!/usr/bin/env python3
"""Batch 5 generators (round 4 names). Same contract as gen.py ... gen4.py: g(src, t0, rng, out) -> (params, test).
Most effects here are made in numpy and piped to ffmpeg.
usage: gen5.py SRC_DIR OUT_DIR N_PER_NAME [name ...]"""
import sys, os, math, glob, subprocess
import numpy as np, cv2
import gen, gen2, gen3, gen4
from gen import W, H, FPS, DUR, BASE, encode, luma, run, frames, src_ref, probe_dur
from gen2 import sat, lap, corr, est_scale
from gen3 import mid, p, pick2, xfade_gen
from gen4 import others, hsv

N = int(DUR * FPS)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p"]
WORDS = ["GOAL", "FINAL", "WINNER", "NEXT", "LIVE", "RISE", "POWER", "SPEED", "CHAMPION", "DREAM", "FOCUS", "UNITED", "MATCH", "VICTORY", "FUTURE", "ENERGY", "STORY", "WILD"]
NAMES = ["Alex Morgan", "Sam Rivera", "Jordan Lee", "Chris Dalton", "Maya Okoye", "Leo Brandt", "Nina Alvarez"]


def raw(src, t0, dur=DUR + 0.4, vf=BASE):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{dur:.2f}", "-i", src, "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    o = subprocess.run(cmd, capture_output=True).stdout
    a = np.frombuffer(o, np.uint8); n = len(a) // (W * H * 3)
    return a[: n * W * H * 3].reshape(n, H, W, 3).astype(np.float32)


def wr(fr, out):
    fr = np.clip(np.asarray(fr), 0, 255).astype(np.uint8)
    if len(fr) < N: fr = np.concatenate([fr, np.repeat(fr[-1:], N - len(fr), 0)])
    fr = np.ascontiguousarray(fr[:N])
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an"] + ENC + [out]
    r = subprocess.run(cmd, input=fr.tobytes(), capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[-300:])


def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def moving(r): return float(np.abs(np.diff(luma(r), axis=0)).mean())


def two(src, rng):
    s2, t2 = pick2(src, rng); return s2, t2


# ---------------------------------------------------------------- grades / noise
def g_blown(src, t0, rng, out):
    a = rng.uniform(0.5, 0.6)
    T = int(a * 255); S = rng.uniform(4.0, 6.0); ex = f"if(lt(val\\,{T})\\,val\\,min(255\\,({T}+(val-{T})*{S:.1f})))"
    encode(f"{BASE},lutrgb=r='{ex}':g='{ex}':b='{ex}'", src, t0, out)
    def t(f, r):
        fr_f = (luma(f) >= 250).mean(); fr_r = (luma(r) >= 250).mean()
        return p(r, 95) > 150 and fr_f > fr_r + 0.06 and abs(p(f, 25) - p(r, 25)) < 14
    return {"a": a}, t


def g_crushed(src, t0, rng, out):
    b = rng.uniform(0.28, 0.36)
    encode(f"{BASE},curves=all='0/0 {b:.2f}/0 {b + 0.3:.2f}/{b + 0.22:.2f} 1/1'", src, t0, out)
    def t(f, r):
        lf, lr = luma(f), luma(r)
        return ((lr > 6) & (lr < 80)).mean() > 0.3 and (lf <= 6).mean() > (lr <= 6).mean() + 0.25 and abs(p(f, 92) - p(r, 92)) < 40
    return {"b": b}, t


def g_sensornoise(src, t0, rng, out):
    fr = raw(src, t0)[:N]; l = luma(fr)[..., None] / 255.0
    sig = 48 * (1 - l) ** 1.6 + 6
    n = np.random.default_rng(rng.randrange(1 << 30)).normal(0, 1, fr.shape).astype(np.float32)
    wr(fr + n * sig, out)
    def t(f, r):
        fm = mid(f); hf = np.abs(fm - cv2.blur(fm, (5, 5))).mean(axis=2); rm = mid(r); hr = np.abs(rm - cv2.blur(rm, (5, 5))).mean(axis=2)
        dk = luma(rm[None])[0] < 80
        return dk.mean() > 0.2 and hf[dk].mean() > 4.5 and hf[dk].mean() > 2.5 * hr[dk].mean()
    return {}, t


def g_pixelsort(src, t0, rng, out):
    fr = raw(src, t0)[:N]; L = rng.choice([32, 56, 112]); y0s = rng.uniform(0, 80); hb = int(rng.uniform(130, 170)); res = []
    for i, f in enumerate(fr):
        y0 = int(y0s + 50 * math.sin(i / N * 3.1416))
        band = f[y0:y0 + hb].copy(); hh = band.shape[0]
        seg = band[:, : (W // L) * L].reshape(hh, W // L, L, 3); l = luma(seg)
        idx = np.argsort(l, axis=2); seg = np.take_along_axis(seg, idx[..., None], axis=2)
        band[:, : (W // L) * L] = seg.reshape(hh, (W // L) * L, 3); g = f.copy(); g[y0:y0 + hb] = band; res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        fm = luma(mid(f)); rm = luma(mid(r)); k = int(1 + 0)
        def frac(l):
            c = 0; n = 0
            for y in range(40, 250, 4):
                for s in range(0, (W // L) * L, L):
                    seg = l[y, s:s + L]; n += 1; c += (np.diff(seg) >= -3).mean() > 0.9 and seg.std() > 15
            return c / max(n, 1)
        return frac(fm) > 0.12 and frac(fm) > frac(rm) + 0.1
    return {"L": L}, t


# ---------------------------------------------------------------- overlays
def draw_glow_dot(img, x, y, r, col, a=1.0):
    cv2.circle(img, (int(x), int(y)), int(r), col, -1, cv2.LINE_AA)


def g_sparks(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ox, oy = rng.uniform(0.25, 0.75) * W, rng.uniform(0.4, 0.8) * H; tb = rng.uniform(0.2, 0.9)
    k = 70; ang = np.array([rng.uniform(-math.pi, 0) for _ in range(k)]); sp = np.array([rng.uniform(90, 330) for _ in range(k)]); life = np.array([rng.uniform(0.5, 1.1) for _ in range(k)])
    res = []
    for i, f in enumerate(fr):
        ov = np.zeros_like(f); tt = i / FPS - tb
        if tt > 0:
            for j in range(k):
                if tt < life[j]:
                    x = ox + math.cos(ang[j]) * sp[j] * tt; y = oy + math.sin(ang[j]) * sp[j] * tt + 260 * tt * tt
                    x2 = ox + math.cos(ang[j]) * sp[j] * (tt - 0.05); y2 = oy + math.sin(ang[j]) * sp[j] * (tt - 0.05) + 260 * (tt - 0.05) ** 2
                    c = (255, int(200 - 90 * tt / life[j]), int(80 * (1 - tt / life[j])))
                    cv2.line(ov, (int(x2), int(y2)), (int(x), int(y)), c, 2, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.0) * 1.6 + ov
        res.append(np.minimum(f + ov, 255))
    wr(np.array(res), out)
    def t(f, r):
        d = np.abs(f - r).max(axis=3); c = [(d[i] > 90).sum() for i in range(N)]
        warm = [((f[i][..., 0] > 235) & (f[i][..., 1] > 120) & (f[i][..., 2] < 150) & (d[i] > 60)).sum() for i in range(N)]
        return max(c) > 120 and max(warm) > 60 and c[0] < 40 and max(c) < 12000
    return {}, t


def g_particles(src, t0, rng, out):
    fr = raw(src, t0)[:N]; k = rng.randint(90, 160); g = np.random.default_rng(rng.randrange(1 << 30))
    X = g.uniform(0, W, k); Y = g.uniform(0, H, k); R = g.uniform(1.5, 4.0, k); VX = g.uniform(-25, 25, k); VY = g.uniform(15, 70, k) * rng.choice([1, -1]); A = g.uniform(0.6, 1.0, k)
    tint = rng.choice([(255, 255, 255), (255, 235, 190), (200, 225, 255)]); res = []
    for i, f in enumerate(fr):
        ov = np.zeros_like(f); al = np.zeros((H, W), np.float32); tt = i / FPS
        for j in range(k):
            x = (X[j] + VX[j] * tt) % W; y = (Y[j] + VY[j] * tt) % H
            cv2.circle(al, (int(x), int(y)), int(round(R[j])), float(A[j]), -1, cv2.LINE_AA)
        al = cv2.GaussianBlur(al, (0, 0), 0.7)[..., None]
        res.append(f * (1 - al) + np.array(tint, np.float32) * al)
    wr(np.array(res), out)
    def t(f, r):
        d = np.abs(f - r).max(axis=3); fracs = [(d[i] > 50).mean() for i in (4, 16, 30, 44)]
        return all(0.004 < x < 0.08 for x in fracs)
    return {"k": k}, t


# ---------------------------------------------------------------- camera / geometry
def zoom_frame(f, s, cx=None, cy=None):
    cx = W / 2 if cx is None else cx; cy = H / 2 if cy is None else cy
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def scale_series(f, r, idx):
    return [est_scale(f[i], r[i])[0] for i in idx]


def g_zoomout(src, t0, rng, out):
    fr = raw(src, t0)[:N]; s0 = rng.uniform(1.45, 1.8); u = np.linspace(0, 1, N); e = u * u * (3 - 2 * u); s = s0 + (1.0 - s0) * (0.55 * u + 0.45 * e)
    wr(np.array([zoom_frame(f, si) for f, si in zip(fr, s)]), out)
    def t(f, r):
        a = scale_series(f, r, [2, 24, N - 3])
        return a[0] > 1.3 and a[2] < 1.15 and a[0] > a[1] > a[2] - 0.001
    return {"s0": s0}, t


def crop_scaled(f, s, cx, cy):
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def best_cy(f, r, s, a_, b_):
    best = (-2, None)
    for cy in np.linspace(a_, b_, 15):
        c = corr(luma(f[None])[0], luma(crop_scaled(r, s, W / 2, cy)[None])[0])
        if c > best[0]: best = (c, cy)
    return best[1], best[0]


def tilt_gen(up):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; s = rng.uniform(1.4, 1.6); lo = H / 2 / s * 1.0 + 0; a, b = H / (2 * s), H - H / (2 * s)
        u = np.linspace(0, 1, N); e = u * u * (3 - 2 * u); cy = (b + (a - b) * e) if up else (a + (b - a) * e)
        wr(np.array([crop_scaled(f, s, W / 2, c) for f, c in zip(fr, cy)]), out)
        def t(f, r):
            c0, k0 = best_cy(f[3], r[3], s, a, b); c1, k1 = best_cy(f[N - 4], r[N - 4], s, a, b)
            return k0 > 0.75 and k1 > 0.75 and ((c0 - c1) > 0.5 * (b - a) if up else (c1 - c0) > 0.5 * (b - a))
        return {"s": s}, t
    return g


def g_rolling(src, t0, rng, out):
    fr = raw(src, t0)[:N]; A = rng.uniform(26, 44); fq = rng.uniform(0.9, 1.4); ph = rng.uniform(0, 6.28); res = []
    ys = np.arange(H, dtype=np.float32)
    for i, f in enumerate(fr):
        s = math.sin(2 * math.pi * fq * i / FPS + ph); dx = A * s * (ys / H - 0.5) + 0.35 * A * s
        mx = (np.arange(W, dtype=np.float32)[None, :] - dx[:, None]).astype(np.float32); my = np.repeat(ys[:, None], W, 1)
        res.append(cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    wr(np.array(res), out)
    def t(f, r):
        d = []
        for i in range(2, N - 2, 3):
            a = luma(f[i]); b = luma(r[i])
            (sx1, _), _ = cv2.phaseCorrelate(b[:70].astype(np.float32), a[:70].astype(np.float32)); (sx2, _), _ = cv2.phaseCorrelate(b[-70:].astype(np.float32), a[-70:].astype(np.float32))
            d.append(sx1 - sx2)
        d = np.array(d); return d.max() - d.min() > 14 and (d.max() > 5 and d.min() < -5)
    return {"A": A}, t


def g_dolly(src, t0, rng, out):
    fr = raw(src, t0)[:N]; zmax = rng.uniform(1.5, 1.8); grow = rng.random() < 0.5; ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xs - W / 2, ys - H / 2; r = np.sqrt(dx * dx + dy * dy); w = sstep(0.16 * H, 0.52 * H, r); res = []
    for i, f in enumerate(fr):
        u = i / (N - 1); u = u if grow else 1 - u; sc = 1 + (zmax - 1) * u * w
        mx = W / 2 + dx / sc; my = H / 2 + dy / sc; res.append(cv2.remap(f, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    wr(np.array(res), out)
    def t(f, r):
        i = N - 3 if grow else 2; a, b = luma(f[i]), luma(r[i]); cy, cx = slice(H // 2 - 22, H // 2 + 22), slice(W // 2 - 40, W // 2 + 40)
        return corr(a[cy, cx], b[cy, cx]) > 0.85 and corr(a[:50, :], b[:50, :]) < 0.55 and corr(a[-50:, :], b[-50:, :]) < 0.6
    return {"zmax": zmax, "grow": grow}, t


def g_anticipation(src, t0, rng, out):
    fr = raw(src, t0)[:N]; s0 = 1.22; sd = rng.uniform(1.04, 1.1); s1 = rng.uniform(1.6, 1.8); tt = np.arange(N) / FPS
    s = np.where(tt < 0.45, s0 + (sd - s0) * sstep(0, 0.45, tt), np.where(tt < 0.8, sd + (s1 - sd) * sstep(0.45, 0.8, tt), s1 + 0.05 * (tt - 0.8)))
    wr(np.array([zoom_frame(f, si) for f, si in zip(fr, s)]), out)
    def t(f, r):
        a = scale_series(f, r, [1, 7, 16, 24, N - 3])
        return a[1] < a[0] - 0.05 and a[4] > a[0] + 0.3
    return {"sd": sd, "s1": s1}, t


def g_squash(src, t0, rng, out):
    fr = raw(src, t0)[:N]; A = rng.uniform(0.16, 0.24); fq = rng.uniform(1.6, 2.4); base = 1.28; res = []
    for i, f in enumerate(fr):
        k = A * math.sin(2 * math.pi * fq * i / FPS) * math.exp(-i / FPS / 1.8); sx, sy = base * (1 + k), base / (1 + k) * 1.0
        M = np.float32([[sx, 0, W / 2 * (1 - sx)], [0, sy, H / 2 * (1 - sy)]]); res.append(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    wr(np.array(res), out)
    def t(f, r):
        rat = []
        for i in range(0, N, 4):
            a = luma(f[i]); b = luma(r[i]); best = (-2, 1, 1)
            for sx in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
                for sy in (1.0, 1.1, 1.2, 1.3, 1.4, 1.5):
                    M = np.float32([[sx, 0, W / 2 * (1 - sx)], [0, sy, H / 2 * (1 - sy)]]); c = corr(cv2.resize(a, (112, 63)), cv2.resize(cv2.warpAffine(b, M, (W, H), borderMode=cv2.BORDER_REPLICATE), (112, 63)))
                    if c > best[0]: best = (c, sx, sy)
            rat.append(best[1] / best[2])
        rat = np.array(rat); return rat.max() > 1.08 and rat.min() < 0.93
    return {"A": A}, t


def g_turbulence(src, t0, rng, out):
    fr = raw(src, t0)[:N]; g = np.random.default_rng(rng.randrange(1 << 30)); K = 7; amp = rng.uniform(9, 14)
    def field():
        a = cv2.GaussianBlur(g.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 28); return a / a.std()
    FX = [field() for _ in range(K)]; FY = [field() for _ in range(K)]; ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); res = []
    for i, f in enumerate(fr):
        u = i / (N - 1) * (K - 1) * 0.999; k = int(u); a = u - k; dx = (FX[k] * (1 - a) + FX[k + 1] * a) * amp; dy = (FY[k] * (1 - a) + FY[k + 1] * a) * amp
        res.append(cv2.remap(f, xs + dx, ys + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
    wr(np.array(res), out)
    def t(f, r):
        c = np.mean([corr(luma(f[i]), luma(r[i])) for i in range(3, N, 6)])
        sh = [cv2.phaseCorrelate(luma(r[i]).astype(np.float32), luma(f[i]).astype(np.float32))[0] for i in range(3, N, 8)]
        return 0.35 < c < 0.9 and max(abs(a) + abs(b) for a, b in sh) < 9
    return {"amp": amp}, t


def g_denoise(src, t0, rng, out):
    fr = raw(src, t0)[:N]; res = []
    for f in fr:
        a = f.astype(np.uint8);
        for _ in range(3): a = cv2.bilateralFilter(a, 9, 55, 7)
        res.append(a.astype(np.float32))
    wr(np.array(res), out)
    def t(f, r):
        def edge(x): m = luma(mid(x)); g = np.hypot(cv2.Sobel(m, cv2.CV_32F, 1, 0), cv2.Sobel(m, cv2.CV_32F, 0, 1)); return float(np.percentile(g, 97))
        return lap(f) < 0.45 * lap(r) and lap(r) > 8 and edge(f) > 0.7 * edge(r)
    return {}, t


def g_silhouette(src, t0, rng, out):
    fr = raw(src, t0)[:N]; l0 = luma(fr[::8]); T = float(np.percentile(l0, rng.uniform(35, 50))); res = []
    for f in fr:
        m = sstep(T - 6, T + 6, luma(f[None])[0])[..., None]; res.append(np.clip(f * 1.15 + 10, 0, 255) * m)
    wr(np.array(res), out)
    def t(f, r):
        lf = luma(f); fb = (lf < 14).mean()
        return 0.3 < fb < 0.7 and p(f, 90) > 0.85 * p(r, 90) and p(r, 25) > 14
    return {"T": T}, t


def g_chiaro(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ang = rng.uniform(0, 2 * math.pi); ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); d = ((xs - W / 2) * math.cos(ang) + (ys - H / 2) * math.sin(ang)) / (W / 2)
    c = rng.uniform(-0.1, 0.25); m = 0.08 + 0.92 * sstep(c + 0.05, c - 0.55, d); m = m[..., None]
    wr(np.clip((fr * m - 128 * (1 - m) * 0.0) * 1.0, 0, 255) * 1.0 + 0, out)
    def t(f, r):
        fm, rm = luma(mid(f)), luma(mid(r)); ratio = (fm.mean() + 1) / (rm.mean() + 1)
        hi = d < c - 0.25; lo = d > c + 0.1
        return rm.mean() > 70 and ratio < 0.75 and fm[hi].mean() > 0.78 * rm[hi].mean() and fm[lo].mean() < 0.2 * rm[lo].mean() + 5
    return {"ang": ang}, t


def g_warmcool(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ang = rng.choice([0.0, math.pi, math.pi / 2, -math.pi / 2, 0.5, math.pi + 0.5]); ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    d = ((xs - W / 2) * math.cos(ang) + (ys - H / 2) * math.sin(ang)) / (W / 2); wm = sstep(-0.12, 0.12, d)[..., None]; s = rng.uniform(0.45, 0.6)
    warm = np.array([1 + s, 1.0, 1 - s], np.float32); cool = np.array([1 - s, 1.0, 1 + s], np.float32)
    wr(fr * (cool * wm + warm * (1 - wm)), out)
    def t(f, r):
        fm, rm = mid(f), mid(r); rb = (fm[..., 0] - fm[..., 2]) - (rm[..., 0] - rm[..., 2]); a = rb[d < -0.4].mean(); b = rb[d > 0.4].mean()
        return a > 22 and b < -22
    return {"s": s}, t


# ---------------------------------------------------------------- text / graphics
FONT = cv2.FONT_HERSHEY_DUPLEX


def text_size(txt, scale, th): return cv2.getTextSize(txt, FONT, scale, th)[0]


def put(img, txt, org, scale, th, col=(255, 255, 255), shadow=True):
    u = np.clip(img, 0, 255).astype(np.uint8)
    if shadow: cv2.putText(u, txt, (org[0] + 2, org[1] + 2), FONT, scale, (0, 0, 0), th + 2, cv2.LINE_AA)
    cv2.putText(u, txt, org, FONT, scale, col, th, cv2.LINE_AA); img[...] = u


def diffcount(f, r, i, th=70): return int((np.abs(f[i] - r[i]).max(axis=2) > th).sum())


def g_typeon(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["Welcome to the final match", "The story begins here", "Two minutes to kickoff", "Never stop moving forward", "This is where it starts"]); sc = rng.uniform(0.9, 1.1); th = 2
    tw, thh = text_size(txt, sc, th); x0 = (W - tw) // 2; y0 = int(rng.uniform(0.55, 0.85) * H); res = []
    for i, f in enumerate(fr):
        g = f.copy(); k = min(len(txt), int(max(0, (i / FPS - 0.2)) * 14))
        if k > 0 or True:
            s = txt[:k]; cur = "|" if (i // 4) % 2 == 0 or k < len(txt) else ""
            put(g, s + cur, (x0, y0), sc, th)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        c = [diffcount(f, r, i, 90) for i in (3, 14, 26, 44)]
        return c[0] < 200 and c[1] > c[0] + 80 and c[2] > c[1] * 1.2 and c[3] > c[2] and c[3] > 700
    return {"txt": txt}, t


def g_lowerthird(src, t0, rng, out):
    fr = raw(src, t0)[:N]; name = rng.choice(NAMES); sub = rng.choice(["Midfielder", "Head Coach", "Reporter", "Commentator", "Captain"]); y = int(rng.uniform(0.66, 0.78) * H); bh = 52; bw = int(rng.uniform(0.42, 0.55) * W)
    col = tuple(int(c) for c in rng.choice([(200, 30, 40), (20, 90, 200), (240, 170, 20), (20, 20, 20)])); res = []
    for i, f in enumerate(fr):
        tt = i / FPS; ein = sstep(0.2, 0.75, tt); eout = 1 - sstep(2.35, 2.85, tt); e = ein * eout; x = int(-bw + (bw + 24) * e)
        g = f.copy()
        if e > 0.01:
            ov = g.copy(); cv2.rectangle(ov, (x, y), (x + bw, y + bh), col, -1); g = g * 0.12 + ov * 0.88
            put(g, name, (x + 12, y + 24), 0.7, 2); put(g, sub, (x + 12, y + 44), 0.45, 1, (235, 235, 235), False)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        c = [diffcount(f, r, i, 60) for i in (1, 12, 24, 36, N - 2)]
        return c[0] < 150 and c[2] > 2500 and c[3] > 2500 and c[4] < c[2] * 0.4
    return {"name": name}, t


def g_titlecard(src, t0, rng, out):
    word = rng.choice(WORDS); bg0 = np.array([rng.randint(10, 60), rng.randint(10, 60), rng.randint(10, 80)], np.float32); bg1 = bg0 + rng.randint(25, 70)
    ys = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]; bg = bg0 * (1 - ys) + bg1 * ys; bg = np.repeat(bg, W, 1); sc = rng.uniform(2.0, 3.0); th = 4; res = []
    tw, thh = text_size(word, sc, th)
    while tw > 0.85 * W: sc *= 0.9; tw, thh = text_size(word, sc, th)
    col = tuple(int(c) for c in rng.choice([(255, 255, 255), (255, 230, 120), (255, 255, 255)]))
    for i in range(N):
        g = bg.copy(); a = sstep(0.15, 0.7, i / FPS); s2 = sc * (0.94 + 0.06 * (i / N)); tw, thh = text_size(word, s2, th); lay = g.copy(); put(lay, word, ((W - tw) // 2, (H + thh) // 2), s2, th, col)
        res.append(g * (1 - a) + lay * a)
    wr(np.array(res), out)
    def t(f, r):
        m = mid(f); l = luma(m[None])[0]; bgp = np.percentile(l, 40); txt = (l > bgp + 90).mean()
        return 0.015 < txt < 0.22 and luma(f[1:2])[0].std() < 40 and (np.abs(np.diff(luma(f), axis=0)).mean() < 3)
    return {"word": word}, t


def g_kinetic(src, t0, rng, out):
    fr = raw(src, t0)[:N] * 0.38; words = rng.sample(WORDS, 4); res = []; plan = []
    for k, w in enumerate(words):
        sc = rng.uniform(1.4, 2.6); th = 3 if sc < 2 else 5; tw, thh = text_size(w, sc, th)
        while tw > 0.9 * W: sc *= 0.9; tw, thh = text_size(w, sc, th)
        plan.append((w, sc, th, tw, thh, rng.uniform(0.1, 0.9), rng.uniform(0.25, 0.85)))
    for i, f in enumerate(fr):
        g = f.copy(); tt = i / FPS; k = min(3, int(tt / 0.72)); lt = tt - k * 0.72; w, sc, th, tw, thh, px, py = plan[k]
        pop = 0.5 + 0.5 * sstep(0, 0.14, lt) + 0.12 * math.sin(min(lt, 0.3) / 0.3 * 3.14); s2 = sc * min(pop, 1.1)
        tw2, thh2 = text_size(w, s2, th); x = int((W - tw2) * px); y = int(thh2 + (H - thh2 - 8) * py)
        put(g, w, (x, y), s2, th); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        base = luma(r) * 0.38; ms = []
        for i in (8, 20, 32, 44):
            d = np.abs(luma(f[i]) - base[i]) > 60; yy, xx = np.nonzero(d); ms.append((d.mean(), xx.mean() if len(xx) else 0, yy.mean() if len(yy) else 0))
        mv = max(math.hypot(a[1] - b[1], a[2] - b[2]) for a in ms for b in ms)
        return all(m[0] > 0.008 for m in ms) and mv > 30
    return {"words": words}, t


def g_textmask(src, t0, rng, out):
    fr = raw(src, t0)[:N]; word = rng.choice([w for w in WORDS if 4 <= len(w) <= 8]); sc = 6.0; th = 22
    tw, thh = text_size(word, sc, th)
    while tw > 0.92 * W or thh > 0.7 * H: sc *= 0.93; th = max(8, int(th * 0.93)); tw, thh = text_size(word, sc, th)
    m = np.zeros((H, W), np.uint8); cv2.putText(m, word, ((W - tw) // 2, (H + thh) // 2), cv2.FONT_HERSHEY_DUPLEX, sc, 255, th, cv2.LINE_AA); m = (m.astype(np.float32) / 255)[..., None]
    wr(fr * m, out)
    def t(f, r):
        fm, rm = luma(mid(f)), luma(mid(r)); nb = fm > 25
        return 0.05 < nb.mean() < 0.4 and np.abs(fm[nb] - rm[nb]).mean() < 14 and (fm < 6).mean() > 0.55
    return {"word": word}, t


def g_drawon(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = tuple(int(c) for c in rng.choice([(255, 255, 255), (255, 220, 40), (255, 70, 70), (60, 220, 255)])); y0 = rng.uniform(0.3, 0.7) * H; A = rng.uniform(25, 60); fq = rng.uniform(1.0, 2.0)
    pts = np.array([[x, y0 + A * math.sin(fq * x / W * 6.28)] for x in np.linspace(14, W - 14, 120)], np.float32); res = []
    for i, f in enumerate(fr):
        u = sstep(0.1, 2.2, i / FPS); n = max(2, int(len(pts) * u)); g = f.copy(); ov = np.zeros_like(f)
        cv2.polylines(ov, [pts[:n].astype(np.int32)], False, col, 5, cv2.LINE_AA)
        a = ov.max(axis=2, keepdims=True) > 0; g = np.where(a, ov, g); cv2.circle(g, tuple(int(v) for v in pts[n - 1]), 6, (255, 255, 255), -1, cv2.LINE_AA); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        c = [diffcount(f, r, i, 80) for i in (3, 12, 24, 40, N - 2)]
        return c[0] < 120 and c[1] > c[0] + 100 and c[2] > c[1] * 1.15 and c[3] > c[2] and c[4] > 1000
    return {}, t


def g_pathanim(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = tuple(int(c) for c in rng.choice([(255, 60, 60), (255, 220, 40), (60, 200, 255), (255, 255, 255)])); rr = rng.randint(11, 18); y0 = rng.uniform(0.3, 0.7) * H; A = rng.uniform(30, 70); res = []; pos = []
    for i, f in enumerate(fr):
        u = sstep(0.1, 2.7, i / FPS); x = 30 + (W - 60) * u; y = y0 + A * math.sin(u * 6.28 * rng.random() * 0 + u * 6.28); pos.append((x, y))
        g = f.copy(); cv2.circle(g, (int(x), int(y)), rr + 2, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(g, (int(x), int(y)), rr, col, -1, cv2.LINE_AA); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        cs = []
        for i in (4, 14, 24, 34, 44):
            d = np.abs(f[i] - r[i]).max(axis=2) > 70; yy, xx = np.nonzero(d);
            if d.sum() < 200 or d.sum() > 2600: return False
            cs.append((xx.mean(), yy.mean()))
        return sum(math.hypot(cs[k + 1][0] - cs[k][0], cs[k + 1][1] - cs[k][1]) for k in range(4)) > 150
    return {}, t


def g_safearea(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = rng.choice([(255, 255, 255), (255, 235, 60), (80, 255, 120)]); a1, a2 = 0.9, 0.8; res = []
    ov = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W, 1), np.float32)
    for a in (a1, a2):
        x0, y0 = int(W * (1 - a) / 2), int(H * (1 - a) / 2); cv2.rectangle(ov, (x0, y0), (W - x0, H - y0), col, 2); cv2.rectangle(m, (x0, y0), (W - x0, H - y0), 1.0, 2)
    cv2.line(ov, (W // 2 - 10, H // 2), (W // 2 + 10, H // 2), col, 2); cv2.line(ov, (W // 2, H // 2 - 10), (W // 2, H // 2 + 10), col, 2); cv2.line(m, (W // 2 - 10, H // 2), (W // 2 + 10, H // 2), 1.0, 2); cv2.line(m, (W // 2, H // 2 - 10), (W // 2, H // 2 + 10), 1.0, 2)
    wr(fr * (1 - m) + ov * m, out)
    def t(f, r):
        fm, rm = luma(mid(f)), luma(mid(r)); y1 = int(H * 0.05); y2 = int(H * 0.1)
        def line(y): return np.abs(fm[y - 2:y + 3, 60:W - 60].max(axis=0) - rm[y - 2:y + 3, 60:W - 60].max(axis=0)).mean()
        d = np.abs(f - r).max(axis=3)
        return (d[:, y1 - 2:y1 + 3, 60:-60] > 40).mean() > 0.45 and (d[:, y2 - 2:y2 + 3, 60:-60] > 40).mean() > 0.45 and d[:, 60:70, 120:140].mean() < 20
    return {}, t


def g_thirds(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = rng.choice([(255, 255, 255), (255, 235, 60)]); ov = np.zeros((H, W, 3), np.float32); m = np.zeros((H, W, 1), np.float32)
    for k in (1, 2):
        x = W * k // 3; y = H * k // 3; cv2.line(ov, (x, 0), (x, H), col, 2); cv2.line(m, (x, 0), (x, H), 1.0, 2); cv2.line(ov, (0, y), (W, y), col, 2); cv2.line(m, (0, y), (W, y), 1.0, 2)
    wr(fr * (1 - 0.85 * m) + ov * 0.85 * m, out)
    def t(f, r):
        d = np.abs(f - r).max(axis=3).mean(axis=0)
        v = np.mean([d[:, W // 3 + o].mean() for o in (0, 1)]); v2 = np.mean([d[:, 2 * W // 3 + o].mean() for o in (0, 1)]); h1 = np.mean([d[H // 3 + o, :].mean() for o in (0, 1)]); h2 = np.mean([d[2 * H // 3 + o, :].mean() for o in (0, 1)])
        base = d[20:80, 20:100].mean()
        return min(v, v2, h1, h2) > 25 and base < 14
    return {}, t


def g_bokeh(src, t0, rng, out):
    fr = raw(src, t0)[:N]; g = np.random.default_rng(rng.randrange(1 << 30)); k = rng.randint(14, 26)
    X = g.uniform(0, W, k); Y = g.uniform(0, H, k); R = g.uniform(12, 30, k); VX = g.uniform(-14, 14, k); VY = g.uniform(-10, 10, k); PH = g.uniform(0, 6.28, k)
    CL = np.array([[255, 240, 200], [255, 200, 140], [200, 230, 255], [255, 255, 255], [255, 170, 190]], np.float32)[g.integers(0, 5, k)]; res = []
    for i, f in enumerate(fr):
        tt = i / FPS; ov = np.zeros_like(f)
        for j in range(k):
            a = 0.4 + 0.25 * math.sin(tt * 1.5 + PH[j]); c = CL[j] * a; x = (X[j] + VX[j] * tt) % W; y = (Y[j] + VY[j] * tt) % H
            lay = np.zeros((H, W, 3), np.float32); cv2.circle(lay, (int(x), int(y)), int(R[j]), tuple(float(v) for v in c), -1, cv2.LINE_AA); cv2.circle(lay, (int(x), int(y)), int(R[j]), tuple(float(v) * 1.5 for v in c), 2, cv2.LINE_AA); ov += lay
        bg = cv2.GaussianBlur(f, (0, 0), 1.6)
        res.append(np.minimum(bg * 0.92 + ov * 0.9, 255))
    wr(np.array(res), out)
    def t(f, r):
        d = (luma(f) - luma(r)); return d.mean() > 8 and (d > 25).mean() > 0.12 and d.mean(axis=0).std() > 5
    return {"k": k}, t


def g_volumetric(src, t0, rng, out):
    fr = raw(src, t0)[:N]; cx = rng.uniform(0.2, 0.8) * W; cy = rng.uniform(-0.1, 0.35) * H; thr = 190; col = np.array(rng.choice([(255, 240, 200), (255, 255, 255), (255, 220, 160)]), np.float32) / 255; res = []
    for f in fr:
        l = luma(f[None])[0]; hi = f * sstep(thr - 10, thr + 10, l)[..., None]; acc = np.zeros_like(f)
        for s in np.linspace(1.0, 1.9, 12):
            M = np.float32([[1 / s, 0, cx * (1 - 1 / s)], [0, 1 / s, cy * (1 - 1 / s)]]); acc += cv2.warpAffine(hi, M, (W, H), flags=cv2.INTER_LINEAR)
        acc /= 12; res.append(np.minimum(f + acc * 2.6 * col, 255))
    wr(np.array(res), out)
    def t(f, r):
        d = luma(f) - luma(r); return p(r, 97) > 190 and d.mean() > 5 and (d > 10).mean() > 0.2 and d.mean(axis=0).std() > 2
    return {}, t


def g_timedisp(src, t0, rng, out):
    D = 14; fr = raw(src, max(t0 - 0.0, 0), dur=DUR + 1.3)
    if len(fr) < N + D: fr = np.concatenate([fr, np.repeat(fr[-1:], N + D - len(fr), 0)])
    flip = rng.random() < 0.5; dl = np.round(np.linspace(0, D, W)).astype(int)
    if flip: dl = dl[::-1]
    res = []
    for i in range(N):
        out_ = np.empty((H, W, 3), np.float32)
        for d in range(D + 1):
            cols = np.nonzero(dl == d)[0]
            if len(cols): out_[:, cols] = fr[i + D - d][:, cols]
        res.append(out_)
    wr(np.array(res), out)
    def t(f, r):
        if moving(r) < 1.6: return False
        d = np.abs(f - r).mean(axis=(0, 1, 3)); L, R = d[: W // 4].mean(), d[-W // 4:].mean()
        return max(R / (L + 0.3), L / (R + 0.3)) > 2.2 and max(L, R) > 6
    return {"D": D, "flip": flip}, t


# ---------------------------------------------------------------- reveals / transitions with two clips
def mix_gen(fn, tin=(0.7, 1.2), dmin=0.7, dmax=1.1):
    """fn(a, b, u, i) -> frame ; u goes 0..1 across the transition"""
    def g(src, t0, rng, out):
        a = rng.uniform(*tin); d = rng.uniform(dmin, dmax); s2, t2 = two(src, rng)
        A = raw(src, t0)[:N]; B = raw(s2, t2)[:N]; ia = int(a * FPS); ib = int((a + d) * FPS); res = []
        for i in range(N):
            if i < ia: res.append(A[i])
            elif i >= ib: res.append(B[i])
            else: res.append(fn(A[i], B[i], (i - ia + 0.5) / (ib - ia), i))
        wr(np.array(res), out); r2 = src_ref(s2, t2)
        def t(f, r):
            pre = np.mean([corr(luma(f[i]), luma(r[i])) for i in range(2, max(3, ia - 2), 3)])
            post = np.mean([corr(luma(f[i]), luma(r2[i])) for i in range(ib + 2, N - 1, 3)])
            clipdiff = np.abs(luma(r[ib]) - luma(r2[ib])).mean() > 12
            im = (ia + ib) // 2; differs = np.abs(luma(f[im]) - luma(r[im])).mean() > 4 and np.abs(luma(f[im]) - luma(r2[im])).mean() > 4
            return pre > 0.9 and post > 0.9 and clipdiff and differs and mixcheck(f[im], r[im], r2[im])
        return {"a": a, "d": d, "src2": os.path.basename(s2)}, t
    return g


MIXREQ = {"on": False}
def mixcheck(f, a, b): return True


def hard_wipe_check(f, a, b, need_black=False):
    la, lb, lf = luma(a[None])[0], luma(b[None])[0], luma(f[None])[0]
    ina = np.abs(lf - la) < 20; inb = np.abs(lf - lb) < 20; blk = lf < 12
    cov = (ina | inb | blk).mean()
    return cov > 0.8 and 0.08 < inb.mean() < 0.92 and 0.08 < ina.mean() < 0.92


def spin_fn(a, b, u, i):
    e = u * u * (3 - 2 * u)
    def rot(f, ang, sc):
        M = cv2.getRotationMatrix2D((W / 2, H / 2), ang, sc); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ra = rot(a, 140 * e, 1 + 0.9 * e); rb = rot(b, -140 * (1 - e), 1 + 0.9 * (1 - e)); w = sstep(0.35, 0.65, u)
    o = ra * (1 - w) + rb * w; return cv2.GaussianBlur(o, (0, 0), 2.0 * math.sin(math.pi * u) + 0.01)


def star_poly(cx, cy, R, rot=-math.pi / 2):
    pts = []
    for k in range(10):
        rr = R if k % 2 == 0 else R * 0.42; an = rot + k * math.pi / 5; pts.append((cx + rr * math.cos(an), cy + rr * math.sin(an)))
    return np.array(pts, np.int32)


def star_fn(a, b, u, i):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [star_poly(W / 2, H / 2, 1.5 * W * (u * u * (3 - 2 * u)) + 2)], 255)
    m = (m > 0)[..., None]; return np.where(m, b, a)


def fgwipe_fn_factory(rng):
    wb = rng.uniform(0.35, 0.55) * W; col = np.array(rng.choice([(0, 0, 0), (10, 10, 10), (0, 0, 0)]), np.float32); ltr = rng.random() < 0.5
    def fn(a, b, u, i):
        c = -wb / 2 + (W + wb) * (u if ltr else 1 - u); xs = np.arange(W, dtype=np.float32)
        passed = (xs < c) if ltr else (xs > c); o = np.where(passed[None, :, None], b, a); bar = np.abs(xs - c) < wb / 2; o = np.where(bar[None, :, None], col, o); return o
    return fn


def stinger_fn_factory(rng):
    ang = rng.uniform(-0.45, 0.45); wb = rng.uniform(0.28, 0.4) * W; col = np.array(rng.choice([(255, 255, 255), (255, 60, 60), (255, 210, 30), (40, 160, 255)]), np.float32)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32); d = (xs - W / 2) * math.cos(ang) + (ys - H / 2) * math.sin(ang)
    def fn(a, b, u, i):
        c = -(W * 0.7 + wb) + (W * 1.4 + 2 * wb) * u; passed = d < c; o = np.where(passed[..., None], b, a); bar = (np.abs(d - c) < wb / 2)[..., None]
        shade = (0.75 + 0.25 * np.cos((d - c) / (wb / 2) * 1.2))[..., None]; return np.where(bar, col * shade, o)
    return fn


def two_gen(factory, tin=(0.7, 1.2), dmin=0.7, dmax=1.1):
    def g(src, t0, rng, out):
        fn = factory(rng); a = rng.uniform(*tin); d = rng.uniform(dmin, dmax); s2, t2 = two(src, rng)
        A = raw(src, t0)[:N]; B = raw(s2, t2)[:N]; ia = int(a * FPS); ib = int((a + d) * FPS); res = []
        for i in range(N):
            if i < ia: res.append(A[i])
            elif i >= ib: res.append(B[i])
            else: res.append(fn(A[i], B[i], (i - ia + 0.5) / (ib - ia), i))
        wr(np.array(res), out); r2 = src_ref(s2, t2)
        def t(f, r):
            pre = np.mean([corr(luma(f[i]), luma(r[i])) for i in range(2, max(3, ia - 2), 3)]); post = np.mean([corr(luma(f[i]), luma(r2[i])) for i in range(ib + 2, N - 1, 3)])
            clipdiff = np.abs(luma(r[ib]) - luma(r2[ib])).mean() > 12; im = (ia + ib) // 2
            return pre > 0.9 and post > 0.9 and clipdiff and np.abs(luma(f[im]) - luma(r[im])).mean() > 4 and np.abs(luma(f[im]) - luma(r2[im])).mean() > 4
        return {"a": a, "d": d}, t
    return g


def g_fgwipe(src, t0, rng, out):
    gg = two_gen(fgwipe_fn_factory, (0.8, 1.2), 0.7, 1.0); params, t0_ = gg(src, t0, rng, out)
    def t(f, r):
        if not t0_(f, r): return False
        a = params["a"]; d = params["d"]; im = int((a + d / 2) * FPS); lf = luma(f[im]); dark = (lf.max(axis=0) < 0) | ((lf < 14).mean(axis=0) > 0.9); return dark.sum() > 0.2 * W
    return params, t


def g_stinger(src, t0, rng, out):
    gg = two_gen(stinger_fn_factory, (0.8, 1.2), 0.6, 0.9); params, t0_ = gg(src, t0, rng, out)
    def t(f, r):
        if not t0_(f, r): return False
        a = params["a"]; d = params["d"]; im = int((a + d / 2) * FPS); m = f[im]; sv = hsv(m)
        bright = (sv[..., 2] > 200) & ((sv[..., 1] > 120) | (sv[..., 1] < 40)); return bright.mean() > 0.1
    return params, t


def g_starwipe(src, t0, rng, out):
    gg = two_gen(lambda rng: star_fn, (0.8, 1.2), 0.7, 1.0); params, t0_ = gg(src, t0, rng, out)
    s2 = None
    def t(f, r):
        return t0_(f, r)
    return params, t


# reveals from black
def reveal_gen(maskfn, dur=(0.9, 1.3)):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; d = rng.uniform(*dur); t1 = rng.uniform(0.1, 0.35); res = []; shapes = []
        for i, f in enumerate(fr):
            u = sstep(t1, t1 + d, i / FPS); m = maskfn(u, rng_state); res.append(f * m[..., None]); shapes.append(m)
        wr(np.array(res), out)
        def t(f, r):
            i = int((t1 + d * 0.5) * FPS); lf = luma(f[i]); nb = lf > 12;
            if not (0.12 < nb.mean() < 0.8): return False
            yy, xx = np.nonzero(nb); bw, bh = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1; fill = nb.sum() / (bw * bh)
            return maskfn.check(fill, bw, bh, nb) and corr(luma(f[N - 2]), luma(r[N - 2])) > 0.93 and luma(f[0]).mean() < 25
        return {"d": d}, t
    return g


rng_state = None


def rect_mask(u, _):
    m = np.zeros((H, W), np.float32)
    if u <= 0.003: return m
    w, h = max(4, int(W * 1.08 * u)), max(4, int(H * 1.08 * u)); x0, y0 = (W - w) // 2, (H - h) // 2; rad = min(18, w // 3, h // 3)
    cv2.rectangle(m, (x0 + rad, y0), (x0 + w - rad, y0 + h), 1.0, -1); cv2.rectangle(m, (x0, y0 + rad), (x0 + w, y0 + h - rad), 1.0, -1)
    for cx, cy in ((x0 + rad, y0 + rad), (x0 + w - rad, y0 + rad), (x0 + rad, y0 + h - rad), (x0 + w - rad, y0 + h - rad)): cv2.circle(m, (cx, cy), rad, 1.0, -1)
    return cv2.GaussianBlur(m, (0, 0), 0.8)


rect_mask.check = lambda fill, bw, bh, nb: fill > 0.9 and 0.35 < bw / W < 0.97 and abs((bw / bh) - (W / H)) < 0.45


def line_mask(u, _):
    m = np.zeros((H, W), np.float32); h = max(2, int(H * 1.02 * u * u * (3 - 2 * u) if False else H * 1.02 * u))
    y0 = max(0, (H - h) // 2); y1 = min(H, (H + h) // 2 + 1); m[y0:y1] = 1.0
    return m


line_mask.check = lambda fill, bw, bh, nb: fill > 0.92 and bw > 0.95 * W and bh < 0.85 * H


def keyhole_mask():
    m = np.zeros((H, W), np.float32); cx, cy = W // 2, int(H * 0.38); r = int(H * 0.2)
    cv2.circle(m, (cx, cy), r, 1.0, -1, cv2.LINE_AA)
    pts = np.array([[cx - int(r * 0.45), cy + int(r * 0.7)], [cx + int(r * 0.45), cy + int(r * 0.7)], [cx + int(r * 0.85), int(H * 0.93)], [cx - int(r * 0.85), int(H * 0.93)]], np.int32)
    cv2.fillPoly(m, [pts], 1.0, cv2.LINE_AA); return m


def g_keyhole(src, t0, rng, out):
    fr = raw(src, t0)[:N]; base = keyhole_mask(); s0 = rng.uniform(1.0, 1.1); res = []
    for i, f in enumerate(fr):
        s = s0 + 0.12 * i / N; M = np.float32([[s, 0, W / 2 * (1 - s)], [0, s, H / 2 * (1 - s)]]); m = cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]; res.append(f * m)
    wr(np.array(res), out)
    def t(f, r):
        lf = luma(mid(f)); nb = lf > 10
        if not (0.12 < nb.mean() < 0.35) or (lf < 6).mean() < 0.65: return False
        yy, xx = np.nonzero(nb); bw, bh = xx.max() - xx.min() + 1, yy.max() - yy.min() + 1; fill = nb.sum() / (bw * bh)
        return bh / bw > 1.15 and fill < 0.8 and abs(xx.mean() - W / 2) < 40
    return {"s0": s0}, t


# ---------------------------------------------------------------- cuts / time
def seg_cuts(times_fn, n_clips):
    def g(src, t0, rng, out):
        cuts = times_fn(rng); srcs = [(src, t0)] + [others(src, rng, 1)[0] if True else None for _ in range(n_clips - 1)]
        fr_list = [raw(s, t, dur=DUR + 0.4)[:N] for s, t in srcs]; seq = []; res = []; k = 0; edges = [0] + [int(c * FPS) for c in cuts] + [N]
        for si in range(len(edges) - 1):
            ci = si % len(fr_list) if n_clips > 1 else 0; seq.append(ci)
            for i in range(edges[si], edges[si + 1]): res.append(fr_list[ci][i])
        wr(np.array(res), out); refs = [src_ref(s, t) for s, t in srcs]
        def t(f, r):
            ok = True; lf = luma(f); d = np.abs(np.diff(lf, axis=0)).mean(axis=(1, 2)); med = np.median(d)
            for si in range(len(edges) - 1):
                a, b = edges[si], edges[si + 1]; ci = seq[si]; rr = luma(refs[ci])
                if b - a >= 4: ok &= np.mean([corr(lf[i], rr[i]) for i in range(a + 1, b - 1, 2)]) > 0.9
            for e in edges[1:-1]: ok &= d[e - 1] > max(10, 3 * med)
            for ci in range(len(refs)):
                for cj in range(ci + 1, len(refs)): ok &= np.abs(luma(refs[ci][edges[1]]) - luma(refs[cj][edges[1]])).mean() > 10
            return bool(ok)
        return {"cuts": cuts}, t
    return g


def hardcut_times(rng): return [rng.uniform(0.9, 2.1)]
def crosscut_times(rng): return [0.75 + rng.uniform(-0.05, 0.05), 1.5 + rng.uniform(-0.05, 0.05), 2.25 + rng.uniform(-0.05, 0.05)]
def fastcut_times(rng):
    n = rng.randint(7, 9); w = DUR / (n + 1); return [w * (k + 1) + rng.uniform(-0.04, 0.04) for k in range(n)]


def g_cutaway(src, t0, rng, out):
    a = rng.uniform(0.8, 1.2); d = rng.uniform(0.7, 1.0); s2, t2 = two(src, rng); A = raw(src, t0)[:N]; B = raw(s2, t2)[:N]; ia, ib = int(a * FPS), int((a + d) * FPS)
    res = [B[i] if ia <= i < ib else A[i] for i in range(N)]; wr(np.array(res), out); r2 = src_ref(s2, t2)
    def t(f, r):
        lf = luma(f); c1 = np.mean([corr(lf[i], luma(r[i])) for i in range(2, ia - 1, 2)]); c2 = np.mean([corr(lf[i], luma(r2[i])) for i in range(ia + 1, ib - 1, 2)]); c3 = np.mean([corr(lf[i], luma(r[i])) for i in range(ib + 2, N - 1, 2)])
        return c1 > 0.9 and c2 > 0.9 and c3 > 0.9 and np.abs(luma(r[ia + 2]) - luma(r2[ia + 2])).mean() > 10
    return {"a": a, "d": d}, t


def g_loop(src, t0, rng, out):
    fr = raw(src, t0, dur=1.7)[:24]; res = np.concatenate([fr, fr]); wr(res, out)
    def t(f, r):
        return np.mean([np.abs(luma(f[i]) - luma(f[i + 24])).mean() for i in range(1, 22, 3)]) < 4 and np.mean([np.abs(luma(r[i]) - luma(r[i + 24])).mean() for i in range(1, 22, 3)]) > 5
    return {}, t


def g_slowmo(src, t0, rng, out):
    k = rng.uniform(0.4, 0.55)
    encode(f"setpts={1 / k:.2f}*PTS,{BASE}", src, t0, out, extra_in_dur=DUR * k + 0.3)
    def t(f, r):
        mf = moving(f); mr = moving(r); dd = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2))
        return mr > 1.4 and 0.25 < mf / mr < 0.7 and (dd < 0.2).mean() < 0.15
    return {"k": k}, t


def slow_frames(src, t0, k, mode):
    fr = raw(src, t0, dur=DUR * k + 0.6)
    out = []
    for i in range(N):
        u = i * k
        j = int(u); a = u - j
        if j + 1 >= len(fr): out.append(fr[-1]); continue
        out.append(fr[j] * (1 - a) + fr[j + 1] * a if mode == "blend" else fr[int(round(u))])
    return np.array(out)


def g_frameblend(src, t0, rng, out):
    k = rng.uniform(0.3, 0.42); fr = slow_frames(src, t0, k, "blend"); wr(fr, out); nn = None
    def t(f, r):
        nn_ = slow_frames(src, t0, k, "nn"); dd = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2))
        return moving(r) > 2.0 and lap(f) < 0.93 * lap(nn_) and (dd < 0.15).mean() < 0.1
    return {"k": k}, t


def g_optflow(src, t0, rng, out):
    k = rng.uniform(0.3, 0.42); ind = DUR * k + 0.4
    vf = f"scale={W}:{H}:flags=fast_bilinear,fps=16,setpts={1 / k:.3f}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{ind:.2f}", "-i", src, "-vf", vf, "-an", "-t", f"{DUR:.2f}"] + ENC + [out]; run(cmd)
    def t(f, r):
        dd = np.abs(np.diff(luma(f), axis=0)).mean(axis=(1, 2)); mf = moving(f); mr = moving(r)
        return mr > 2.0 and 0.2 < mf / mr < 0.65 and (dd < 0.15).mean() < 0.1
    return {"k": k}, t


GEN5 = {
    "blown highlights": g_blown, "crushed blacks": g_crushed, "sensor noise": g_sensornoise, "pixel sorting": g_pixelsort, "sparks": g_sparks, "particle system": g_particles,
    "rolling shutter": g_rolling, "zoom out": g_zoomout, "tilt up": tilt_gen(True), "tilt down": tilt_gen(False), "dolly zoom": g_dolly, "anticipation": g_anticipation,
    "squash and stretch": g_squash, "turbulence": g_turbulence, "silhouette": g_silhouette, "chiaroscuro": g_chiaro, "warm/cool contrast": g_warmcool,
    "type-on": g_typeon, "lower-third animation": g_lowerthird, "title card": g_titlecard, "kinetic typography": g_kinetic, "text masking": g_textmask,
    "draw-on": g_drawon, "path animation": g_pathanim, "safe area": g_safearea, "rule of thirds": g_thirds, "bokeh": g_bokeh, "volumetric light": g_volumetric,
    "time displacement": g_timedisp, "dip to black": xfade_gen("fadeblack", 0.7, 1.1), "push transition": xfade_gen("slideleft", 0.5, 0.9), "spin transition": two_gen(lambda rng: spin_fn),
    "foreground wipe": g_fgwipe, "stinger transition": g_stinger, "star wipe": g_starwipe, "shape reveal": None, "line reveal": None, "keyhole shot": g_keyhole,
    "hard cut": seg_cuts(hardcut_times, 2), "cross-cutting": seg_cuts(crosscut_times, 2), "fast cutting": seg_cuts(fastcut_times, 4), "cutaway": g_cutaway, "loop": g_loop,
    "slow motion": g_slowmo, "frame blending": g_frameblend, "optical-flow interpolation": g_optflow,
}


def _reveal(maskfn):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; d = rng.uniform(0.9, 1.3); t1 = rng.uniform(0.15, 0.4); res = []
        for i, f in enumerate(fr):
            u = sstep(t1, t1 + d, i / FPS); res.append(f * maskfn(u, None)[..., None])
        wr(np.array(res), out)
        def t(f, r):
            i = int((t1 + d * 0.5) * FPS); lf = luma(f[i]); ro = np.nonzero(lf.max(axis=1) > 40)[0]; co = np.nonzero(lf.max(axis=0) > 40)[0]
            if len(ro) < 8 or len(co) < 8: return False
            bh, bw = ro.max() - ro.min() + 1, co.max() - co.min() + 1; out_ = np.ones_like(lf, bool); out_[ro.min():ro.max() + 1, co.min():co.max() + 1] = False
            if not (0.1 < bw * bh / (W * H) < 0.85 and lf[out_].mean() < 6): return False
            return maskfn.check(1.0, bw, bh, None) and corr(luma(f[N - 2]), luma(r[N - 2])) > 0.93 and luma(f[0]).mean() < 25
        return {"d": d}, t
    return g


GEN5["shape reveal"] = _reveal(rect_mask); GEN5["line reveal"] = _reveal(line_mask)


if __name__ == "__main__":
    gen.GEN.update(GEN5)
    if len(sys.argv) < 5: sys.argv += list(GEN5)
    gen.main()
