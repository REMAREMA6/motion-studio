#!/usr/bin/env python3
"""Batch 7 generators (round 6 names). Same contract as gen6.py."""
import sys, os, math, random
import numpy as np, cv2
import gen
from gen import W, H, FPS, DUR, luma, src_ref
from gen2 import corr
from gen4 import others, hsv
from gen5 import raw, wr, sstep, text_size, diffcount, FONT, N
from gen6 import (X, Y, CX, CY, RAD, ANG, PHRASES, comp, tmask, fit, chg, pw, bbox_w, bbox_h, lap_var, _txt)

WORDS_A = ["GAME ON", "NEW SEASON", "BIG NIGHT", "FULL TIME", "THE COMEBACK", "ONE MORE GOAL"]


def _blob(cx, cy, rx, ry, soft=1.2):
    m = (((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 < 1).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), soft)


def _blobpath(rng, i):
    cx = W * (0.5 + 0.12 * math.sin(0.8 * i / FPS + 1.0)); cy = H * (0.5 + 0.05 * math.cos(1.1 * i / FPS)); return cx, cy


# ---------------------------------------------------------------- compositing / keying
def g_greenscreen(src, t0, rng, out):
    fr = raw(src, t0)[:N]; rx = rng.uniform(70, 100); ry = rng.uniform(75, 100); ph = rng.uniform(0, 3); res = []
    for i, f in enumerate(fr):
        cx = W * (0.5 + 0.12 * math.sin(0.8 * i / FPS + ph)); cy = H * 0.52; m = _blob(cx, cy, rx, ry)[..., None]; res.append(f * m + np.array([0, 255, 0], np.float32) * (1 - m))
    wr(np.array(res), out)
    def t(f, r):
        g = (f[20][..., 1] > 200) & (f[20][..., 0] < 60) & (f[20][..., 2] < 60); fr_ = g.mean(); return 0.4 < fr_ < 0.9 and (f[2][..., 1] > 200).mean() > 0.4
    return {"rx": rx}, t


def g_chromakey(src, t0, rng, out):
    fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); rx = rng.uniform(70, 100); ry = rng.uniform(75, 100); ph = rng.uniform(0, 3); res = []
    for i in range(n):
        cx = W * (0.5 + 0.12 * math.sin(0.8 * i / FPS + ph)); m = _blob(cx, H * 0.52, rx, ry)[..., None]; res.append(fa[i] * m + fb[i] * (1 - m))
    wr(np.array(res), out); rb = src_ref(s2, t2)
    def t(f, r):
        i = 20; da = np.abs(f[i] - r[i]).max(axis=2) < 25; db = np.abs(f[i] - rb[i]).max(axis=2) < 25; ok = (da | db).mean(); fa_ = (da & ~db).mean(); fb_ = (db & ~da).mean()
        return ok > 0.85 and 0.07 < fa_ < 0.5 and fb_ > 0.4
    return {"rx": rx}, t


def g_lumakey(src, t0, rng, out):
    fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); res = []
    for i in range(n):
        l = luma(fa[i]); thr = np.percentile(l, 62); m = cv2.GaussianBlur((l > thr).astype(np.float32), (0, 0), 1.0)[..., None]; res.append(fa[i] * (1 - m) + fb[i] * m)
    wr(np.array(res), out); rb = src_ref(s2, t2)
    def t(f, r):
        i = 20; da = np.abs(f[i] - r[i]).max(axis=2) < 25; db = np.abs(f[i] - rb[i]).max(axis=2) < 25; ok = (da | db).mean(); fb_ = (db & ~da).mean(); la = luma(r[i])
        return ok > 0.85 and 0.2 < fb_ < 0.55 and la[db & ~da].mean() > la[da & ~db].mean() + 35
    return {}, t


def g_bgremoval(src, t0, rng, out):
    fr = raw(src, t0)[:N]; rx = rng.uniform(70, 100); ry = rng.uniform(75, 100); ph = rng.uniform(0, 3); sq = 14
    chk = (((X // sq) + (Y // sq)) % 2 == 0); bg = np.where(chk[..., None], np.array([255, 255, 255], np.float32), np.array([204, 204, 204], np.float32)); res = []
    for i, f in enumerate(fr):
        cx = W * (0.5 + 0.12 * math.sin(0.8 * i / FPS + ph)); m = _blob(cx, H * 0.52, rx, ry)[..., None]; res.append(f * m + bg * (1 - m))
    wr(np.array(res), out)
    def t(f, r):
        a = (np.abs(f[20] - 255).max(axis=2) < 4); b = (np.abs(f[20] - 204).max(axis=2) < 4); return a.mean() > 0.2 and b.mean() > 0.2 and (a | b).mean() > 0.55
    return {"rx": rx}, t


def g_alphamatte(src, t0, rng, out):
    fr = raw(src, t0)[:N]; rx = rng.uniform(70, 100); ry = rng.uniform(75, 100); ph = rng.uniform(0, 3); res = []
    for i in range(len(fr)):
        cx = W * (0.5 + 0.12 * math.sin(0.8 * i / FPS + ph)); m = _blob(cx, H * 0.52, rx, ry, 2.0); res.append(np.repeat((m * 255)[..., None], 3, 2))
    wr(np.array(res), out)
    def t(f, r):
        l = luma(f[20]); return (l < 10).mean() > 0.4 and (l > 245).mean() > 0.08 and ((l > 30) & (l < 225)).mean() < 0.12 and np.abs(f[20][..., 0] - f[20][..., 2]).max() < 3
    return {"rx": rx}, t


def g_booleans(src, t0, rng, out):
    fr = raw(src, t0)[:N]; R = rng.uniform(72, 86); res = []; mode = rng.choice(["intersect", "union"])
    for i, f in enumerate(fr):
        tt = i / FPS; d = 20 + 30 * math.sin(0.9 * tt) ** 2; c1 = (CX - d, CY); c2 = (CX + d, CY); m1 = _blob(*c1, R, R, 0.8); m2 = _blob(*c2, R, R, 0.8); inter = m1 * m2; g = f * 0.8
        g = comp(g, (230, 60, 60), m1 * 0.9); g = comp(g, (60, 120, 240), m2 * 0.9 * (1 - 0)); g = comp(g, (250, 210, 40), inter * 0.97); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        i = 20; im = f[i]; cn = lambda col: int((np.abs(im - np.array(col, np.float32)).max(axis=2) < 28).sum()); return cn((230, 60, 60)) > 700 and cn((60, 120, 240)) > 500 and cn((250, 210, 40)) > 400
    return {"R": R}, t


def g_nested(src, t0, rng, out):
    fr = raw(src, t0)[:N]; res = []; k = rng.choice([0.6, 0.7])
    for f in fr:
        can = f.copy(); cur = f
        for lvl in range(3):
            w_, h_ = int(W * k ** (lvl + 1)), int(H * k ** (lvl + 1)); s = cv2.resize(f, (w_, h_), interpolation=cv2.INTER_AREA); x0, y0 = (W - w_) // 2, (H - h_) // 2
            can[y0 - 3: y0 + h_ + 3, x0 - 3: x0 + w_ + 3] = 255; can[y0: y0 + h_, x0: x0 + w_] = s
            # shrink content for the next level inside this one
            f = can[y0: y0 + h_, x0: x0 + w_].copy(); f = cv2.resize(f, (W, H)) if False else f
        res.append(can)
    wr(np.array(res), out)
    def t(f, r):
        i = 20; im = luma(f[i]); w1, h1 = int(W * k), int(H * k); s1 = cv2.resize(luma(r[i]), (w1, h1), interpolation=cv2.INTER_AREA); x0, y0 = (W - w1) // 2, (H - h1) // 2
        top = (h1 - int(h1 * k)) // 2 - 4; return top > 6 and corr(im[y0 + 2: y0 + top, x0: x0 + w1], s1[2: top]) > 0.75 and np.abs(im[:3] - luma(r[i])[:3]).mean() < 8 and (im[y0 - 2, x0: x0 + w1] > 200).mean() > 0.7
    return {"k": k}, t


def g_projmap(src, t0, rng, out):
    fr = raw(src, t0)[:N]; res = []; sh = rng.uniform(0.18, 0.28); sgn = rng.choice([-1, 1])
    src_q = np.float32([[0, 0], [W, 0], [W, H], [0, H]]); dst = np.float32([[W * 0.2, H * (0.12 + sgn * sh * 0.5)], [W * 0.82, H * (0.12 - sgn * sh * 0.5)], [W * 0.82, H * (0.88 - sgn * sh * 0.5)], [W * 0.2, H * (0.88 + sgn * sh * 0.5)]])
    M = cv2.getPerspectiveTransform(src_q, dst); bg = np.zeros((H, W, 3), np.float32) + 18
    for yy in range(0, H, 28): cv2.line(bg, (0, yy), (W, yy), (34, 34, 34), 1)
    for xx in range(0, W, 28): cv2.line(bg, (xx, 0), (xx, H), (34, 34, 34), 1)
    msk = cv2.warpPerspective(np.ones((H, W), np.float32), M, (W, H))[..., None]
    for f in fr: res.append(cv2.warpPerspective(f, M, (W, H)) * msk + bg * (1 - msk))
    wr(np.array(res), out)
    def t(f, r):
        l = luma(f[20]); dark = (l < 40).mean(); vis = (np.abs(f[20] - 18).max(axis=2) > 25).mean(); return dark > 0.18 and 0.35 < vis < 0.8 and (l[:4] < 40).mean() > 0.9 and corr(luma(f[20]), luma(r[20])) < 0.9
    return {"sh": sh}, t


# ---------------------------------------------------------------- shapes
def g_repeater(src, t0, rng, out):
    fr = raw(src, t0)[:N]; sp = rng.choice([48, 64]); shape = rng.choice(["circle", "square"]); col = rng.choice([(255, 255, 255), (250, 210, 40), (80, 220, 255)]); res = []
    for i, f in enumerate(fr):
        u = np.zeros((H, W), np.uint8); tt = i / FPS
        for gy in range(sp // 2, H, sp):
            for gx in range(sp // 2, W, sp):
                s = 0.35 + 0.3 * (0.5 + 0.5 * math.sin(2.2 * tt)); r_ = int(sp * s * 0.5)
                if shape == "circle": cv2.circle(u, (gx, gy), r_, 255, 2, cv2.LINE_AA)
                else: cv2.rectangle(u, (gx - r_, gy - r_), (gx + r_, gy + r_), 255, 2, cv2.LINE_AA)
        res.append(comp(f * 0.85, col, u.astype(np.float32) / 255 * 0.95))
    wr(np.array(res), out)
    def t(f, r):
        d = luma(f[20]) - luma(r[20]) * 0.85; m = (np.abs(d) > 30).astype(np.float32); A = m[: H - sp, : W - sp]; B = m[sp:, sp:]; Cc = m[sp // 2: H - sp + sp // 2, sp // 2: W - sp + sp // 2]
        per = (A * B).sum() / (A.sum() + 1); off = (A * Cc).sum() / (A.sum() + 1); return m.mean() > 0.04 and per > 0.45 and per > off + 0.15
    return {"sp": sp}, t


def g_shapemorph(src, t0, rng, out):
    fr = raw(src, t0)[:N]; R = rng.uniform(55, 75); col = rng.choice([(250, 210, 40), (230, 60, 60), (80, 200, 255)]); res = []
    for i, f in enumerate(fr):
        u = sstep(0.3, 2.2, i / FPS); ang = np.arctan2(Y - CY, X - CX); rr = np.hypot(X - CX, Y - CY)
        sq = R / np.maximum(np.abs(np.cos(ang)), np.abs(np.sin(ang))); lim = (1 - u) * R + u * sq; m = cv2.GaussianBlur((rr < lim).astype(np.float32), (0, 0), 0.8); res.append(comp(f * 0.75, col, m * 0.95))
    wr(np.array(res), out)
    def t(f, r):
        def fillr(i):
            m = (np.abs(f[i] - np.array(col, np.float32)).max(axis=2) < 40); ys, xs = np.nonzero(m)
            if len(xs) < 800: return None
            return m.sum() / ((xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1))
        a, b = fillr(3), fillr(46); return a is not None and b is not None and a < 0.84 and b > 0.92
    return {"R": R}, t


def _cells(kind, rng):
    sz = rng.choice([40, 56]); ids = {}; gy = H // sz + 2; gx = W // sz + 2; cx = np.arange(gx) * sz; cy = np.arange(gy) * sz; return sz
def g_geometric(src, t0, rng, out):
    fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); sz = rng.choice([40, 56]); shp = rng.choice(["diamond", "square"]); res = []
    cxg = (X // sz + 0.5) * sz; cyg = (Y // sz + 0.5) * sz; dist = np.hypot(cxg - CX, cyg - CY) / np.hypot(W / 2, H / 2)
    for i in range(n):
        u = sstep(0.3, 2.4, i / FPS); loc = np.clip((u * 1.5 - dist * 0.5) * 2.0, 0, 1)
        dx = np.abs(X - cxg); dy = np.abs(Y - cyg); half = sz / 2 * 1.45 * loc
        m = ((dx + dy) < half * 1.0 + 0.001) if shp == "diamond" else ((np.maximum(dx, dy)) < sz / 2 * loc * 1.0)
        m = m.astype(np.float32)[..., None]; res.append(fa[i] * (1 - m) + fb[i] * m)
    wr(np.array(res), out); rb = src_ref(s2, t2)
    def t(f, r):
        i = int(1.4 * FPS); da = np.abs(f[i] - r[i]).max(axis=2) < 25; db = np.abs(f[i] - rb[i]).max(axis=2) < 25; ok = (da | db).mean(); fb_ = (db & ~da).mean()
        return ok > 0.85 and 0.2 < fb_ < 0.8 and corr(luma(f[N - 2]), luma(rb[N - 2])) > 0.92 and corr(luma(f[1]), luma(r[1])) > 0.92
    return {"sz": sz}, t


def g_maskreveal(src, t0, rng, out):
    fr = raw(src, t0)[:N]; d = rng.uniform(1.0, 1.4); t1 = rng.uniform(0.2, 0.4); npt = rng.choice([5, 6]); res = []; ang = np.arctan2(Y - CY, X - CX) + math.pi / 2; rr = np.hypot(X - CX, Y - CY)
    star = (0.55 + 0.45 * (0.5 + 0.5 * np.cos(npt * ang)) ** 1.5)
    for i, f in enumerate(fr):
        u = sstep(t1, t1 + d, i / FPS); lim = u * 1.3 * math.hypot(W, H) / 2 * star / 1.0; m = cv2.GaussianBlur((rr < lim).astype(np.float32), (0, 0), 0.8); res.append(f * m[..., None])
    wr(np.array(res), out)
    def t(f, r):
        i = int((t1 + d * 0.45) * FPS); vis = (np.abs(f[i] - r[i]).max(axis=2) < 12) & (luma(r[i]) > 25); blk = (luma(f[i]) < 8) & (luma(r[i]) > 40); tot = vis.sum() + blk.sum()
        if tot < 2000 or not (0.15 < vis.sum() / tot < 0.85): return False
        a = ((ANG + np.pi) / (2 * np.pi) * 24).astype(int) % 24; mx = np.array([RAD[(a == k) & (vis | blk) & vis].max() if ((a == k) & vis).sum() > 5 else 0 for k in range(24)])
        return vis[RAD < 30].mean() > 0.6 and mx.mean() > 30 and mx.std() / mx.mean() > 0.14 and luma(f[0]).mean() < 25 and corr(luma(f[N - 2]), luma(r[N - 2])) > 0.93
    return {"d": d}, t


# ---------------------------------------------------------------- picture treatments
def g_digitalzoom(src, t0, rng, out):
    fr = raw(src, t0)[:N]; z0 = rng.uniform(1.8, 2.2); z1 = z0 + rng.uniform(0.3, 0.7); res = []
    for i, f in enumerate(fr):
        z = z0 + (z1 - z0) * i / N; w_, h_ = int(W / z), int(H / z); x0, y0 = (W - w_) // 2, (H - h_) // 2; res.append(cv2.resize(cv2.resize(f[y0: y0 + h_, x0: x0 + w_], (w_ // 3, h_ // 3), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_NEAREST))
    wr(np.array(res), out)
    def t(f, r):
        i = 20; a = f[i]; same = (np.abs(a[:, 1:] - a[:, :-1]).max(axis=2) < 4).mean(); b = r[i]; same0 = (np.abs(b[:, 1:] - b[:, :-1]).max(axis=2) < 4).mean()
        z = z0 + (z1 - z0) * i / N; w_, h_ = int(W / z), int(H / z); x0, y0 = (W - w_) // 2, (H - h_) // 2; cr = cv2.resize(luma(r[i])[y0: y0 + h_, x0: x0 + w_], (W, H))
        return same > 0.45 and same > same0 + 0.15 and corr(luma(a), cr) > 0.6
    return {"z0": z0}, t


def g_palette(src, t0, rng, out):
    fr = raw(src, t0)[:N]; pals = [[(20, 24, 48), (230, 60, 90), (250, 190, 60), (245, 245, 235)], [(15, 40, 30), (60, 140, 90), (180, 220, 120), (250, 250, 220)], [(30, 20, 60), (90, 70, 200), (60, 200, 220), (255, 240, 250)]]; pal = np.array(rng.choice(pals), np.float32); res = []
    for f in fr:
        d = ((f[:, :, None, :] - pal[None, None]) ** 2).sum(-1); res.append(pal[np.argmin(d, axis=2)])
    wr(np.array(res), out)
    def t(f, r):
        dm = np.min(((f[20][:, :, None, :] - pal[None, None]) ** 2).sum(-1), axis=2) ** 0.5; return (dm < 40).mean() > 0.85 and corr(luma(f[20]), luma(r[20])) > 0.6
    return {}, t


def g_depthmap(src, t0, rng, out):
    fr = raw(src, t0)[:N]; res = []; ramp = (1 - Y / H)
    for f in fr:
        l = cv2.GaussianBlur(luma(f).astype(np.float32), (0, 0), 9) / 255.0; d = np.clip(0.65 * ramp + 0.35 * l, 0, 1); d = (d - d.min()) / (d.max() - d.min() + 1e-6) * 255; res.append(np.repeat(d[..., None], 3, 2))
    wr(np.array(res), out)
    def t(f, r):
        a = f[20]; return np.abs(a[..., 0] - a[..., 2]).max() < 3 and lap_var(a) < 25 and corr(luma(a), (1 - Y / H)) > 0.6 and luma(a).std() > 35
    return {}, t


def g_refraction(src, t0, rng, out):
    fr = raw(src, t0)[:N]; R = rng.uniform(62, 80); ph = rng.uniform(0, 3); res = []
    for i, f in enumerate(fr):
        cx = W * (0.5 + 0.22 * math.sin(0.9 * i / FPS + ph)); cy = H * (0.5 + 0.08 * math.cos(1.3 * i / FPS)); dx = X - cx; dy = Y - cy; r = np.hypot(dx, dy); inside = r < R
        k = -1.0 * (1 - (r / R) ** 2); sc = np.where(inside, 0.55 + 0.45 * (r / R) ** 2, 1.0)
        mx = cx - dx / np.where(inside, 1.0, 1.0) * np.where(inside, -0.8 + 0 * r, -1.0) * 0 + np.where(inside, -dx * sc * -1, dx) * 1.0
        mx = np.where(inside, cx - dx * sc, X); my = np.where(inside, cy - dy * sc, Y)  # inverted, magnified
        g = cv2.remap(f, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        rim = np.exp(-((r - R) ** 2) / (2 * 1.6 ** 2)) * 0.8; hl = np.exp(-((X - (cx - R * 0.4)) ** 2 + (Y - (cy - R * 0.45)) ** 2) / (2 * 6 ** 2)) * 0.8; g = comp(g, (255, 255, 255), np.clip(rim + hl, 0, 1) * inside.astype(np.float32).clip(0.4, 1)); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        i = 20; cx = W * (0.5 + 0.22 * math.sin(0.9 * i / FPS + ph)); cy = H * (0.5 + 0.08 * math.cos(1.3 * i / FPS)); rr = np.hypot(X - cx, Y - cy); d = np.abs(f[i] - r[i]).mean(axis=2)
        return d[rr < R - 6].mean() > 25 and d[rr > R + 8].mean() < 14 and ((np.abs(f[i] - 255).max(axis=2) < 40) & (np.abs(rr - R) < 3)).sum() > 40
    return {"R": R}, t


def g_swirlbokeh(src, t0, rng, out):
    fr = raw(src, t0)[:N]; k = rng.choice([-1, 1]) * rng.uniform(1.0, 1.5); res = []
    rn = RAD / (math.hypot(W, H) / 2); th = k * (rn ** 2); ca, sa = np.cos(th), np.sin(th); mx = (CX + (X - CX) * ca - (Y - CY) * sa).astype(np.float32); my = (CY + (X - CX) * sa + (Y - CY) * ca).astype(np.float32); bm = np.clip((rn - 0.35) / 0.4, 0, 1)[..., None]
    for f in fr:
        g = cv2.remap(f, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); b = cv2.GaussianBlur(g, (0, 0), 7); res.append(g * (1 - bm) + b * bm)
    wr(np.array(res), out)
    def t(f, r):
        i = 20; ce = RAD < 45; ed = RAD > 170; gl = lambda z, m: float(np.abs(cv2.Laplacian(luma(z).astype(np.float32), cv2.CV_32F))[m].mean())
        return gl(f[i], ed) < 0.5 * gl(r[i], ed) and corr(luma(f[i])[ce.nonzero()[0].min():ce.nonzero()[0].max(), :], luma(r[i])[ce.nonzero()[0].min():ce.nonzero()[0].max(), :]) > 0.5
    return {"k": k}, t


# ---------------------------------------------------------------- text
def g_textmorph(src, t0, rng, out):
    fr = raw(src, t0)[:N]; a, b = rng.sample(WORDS_A, 2); y0 = int(rng.uniform(0.45, 0.65) * H); res = []
    ma = tmask(a, ((W - text_size(a, 1.5, 4)[0]) // 2, y0), 1.5, 4); mb = tmask(b, ((W - text_size(b, 1.5, 4)[0]) // 2, y0), 1.5, 4)
    for i, f in enumerate(fr):
        u = sstep(0.8, 2.0, i / FPS); sa = cv2.GaussianBlur(ma, (0, 0), 0.1 + 10 * u) * (1 - u) * (0.9 + 0.1 * (1 - u)); sb = cv2.GaussianBlur(mb, (0, 0), 0.1 + 10 * (1 - u)) * u
        res.append(comp(f * 0.7, (255, 255, 255), np.clip(sa + sb, 0, 1) * sstep(0.05, 0.3, i / FPS)))
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.7; m = lambda i: (np.abs(f[i] - rd[i]).max(axis=2) > 80); m3, m44 = m(4), m(46); iou = (m3 & m44).sum() / (float((m3 | m44).sum()) + 1)
        return m3.sum() > 600 and m44.sum() > 600 and iou < 0.35
    return {"a": a, "b": b}, t


def g_perletter(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["NEVER GIVE UP", "GAME ON", "NEW SEASON", "FULL TIME"]); sc = 1.5; chars = list(txt); adv = [text_size(c, sc, 4)[0] + 4 for c in chars]; tot = sum(adv); y0 = int(H * 0.55); res = []
    for i, f in enumerate(fr):
        g = f * 0.65; x = (W - tot) / 2; lay = np.zeros((H, W), np.float32)
        for k, (c, a_) in enumerate(zip(chars, adv)):
            u = (i / FPS - 0.15 - 0.09 * k) / 0.35; u = min(max(u, 0), 1)
            if c != " " and u > 0: lay = np.maximum(lay, tmask(c, (int(x), int(y0 - 70 * (1 - u) ** 2)), sc, 4) * u)
            x += a_
        res.append(comp(g, (255, 255, 255), lay))
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.65; m = lambda i: (np.abs(f[i] - rd[i]).max(axis=2) > 80); c = [int(m(i).sum()) for i in (5, 10, 46)]; return c[0] < c[1] < c[2] * 0.85 and c[2] > 2500 and bbox_h(m(10)) > bbox_h(m(46)) * 1.25
    return {"txt": txt}, t


def g_trackingout(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["FINAL WHISTLE", "GAME ON", "NEW SEASON", "BIG NIGHT"]); sc = rng.uniform(0.9, 1.1); y0 = int(rng.uniform(0.45, 0.65) * H); chars = list(txt); adv = [text_size(c, sc, 3)[0] for c in chars]; res = []
    for i, f in enumerate(fr):
        u = sstep(0.6, 2.7, i / FPS); gap = 3 + 40 * u; tot = sum(adv) + gap * (len(chars) - 1); x = (W - tot) / 2; lay = np.zeros((H, W), np.float32)
        for c, a_ in zip(chars, adv): lay = np.maximum(lay, tmask(c, (int(x), y0), sc, 3)); x += a_ + gap
        res.append(comp(f, (255, 255, 255), lay * sstep(0.05, 0.3, i / FPS) * (1 - 0.8 * u)))
    wr(np.array(res), out)
    def t(f, r):
        w = lambda i: pw(chg(f, r, i, 55)); a, b, c_ = w(6), w(22), w(40); return a > 0 and diffcount(f, r, 6, 55) > 500 and b > a * 1.15 and c_ > b * 1.1 and c_ > a * 1.4
    return {"txt": txt}, t


def g_endtitle(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["THE END", "FIN", "THANK YOU", "SEE YOU NEXT TIME"]); sc = rng.uniform(1.6, 2.1); tw, th = text_size(txt, sc, 3); m = tmask(txt, ((W - tw) // 2, (H + th) // 2), sc, 3); res = []
    for i, f in enumerate(fr):
        u = sstep(0.2, 1.4, i / FPS); g = f * (1 - 0.85 * u); res.append(comp(g, (255, 255, 255), m * sstep(0.9, 1.7, i / FPS)))
    wr(np.array(res), out)
    def t(f, r):
        i = 44; dk = luma(f[i]).mean() < 0.35 * luma(r[i]).mean() + 4; bright = (luma(f[i]) > 215); ys, xs = np.nonzero(bright & (RAD < 140))
        return dk and len(xs) > 250 and abs(xs.mean() - CX) < 40 and abs(ys.mean() - CY) < 35 and luma(f[1]).mean() > 0.8 * luma(r[1]).mean()
    return {"txt": txt}, t


CH = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&@*+="
def g_decode(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["ACCESS GRANTED", "SYSTEM ONLINE", "GAME ON", "NEW SEASON"]); sc = 1.1; chars = list(txt); adv = [text_size("W", sc, 2)[0] + 3 for _ in chars]; tot = sum(adv); y0 = int(H * 0.52); res = []; rr = np.random.default_rng(rng.randrange(1 << 30))
    for i, f in enumerate(fr):
        x = (W - tot) / 2; lay = np.zeros((H, W), np.float32); tt = i / FPS
        for k, c in enumerate(chars):
            done = tt > 0.4 + 0.12 * k; ch = c if done or c == " " else CH[int(rr.integers(0, len(CH)))]
            if tt > 0.2 and ch != " ": lay = np.maximum(lay, tmask(ch, (int(x), y0), sc, 2))
            x += adv[k]
        res.append(comp(f * 0.6, (90, 255, 130), lay))
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.6; m = lambda i: (np.abs(f[i] - rd[i]).max(axis=2) > 60); iou = lambda a, b: (a & b).sum() / float((a | b).sum() + 1); return m(8).sum() > 300 and iou(m(8), m(9)) < 0.6 and iou(m(46), m(47)) > 0.97 and m(46).sum() > 700
    return {"txt": txt}, t


def g_glitchtext(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(PHRASES); sc, tw, th = fit(txt, rng, 0.55, 0.75, 3); x0 = (W - tw) // 2; y0 = int(rng.uniform(0.4, 0.65) * H); m0 = tmask(txt, (x0, y0), sc, 4); res = []
    for i, f in enumerate(fr):
        rr = np.random.default_rng(i // 2 + 11); g = f.copy(); d = int(rr.integers(3, 8)); mr = np.roll(m0, -d, 1); mc = np.roll(m0, d, 1); mm = m0.copy()
        for _ in range(int(rr.integers(2, 5))):
            ys = int(rr.integers(max(0, y0 - th), y0 + 8)); hh = int(rr.integers(3, 9)); sh = int(rr.integers(-20, 21)); mr[ys: ys + hh] = np.roll(mr[ys: ys + hh], sh, 1); mc[ys: ys + hh] = np.roll(mc[ys: ys + hh], sh, 1); mm[ys: ys + hh] = np.roll(mm[ys: ys + hh], sh, 1)
        g = comp(g, (255, 0, 40), mr * 0.9); g = comp(g, (0, 230, 255), mc * 0.9); g = comp(g, (255, 255, 255), mm * 0.85); res.append(g * (1) if i > 5 else f)
    wr(np.array(res), out)
    def t(f, r):
        i = 24; m = chg(f, r, i, 60); d = f[i] - r[i]; red = ((d[..., 0] > 80) & (d[..., 2] < 40)).sum(); cy = ((d[..., 2] > 80) & (d[..., 0] < 40)).sum()
        iou = lambda a, b: (a & b).sum() / float((a | b).sum() + 1); return m.sum() > 700 and red > 100 and cy > 100 and iou(chg(f, r, 24, 60), chg(f, r, 28, 60)) < 0.8
    return {"txt": txt}, t


def g_handfont(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["Game on", "New season", "Big night", "Never give up", "Final whistle"]); sc = 1.9; tw, th = text_size_font(txt, sc, 2); x0 = (W - tw) // 2; y0 = int(rng.uniform(0.45, 0.65) * H); res = []
    u = np.zeros((H, W), np.uint8); cv2.putText(u, txt, (x0, y0), cv2.FONT_HERSHEY_SCRIPT_COMPLEX, sc, 255, 2, cv2.LINE_AA); m0 = u.astype(np.float32) / 255
    for i, f in enumerate(fr):
        dx, dy = (1 if (i // 6) % 2 else 0), (1 if (i // 9) % 2 else 0); res.append(comp(f, (250, 250, 240), np.roll(np.roll(m0, dx, 1), dy, 0) * sstep(0.1, 0.4, i / FPS)))
    wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 30, 70); ys, xs = np.nonzero(m)
        if len(xs) < 300: return False
        bb = (xs.max() - xs.min() + 1) * (ys.max() - ys.min() + 1); return diffcount(f, r, 2, 70) < 80 and m.sum() / bb < 0.45 and (xs.max() - xs.min()) > 140
    return {"txt": txt}, t
def text_size_font(txt, sc, th): (w_, h_), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SCRIPT_COMPLEX, sc, th); return w_, h_


def g_textdisp(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(PHRASES); sc, tw, th = fit(txt, rng, 0.55, 0.75, 4); x0 = (W - tw) // 2; y0 = int(rng.uniform(0.45, 0.65) * H); m0 = tmask(txt, (x0, y0), sc, 4); amp = rng.uniform(7, 11); res = []
    for i, f in enumerate(fr):
        mx = (X + amp * np.sin((Y - y0) / 7.0 + 3.0 * i / FPS * 2)).astype(np.float32); my = Y.astype(np.float32); m = cv2.remap(m0, mx, my, cv2.INTER_LINEAR); res.append(comp(f, (255, 255, 255), m * sstep(0.05, 0.3, i / FPS)))
    wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 30, 80); cs = []
        for y in range(int(y0 - th), int(y0 + 4)):
            if 0 <= y < H and m[y].sum() > 6: cs.append(np.nonzero(m[y])[0].mean())
        iou = lambda a, b: (a & b).sum() / float((a | b).sum() + 1)
        return diffcount(f, r, 2, 80) < 80 and len(cs) > 12 and np.std(cs) > 2.5 and iou(chg(f, r, 30, 80), chg(f, r, 34, 80)) < 0.85
    return {"txt": txt}, t


def g_randrot(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["GAME ON", "NEW SEASON", "BIG NIGHT", "FULL TIME"]); chars = [c for c in txt]; sc = 1.7; adv = [text_size(c, sc, 4)[0] + 8 for c in chars]; tot = sum(adv); x = (W - tot) / 2; y0 = H * 0.55; lay = np.zeros((H, W), np.float32); lo = np.zeros((H, W), np.float32)
    for c, a_ in zip(chars, adv):
        if c != " ":
            patch = np.zeros((90, 90), np.uint8); cv2.putText(patch, c, (45 - text_size(c, sc, 4)[0] // 2, 62), FONT, sc, 255, 4, cv2.LINE_AA); M = cv2.getRotationMatrix2D((45, 45), rng.uniform(-38, 38), 1.0); M[0, 2] += x + a_ / 2 - 45; M[1, 2] += y0 + rng.uniform(-14, 10) - 62 + 17
            p = cv2.warpAffine(patch.astype(np.float32) / 255, M, (W, H)); lay = np.maximum(lay, p)
        x += a_
    lo = cv2.dilate(lay, np.ones((5, 5), np.uint8)); res = [comp(comp(f, (10, 10, 10), lo * 0.8 * sstep(0.1, 0.4, i / FPS)), (255, 255, 255), lay * sstep(0.1, 0.4, i / FPS)) for i, f in enumerate(fr)]; wr(np.array(res), out)
    def t(f, r):
        m = (np.abs(f[30] - r[30]).max(axis=2) > 90); bh = bbox_h(m); return diffcount(f, r, 2, 70) < 80 and m.sum() > 900 and bh > text_size("A", sc, 4)[1] * 1.28
    return {"txt": txt}, t


def g_subtitle(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["I told you we would win this.", "Wait for it, here it comes.", "Nobody saw that coming.", "One more time, from the top."]); sc = 0.62; tw, _ = text_size(txt, sc, 1); res = []
    for i, f in enumerate(fr):
        u = np.zeros((H, W), np.uint8); cv2.putText(u, txt, ((W - tw) // 2, H - 24), FONT, sc, 255, 1, cv2.LINE_AA); o = np.zeros((H, W), np.uint8); cv2.putText(o, txt, ((W - tw) // 2, H - 24), FONT, sc, 255, 4, cv2.LINE_AA)
        a = 1.0 if i > 3 else 0.0; g = comp(f, (0, 0, 0), o.astype(np.float32) / 255 * a); res.append(comp(g, (255, 255, 255), u.astype(np.float32) / 255 * a))
    wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 30, 50); bot = m[H - 50:].sum(); return diffcount(f, r, 1, 50) < 60 and bot > 250 and m[: H - 54].sum() < 40 and (luma(f[30])[H - 50:] < luma(r[30])[H - 50:] - 8).mean() < 0.22 and (luma(f[30])[H - 50:] > 225).sum() > 100
    return {"txt": txt}, t


def g_lyrics(src, t0, rng, out):
    fr = raw(src, t0)[:N]; L = rng.choice([["WE ARE THE CHAMPIONS", "AND WE KEEP ON FIGHTING", "TILL THE VERY END"], ["HOLD YOUR HEAD UP HIGH", "NEVER LET IT GO", "WE WILL RISE AGAIN"]]); sc = 0.8; res = []
    for i, f in enumerate(fr):
        g = f.copy(); y1 = H - 96; g[y1: H - 12] = g[y1: H - 12] * 0.45; k = 0 if i / FPS < 1.5 else 1; u = np.zeros((H, W), np.uint8); v = np.zeros((H, W), np.uint8)
        for j, ln in enumerate([L[k], L[k + 1]]):
            tw, _ = text_size(ln, sc, 2); tgt = u if j == 0 else v; cv2.putText(tgt, ln, ((W - tw) // 2, H - 56 + j * 34), FONT, sc, 255, 2, cv2.LINE_AA)
        g = comp(g, (255, 255, 255), u.astype(np.float32) / 255); g = comp(g, (255, 255, 255), v.astype(np.float32) / 255 * 0.42); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        b = luma(f[30])[H - 96: H - 12]; hi = (b > 225).sum(); mid = ((b > 90) & (b < 170)).sum(); m = chg(f, r, 30, 25)
        a = luma(f[8])[H - 96: H - 12]; c_ = luma(f[40])[H - 96: H - 12]
        return hi > 120 and mid > 150 and m[: H - 100].sum() < 100 and not np.allclose(a, c_, atol=30)
    return {"L": L}, t


GEN7 = {
    "green screen": g_greenscreen, "chroma key": g_chromakey, "luma key": g_lumakey, "background removal": g_bgremoval, "alpha matte": g_alphamatte, "booleans": g_booleans,
    "nested composition": g_nested, "projection mapping": g_projmap, "shape repeater": g_repeater, "shape morph": g_shapemorph, "geometric transitions": g_geometric, "mask reveal": g_maskreveal,
    "digital zoom": g_digitalzoom, "palette": g_palette, "depth map": g_depthmap, "refractions": g_refraction, "swirl bokeh": g_swirlbokeh,
    "text morph": g_textmorph, "per-letter animation": g_perletter, "tracking-out": g_trackingout, "end title": g_endtitle, "decode effect": g_decode, "glitch text": g_glitchtext,
    "hand-drawn font": g_handfont, "text displacement": g_textdisp, "random rotation": g_randrot, "subtitle": g_subtitle, "lyric captions": g_lyrics,
}

if __name__ == "__main__":
    gen.GEN.update(GEN7)
    if len(sys.argv) < 5: sys.argv += list(GEN7)
    gen.main()
