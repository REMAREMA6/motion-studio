#!/usr/bin/env python3
"""Batch 6 generators (round 5 names). Same contract as gen5.py: g(src, t0, rng, out) -> (params, test).
usage: gen6.py SRC_DIR OUT_DIR N_PER_NAME [name ...]"""
import sys, os, math
import numpy as np, cv2
import gen, gen2, gen3, gen4, gen5
from gen import W, H, FPS, DUR, luma, src_ref
from gen2 import corr
from gen4 import others, hsv
from gen5 import raw, wr, sstep, put, text_size, diffcount, FONT, N

PHRASES = ["FINAL WHISTLE", "GAME ON", "NEW SEASON", "BIG NIGHT", "NEVER GIVE UP", "RISE UP", "THE COMEBACK", "FULL TIME", "LIVE TONIGHT", "ONE MORE GOAL"]
YEL = (250, 215, 30)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
CX, CY = W / 2.0, H / 2.0
RAD = np.sqrt((X - CX) ** 2 + (Y - CY) ** 2)
ANG = np.arctan2(Y - CY, X - CX)


def lap_var(a): return float(cv2.Laplacian(luma(a).astype(np.float32), cv2.CV_32F).var())
def mad(f, r, i): return float(np.abs(f[i] - r[i]).mean())
def chg(f, r, i, th=70): return (np.abs(f[i] - r[i]).max(axis=2) > th)
def comp(f, col, m):  # alpha-composite colour onto frame by mask 0..1
    m = m[..., None]; return f * (1 - m) + np.array(col, np.float32) * m
def tmask(txt, org, sc, th):  # float mask of text
    u = np.zeros((H, W), np.uint8); cv2.putText(u, txt, org, FONT, sc, 255, th, cv2.LINE_AA); return u.astype(np.float32) / 255
def fit(txt, rng, lo=0.55, hi=0.8, th=3):
    sc = 1.0
    for _ in range(12):
        w = text_size(txt, sc, th)[0]; sc *= (rng.uniform(lo, hi) * W) / max(w, 1)
        break
    tw, thh = text_size(txt, sc, th); return sc, tw, thh
def pw(m):
    c = np.nonzero(m.any(axis=0))[0]
    if len(c) < 10: return 0
    cs = m.sum(axis=0).cumsum(); tot = cs[-1]; return int(np.searchsorted(cs, tot * 0.98) - np.searchsorted(cs, tot * 0.02))
def bbox_w(m):
    c = np.nonzero(m.any(axis=0))[0]; return 0 if len(c) < 3 else int(c.max() - c.min())
def bbox_h(m):
    c = np.nonzero(m.any(axis=1))[0]; return 0 if len(c) < 3 else int(c.max() - c.min())


# =============================================================== optics
def _remap_gen(k_sign):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; k = k_sign * rng.uniform(0.35, 0.55); nx = (X - CX) / (W / 2); ny = (Y - CY) / (H / 2); r2 = nx * nx + ny * ny
        s = 1 + k * r2; mx = (nx * s) * (W / 2) + CX; my = (ny * s) * (H / 2) + CY
        res = [cv2.remap(f, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for f in fr]
        wr(np.array(res), out)
        def t(f, r):
            inner = (RAD < 55); outer = (RAD > 150)
            di = np.abs(f[20] - r[20]).mean(axis=2)[inner].mean(); do = np.abs(f[20] - r[20]).mean(axis=2)[outer].mean()
            return do > 14 and do > di * 2.2 and corr(luma(f[20])[inner.nonzero()[0].min():inner.nonzero()[0].max(), :], luma(r[20])[inner.nonzero()[0].min():inner.nonzero()[0].max(), :]) > 0.5
        return {"k": k}, t
    return g


def g_defocus(src, t0, rng, out):
    fr = raw(src, t0)[:N]; s = rng.uniform(4.5, 7.0)
    wr(np.array([cv2.GaussianBlur(f, (0, 0), s) for f in fr]), out)
    def t(f, r): return lap_var(f[20]) < 0.22 * lap_var(r[20]) and corr(luma(f[20]), luma(r[20])) > 0.8
    return {"s": s}, t


def g_radialblur(src, t0, rng, out):
    fr = raw(src, t0)[:N]; amt = rng.uniform(0.07, 0.11); res = []
    cx, cy = CX + rng.uniform(-30, 30), CY + rng.uniform(-20, 20)
    for f in fr:
        acc = np.zeros_like(f)
        for j in range(10):
            sc = 1 + amt * j / 9; M = np.array([[sc, 0, cx - sc * cx], [0, sc, cy - sc * cy]], np.float32)
            acc += cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        res.append(acc / 10)
    wr(np.array(res), out)
    def t(f, r):
        ce = (np.hypot(X - cx, Y - cy) < 45); ed = (RAD > 160)
        a = luma(f[20]); b = luma(r[20]); gx = lambda z, m: float(np.abs(cv2.Laplacian(z.astype(np.float32), cv2.CV_32F))[m].mean())
        return gx(a, ed) < 0.45 * gx(b, ed) and gx(a, ce) > 0.55 * gx(b, ce)
    return {"amt": amt}, t


def g_motionblur(src, t0, rng, out):
    fr = raw(src, t0)[:N]; L = rng.randint(21, 31); horiz = rng.random() < 0.6
    ker = np.zeros((L, L), np.float32)
    if horiz: ker[L // 2, :] = 1
    else: ker[:, L // 2] = 1
    ker /= ker.sum(); wr(np.array([cv2.filter2D(f, -1, ker) for f in fr]), out)
    def t(f, r):
        a, b = luma(f[20]), luma(r[20]); dx = lambda z: np.abs(np.diff(z, axis=1)).mean(); dy = lambda z: np.abs(np.diff(z, axis=0)).mean()
        rx, ry = dx(a) / (dx(b) + 1e-6), dy(a) / (dy(b) + 1e-6)
        return (rx < 0.5 and rx / ry < 0.55) if horiz else (ry < 0.5 and ry / rx < 0.55)
    return {"L": L, "horiz": horiz}, t


def g_lensstreak(src, t0, rng, out):
    fr = raw(src, t0)[:N]; y0 = rng.uniform(0.3, 0.7) * H; col = np.array(rng.choice([(80, 150, 255), (255, 120, 60), (120, 255, 220)]), np.float32); res = []
    prof = np.exp(-((Y - y0) ** 2) / (2 * 2.5 ** 2)) * (0.35 + 0.65 * np.exp(-((X - W / 2) ** 2) / (2 * (W * 0.45) ** 2)))
    for i, f in enumerate(fr):
        e = sstep(0.1, 0.6, i / FPS) * (1 - sstep(2.4, 2.9, i / FPS)); hl = np.clip(luma(f) - 190, 0, 65) / 65.0
        hs = cv2.GaussianBlur(hl, (0, 0), 1) ; hs = cv2.blur(hs, (91, 1)) * 3
        add = (prof + np.clip(hs, 0, 1) * 0.6) * e; res.append(255 - (255 - f) * (1 - add[..., None] * col / 255.0))
    wr(np.array(res), out)
    def t(f, r):
        d = np.clip(luma(f[24]) - luma(r[24]), 0, None); rows = d.mean(axis=1); pk = rows.max(); med = np.median(rows)
        return pk > 14 and pk > 5 * (med + 0.5) and d.mean(axis=0).std() < d.mean(axis=0).mean() * 1.2
    return {"y0": y0}, t


# =============================================================== light effects
def g_flash(src, t0, rng, out):
    fr = raw(src, t0)[:N]; tc = rng.uniform(0.9, 1.9); res = []
    for i, f in enumerate(fr):
        u = i / FPS - tc; a = 0.0
        if -0.05 <= u < 0: a = 0.6
        elif 0 <= u < 0.06: a = 1.0
        elif 0.06 <= u < 0.35: a = 1 - sstep(0.06, 0.35, u)
        res.append(f * (1 - a) + 255 * a)
    wr(np.array(res), out)
    def t(f, r):
        l = np.array([luma(x).mean() for x in f]); lr = np.array([luma(x).mean() for x in r]); pk = int(np.argmax(l))
        return l[pk] > 235 and 4 < pk < N - 8 and abs(l[pk - 5] - lr[pk - 5]) < 8 and l[min(N - 1, pk + 9)] < lr[min(N - 1, pk + 9)] + 20 and (l > 200).sum() <= 5
    return {"tc": tc}, t


def g_sunburst(src, t0, rng, out):
    fr = raw(src, t0)[:N]; nr = rng.choice([12, 16, 20]); col = np.array(rng.choice([(255, 235, 170), (255, 255, 255), (255, 200, 120)]), np.float32); sp = rng.uniform(0.3, 0.6); res = []
    for i, f in enumerate(fr):
        m = (0.5 + 0.5 * np.sign(np.sin(nr * (ANG + sp * i / FPS)))) * 0.4 * (0.55 + 0.45 * np.clip(RAD / 160, 0, 1)); res.append(comp(f, col, m))
    wr(np.array(res), out)
    def t(f, r):
        d = (luma(f[20]) - luma(r[20])); bins = np.digitize(ANG, np.linspace(-np.pi, np.pi, 73)); prof = np.array([d[bins == b].mean() for b in range(1, 73)])
        return d.mean() > 5 and prof.std() > 6
    return {"nr": nr}, t


def _star(img, x, y, s, a, col=(255, 255, 255)):
    x0, y0 = int(max(0, x - s * 3)), int(max(0, y - s * 3)); x1, y1 = int(min(W, x + s * 3 + 1)), int(min(H, y + s * 3 + 1))
    if x1 <= x0 or y1 <= y0: return
    xx = X[y0:y1, x0:x1] - x; yy = Y[y0:y1, x0:x1] - y
    m = np.exp(-(xx ** 2 + yy ** 2) / (2 * (s * 0.25) ** 2)) + 0.8 * (np.exp(-np.abs(xx) / (s * 0.9)) * np.exp(-yy ** 2 / 1.5)) + 0.8 * (np.exp(-np.abs(yy) / (s * 0.9)) * np.exp(-xx ** 2 / 1.5))
    m = np.clip(m * a, 0, 1)[..., None]; img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + np.array(col, np.float32) * m


def g_sparkle(src, t0, rng, out):
    fr = raw(src, t0)[:N]; k = rng.randint(7, 11); pts = [(rng.uniform(20, W - 20), rng.uniform(20, H - 20), rng.uniform(9, 17), rng.uniform(0, 2.4), rng.uniform(0.5, 0.9)) for _ in range(k)]; res = []
    for i, f in enumerate(fr):
        g = f.copy(); tt = i / FPS
        for (x, y, s, ph, du) in pts:
            u = (tt - ph) / du
            if 0 <= u <= 1: _star(g, x, y, s * math.sin(math.pi * u), 1.0)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        cnt = []
        for i in (10, 18, 26, 34, 42):
            n, _, st, _ = cv2.connectedComponentsWithStats(chg(f, r, i, 90).astype(np.uint8)); a = st[1:, 4]; cnt.append(int(((a > 8) & (a < 700)).sum()))
        return max(cnt) >= 3 and np.mean(cnt) >= 1.8
    return {"k": k}, t


def g_glint(src, t0, rng, out):
    fr = raw(src, t0)[:N]; x = rng.uniform(0.25, 0.75) * W; y = rng.uniform(0.25, 0.7) * H; tc = rng.uniform(0.8, 1.6); res = []
    for i, f in enumerate(fr):
        g = f.copy(); u = (i / FPS - tc) / 0.7
        if 0 <= u <= 1: _star(g, x, y, 38 * math.sin(math.pi * u), 1.0)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        pk = int((tc + 0.35) * FPS); n, _, st, _ = cv2.connectedComponentsWithStats(chg(f, r, pk, 80).astype(np.uint8)); a = sorted(st[1:, 4])[::-1]
        far = chg(f, r, 3, 80).sum() + chg(f, r, N - 3, 80).sum()
        return len(a) >= 1 and a[0] > 150 and (len(a) < 2 or a[1] < a[0] * 0.3) and far < 40
    return {"tc": tc}, t


def g_filmburn(src, t0, rng, out):
    fr = raw(src, t0)[:N]; cx = rng.choice([0.0, W * 1.0]) + rng.uniform(-30, 30); cy = rng.uniform(0, H); tc = rng.uniform(1.0, 1.7); res = []
    nz = cv2.GaussianBlur(np.random.default_rng(rng.randrange(1 << 30)).random((H, W)).astype(np.float32), (0, 0), 14); nz = (nz - nz.min()) / (nz.max() - nz.min() + 1e-6)
    for i, f in enumerate(fr):
        e = math.exp(-((i / FPS - tc) ** 2) / (2 * 0.45 ** 2)); d = np.hypot(X - cx, Y - cy) / 260
        m = np.clip((1.15 - d + 0.5 * (nz - 0.5)) * 1.6, 0, 1) * e
        burn = np.stack([255 * np.ones_like(m), 120 + 110 * (1 - m) * 0 + 60 * (1 - m), 20 + 40 * (1 - m)], -1)
        res.append(255 - (255 - f) * (1 - (m[..., None] * burn / 255.0) * 0.95))
    wr(np.array(res), out)
    def t(f, r):
        i = int(tc * FPS); d = f[i] - r[i]
        return (d[..., 0] > 20).mean() > 0.2 and d[..., 0].mean() > d[..., 2].mean() + 25 and diffcount(f, r, 1, 40) < 2500 and np.abs(f[N - 2] - r[N - 2]).mean() < np.abs(d).mean() * 0.6
    return {"tc": tc}, t


def g_strobing(src, t0, rng, out):
    fr = raw(src, t0)[:N]; per = rng.choice([2, 2, 4]); res = []
    for i, f in enumerate(fr):
        on = (i // (per // 2)) % 2 == 0 if per > 2 else i % 2 == 0
        res.append(f * 0.25 + 255 * 0.75 if (i // (per // 2) % 2 == 0) else f * 0.55)
    wr(np.array(res), out)
    def t(f, r):
        l = np.array([luma(x).mean() for x in f]); d = np.diff(l[8:N - 8]); z = np.diff(np.sign(d))
        return np.abs(d).mean() > 20 and (np.abs(z) > 0).mean() > 0.4 and l.max() > 190
    return {"per": per}, t


# =============================================================== motion graphics
def g_speedlines(src, t0, rng, out):
    fr = raw(src, t0)[:N]; res = []; col = rng.choice([(255, 255, 255), (20, 20, 20)]); nl = rng.randint(55, 85)
    for i, f in enumerate(fr):
        r2 = np.random.default_rng(i // 2 + rng.randrange(1)); u = np.zeros((H, W), np.uint8)
        for _ in range(nl):
            a = r2.uniform(0, 2 * np.pi); r0 = r2.uniform(95, 170); r1 = r0 + r2.uniform(60, 150); wd = r2.uniform(0.5, 2.0)
            p0 = (int(CX + r0 * math.cos(a) * 1.5), int(CY + r0 * math.sin(a))); p1 = (int(CX + r1 * math.cos(a) * 1.5), int(CY + r1 * math.sin(a)))
            cv2.line(u, p0, p1, 255, max(1, int(wd)), cv2.LINE_AA)
        res.append(comp(f, col, u.astype(np.float32) / 255 * 0.95))
    wr(np.array(res), out)
    def t(f, r):
        c1 = chg(f, r, 20, 60); inner = c1[RAD < 70].mean(); outer = c1[RAD > 130].mean()
        return outer > 0.015 and inner < 0.01 and (chg(f, r, 20, 60) != chg(f, r, 24, 60)).mean() > 0.01
    return {"nl": nl}, t


def g_confetti(src, t0, rng, out):
    fr = raw(src, t0)[:N]; n = 130; r2 = np.random.default_rng(rng.randrange(1 << 30))
    x0 = r2.uniform(0, W, n); y0 = r2.uniform(-H, 0, n); vy = r2.uniform(90, 190, n); vx = r2.uniform(-30, 30, n); sz = r2.uniform(3, 7, n); ph = r2.uniform(0, 6.28, n)
    cols = np.array([(255, 60, 60), (60, 200, 90), (60, 120, 255), (255, 210, 40), (230, 70, 230), (40, 220, 230)], np.float32)[r2.integers(0, 6, n)]; res = []
    for i, f in enumerate(fr):
        g = f.copy(); tt = i / FPS + 0.7
        for j in range(n):
            x = x0[j] + vx[j] * tt + 12 * math.sin(3 * tt + ph[j]); y = y0[j] + vy[j] * tt
            if -8 < x < W + 8 and -8 < y < H + 8:
                w_ = max(1.0, sz[j] * abs(math.cos(5 * tt + ph[j])))
                cv2.rectangle(g, (int(x - w_), int(y - sz[j] / 2)), (int(x + w_), int(y + sz[j] / 2)), tuple(float(c) for c in cols[j]), -1)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        ok = 0
        for i in (12, 24, 36):
            m = chg(f, r, i, 90); h = hsv(f[i])[..., 0][m]; hist = np.histogram(h, bins=6, range=(0, 180))[0]; ok += int(m.sum() > 400 and (hist > 15).sum() >= 4)
        return ok >= 2
    return {"n": n}, t


def g_ripple(src, t0, rng, out):
    fr = raw(src, t0)[:N]; lam = rng.uniform(26, 38); A = rng.uniform(4.5, 7.0); sp = rng.uniform(70, 110); res = []
    for i, f in enumerate(fr):
        tt = i / FPS; ph = 2 * math.pi * (RAD - sp * tt) / lam; amp = A * np.exp(-RAD / 260.0) * sstep(0.0, 0.3, tt) * (1 - sstep(2.5, 2.95, tt))
        dsp = amp * np.sin(ph); nx = (X - CX) / (RAD + 1e-3); ny = (Y - CY) / (RAD + 1e-3)
        res.append(cv2.remap(f, (X + nx * dsp).astype(np.float32), (Y + ny * dsp).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    wr(np.array(res), out)
    def t(f, r):
        d = np.abs(f[24] - r[24]).mean(axis=2); bins = np.minimum((RAD / 16).astype(int), 12); prof = np.array([d[bins == b].mean() for b in range(12)])
        pk = ((prof[1:-1] > prof[:-2] * 1.15) & (prof[1:-1] > prof[2:] * 1.15)).sum()
        return d.mean() > 4.5 and pk >= 2 and corr(luma(f[24]), luma(r[24])) > 0.6
    return {"lam": lam}, t


def g_shockwave(src, t0, rng, out):
    fr = raw(src, t0)[:N]; cx = CX + rng.uniform(-60, 60); cy = CY + rng.uniform(-30, 30); tc = rng.uniform(0.2, 0.7); sp = rng.uniform(190, 260); res = []
    R = np.hypot(X - cx, Y - cy)
    for i, f in enumerate(fr):
        u = i / FPS - tc
        if u < 0: res.append(f); continue
        r0 = sp * u; wd = 26 + 10 * u; prof = np.exp(-((R - r0) ** 2) / (2 * wd ** 2)) * np.exp(-1.4 * u) ; dsp = -14 * prof * np.sign(R - r0)
        nx = (X - cx) / (R + 1e-3); ny = (Y - cy) / (R + 1e-3)
        g = cv2.remap(f, (X + nx * dsp).astype(np.float32), (Y + ny * dsp).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        rim = np.exp(-((R - r0) ** 2) / (2 * 3.0 ** 2)) * np.exp(-1.4 * u) * 0.55; res.append(comp(g, (255, 255, 255), rim))
    wr(np.array(res), out)
    def t(f, r):
        i = int((tc + 0.3) * FPS); r0 = sp * 0.3; d = np.abs(f[i] - r[i]).mean(axis=2); band = (np.abs(R - r0) < 14); inner = (R < r0 - 70); outer = (R > r0 + 70)
        return diffcount(f, r, 2, 40) < 100 and d[band].mean() > 9 and d[band].mean() > 2.5 * (d[inner].mean() if inner.sum() > 200 else 3) + 1 and d[band].mean() > 2 * d[outer].mean() if outer.sum() > 200 else False
    return {"tc": tc}, t


def g_duplicate(src, t0, rng, out):
    fr = raw(src, t0)[:N]; k = rng.choice([2, 3]); res = []
    for f in fr:
        s = cv2.resize(f, (W // k, H // k), interpolation=cv2.INTER_AREA); can = np.zeros_like(f)
        for a in range(k):
            for b in range(k): can[a * (H // k):(a + 1) * (H // k), b * (W // k):(b + 1) * (W // k)] = s[:H // k, :W // k]
        res.append(can)
    wr(np.array(res), out)
    def t(f, r):
        h, w = H // k, W // k; a = luma(f[20])[:h, :w]; b = luma(f[20])[h:2 * h, w:2 * w]; c = luma(r[20]); rs = cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA)
        return corr(a, b) > 0.97 and corr(a, rs) > 0.9
    return {"k": k}, t


# =============================================================== reveals
def _rv(name, maskfn, check):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; d = rng.uniform(0.9, 1.3); t1 = rng.uniform(0.15, 0.4); P = maskfn.params(rng) if hasattr(maskfn, "params") else {}; res = []
        for i, f in enumerate(fr):
            u = sstep(t1, t1 + d, i / FPS); res.append(f * maskfn(u, P)[..., None])
        wr(np.array(res), out)
        def t(f, r):
            i = int((t1 + d * 0.5) * FPS); vis = (np.abs(f[i] - r[i]).max(axis=2) < 12) & (luma(r[i]) > 25) ; blk = (luma(f[i]) < 8) & (luma(r[i]) > 40); tot = vis.sum() + blk.sum()
            if tot < 2000: return False
            fr_ = vis.sum() / tot
            return 0.2 < fr_ < 0.8 and check(vis, blk) and luma(f[0]).mean() < 25 and corr(luma(f[N - 2]), luma(r[N - 2])) > 0.93
        return {"d": d}, t
    return g


def m_curtain(u, P):
    m = np.zeros((H, W), np.float32); hw = int(W / 2 * u); m[:, W // 2 - hw: W // 2 + hw] = 1; return cv2.GaussianBlur(m, (0, 0), 0.8)
def c_curtain(vis, blk): return vis[:, 8:W - 8].mean(axis=0).std() > 0.3 and abs(vis.mean(axis=1) - vis.mean()).max() < 0.28 and vis[:, W // 2].mean() > 0.6
def m_iris(u, P):
    m = (RAD < (u * 1.06 * math.hypot(W, H) / 2)).astype(np.float32); return cv2.GaussianBlur(m, (0, 0), 0.8)
def c_iris(vis, blk): return vis[RAD < 40].mean() > 0.6 and blk[(RAD > 175)].sum() > 200 and blk[(RAD < 60)].mean() < 0.2
def m_shutter(u, P):
    n = P["n"]; m = np.zeros((H, W), np.float32); h = H / n
    for k in range(n): y0 = int(k * h); m[y0: y0 + int(h * u), :] = 1
    return m
m_shutter.params = lambda rng: {"n": rng.choice([6, 8, 10])}
def c_shutter(vis, blk): r = (vis.sum(axis=1) + 1) / (vis.sum(axis=1) + blk.sum(axis=1) + 1); s = (r > 0.5).astype(int); return np.abs(np.diff(s)).sum() >= 8
def m_split(u, P):
    m = np.zeros((H, W), np.float32); hw = int(W * u); m[: H // 2, :hw] = 1; m[H // 2:, W - hw:] = 1; return m
def c_split(vis, blk):
    top = vis[: H // 2].sum() / (vis[: H // 2].sum() + blk[: H // 2].sum() + 1); bot = vis[H // 2:].sum() / (vis[H // 2:].sum() + blk[H // 2:].sum() + 1)
    lt = vis[: H // 2, : W // 4].mean(); rb = vis[H // 2:, 3 * W // 4:].mean(); return 0.25 < top < 0.8 and 0.25 < bot < 0.8 and lt > 0.5 and rb > 0.5 and vis[: H // 2, 3 * W // 4:].mean() < 0.3


# =============================================================== blends
def _blend(kind):
    def g(src, t0, rng, out):
        fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); fa, fb = fa[:n], fb[:n]; a = fa / 255.0; b = fb / 255.0
        if kind == "screen": o = 1 - (1 - a) * (1 - b)
        elif kind == "multiply": o = a * b
        elif kind == "add": o = np.clip(a + b, 0, 1)
        elif kind == "soft": o = np.where(b <= 0.5, a - (1 - 2 * b) * a * (1 - a), a + (2 * b - 1) * (np.sqrt(a) - a))
        else: o = 0.5 * a + 0.5 * b
        wr(np.clip(o, 0, 1) * 255, out); rb = src_ref(s2, t2)
        def t(f, r):
            i = 20; la, lb, lo = luma(r[i]), luma(rb[i]), luma(f[i]); ca, cb = corr(lo, la), corr(lo, luma(rb[i]))
            if kind == "screen": return lo.mean() > max(la.mean(), lb.mean()) + 8 and ca > 0.35 and cb > 0.35 and (luma(f[i]) >= 250).mean() < 0.35
            if kind == "multiply": return lo.mean() < min(la.mean(), lb.mean()) - 8 and ca > 0.35 and cb > 0.35 and lo.mean() > 12
            if kind == "add": return lo.mean() > max(la.mean(), lb.mean()) + 20 and (lo >= 250).mean() > 0.04 and ca > 0.3 and cb > 0.3
            if kind == "soft": return ca > 0.9 and cb > 0.3 and np.abs(lo - la).mean() > 7 and abs(lo.mean() - la.mean()) < 25
            return abs(lo.mean() - (la.mean() + lb.mean()) / 2) < 8 and ca > 0.5 and cb > 0.5 and np.abs(lo - la).mean() > 12
        return {"kind": kind}, t
    return g


# =============================================================== text
def _txt(draw, test, th=3, lo=0.55, hi=0.8, ypos=(0.35, 0.7), phrases=PHRASES):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; txt = rng.choice(phrases); sc, tw, thh = fit(txt, rng, lo, hi, th); x0 = (W - tw) // 2; y0 = int(rng.uniform(*ypos) * H)
        col = rng.choice([(255, 255, 255), (255, 240, 120), (150, 230, 255)]); ctx = {"txt": txt, "sc": sc, "tw": tw, "th": thh, "x0": x0, "y0": y0, "col": col, "rng": rng, "thk": th}
        res = [draw(f.copy(), i, ctx) for i, f in enumerate(fr)]; wr(np.array(res), out)
        return {"txt": txt}, (lambda f, r: test(f, r, ctx))
    return g


def d_outline(g, i, c):
    m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], 6); inner = cv2.erode(m, np.ones((5, 5), np.uint8)); ring = np.clip(m - inner, 0, 1)
    a = sstep(0.15, 0.5, i / FPS); return comp(g, c["col"], ring * a)
def t_outline(f, r, c): return diffcount(f, r, 3, 70) < 80 and all(diffcount(f, r, i, 70) > 700 for i in (24, 40)) and diffcount(f, r, 40, 70) < 0.55 * (c["tw"] * c["th"] * 1.2)


def d_shadow(g, i, c):
    m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1); sh = cv2.GaussianBlur(np.roll(np.roll(m, 7, 0), 7, 1), (0, 0), 3.5); a = sstep(0.15, 0.5, i / FPS)
    g = comp(g, (0, 0, 0), np.clip(sh * 1.0, 0, 1) * a); return comp(g, c["col"], m * a)
def t_shadow(f, r, c):
    d = (luma(f[36]) - luma(r[36])); return diffcount(f, r, 3, 70) < 80 and (d > 100).sum() > 500 and (d < -25).sum() > 400


def d_glow(g, i, c):
    m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"]); gl = cv2.GaussianBlur(m, (0, 0), 9); a = sstep(0.15, 0.5, i / FPS); gc = c["rng"].choice([(0, 190, 255)]) if False else (0, 190, 255)
    g = g + np.array(gc, np.float32) * np.clip(gl * 2.2, 0, 1)[..., None] * a * 0.8; return comp(np.clip(g, 0, 255), (255, 255, 255), m * a)
def t_glow(f, r, c):
    d = np.abs(f[36] - r[36]).max(axis=2); return diffcount(f, r, 3, 60) < 80 and (d > 120).sum() > 500 and ((d > 25) & (d < 120)).sum() > 0.6 * (d > 120).sum() and (d > 120).sum() > 300


def d_neon(g, i, c):
    m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], 2); tube = cv2.dilate(m, np.ones((3, 3), np.uint8)); core = m; gl = cv2.GaussianBlur(tube, (0, 0), 7); a = sstep(0.1, 0.45, i / FPS) * (0.92 + 0.08 * math.sin(i * 1.7))
    col = np.array(c["col2"] if "col2" in c else (255, 40, 200), np.float32); g = g * (1 - 0.35 * a) + col * np.clip(gl * 2.0, 0, 1)[..., None] * a * 0.9
    g = comp(np.clip(g, 0, 255), tuple(col), np.clip(tube, 0, 1) * a); return comp(g, (255, 255, 255), core * a * 0.9)
def t_neon(f, r, c):
    h = hsv(f[36]); m = chg(f, r, 36, 80); sat = (h[..., 1][m] > 110).mean() if m.sum() > 100 else 0
    return diffcount(f, r, 2, 70) < 80 and m.sum() > 350 and sat > 0.25 and np.abs(f[36] - r[36]).max(axis=2).__gt__(25).sum() > 3 * m.sum() and (luma(f[36]) < luma(r[36]) - 12).mean() > 0.2


def d_extrude(g, i, c):
    a = sstep(0.1, 0.5, i / FPS); dep = 9; base = c["col"]; dark = tuple(int(v * 0.35) for v in base)
    for k in range(dep, 0, -1):
        m = tmask(c["txt"], (c["x0"] + k, c["y0"] + k), c["sc"], c["thk"]); g = comp(g, tuple(int(dark[j] + (base[j] * 0.45 - dark[j]) * (1 - k / dep)) for j in range(3)), m * a)
    return comp(g, base, tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"]) * a)
def t_extrude(f, r, c): return diffcount(f, r, 2, 70) < 80 and diffcount(f, r, 36, 70) > 900 and (luma(f[36]) < 40).sum() > (luma(r[36]) < 40).sum() + 90


def d_jitter(g, i, c):
    rr = np.random.default_rng(i * 7 + 3); dx, dy = int(rr.integers(-5, 6)), int(rr.integers(-4, 5)); a = sstep(0.1, 0.4, i / FPS)
    return comp(g, c["col"], tmask(c["txt"], (c["x0"] + dx, c["y0"] + dy), c["sc"], c["thk"] + 1) * a)
def t_jitter(f, r, c):
    cs = []
    for i in range(14, 44, 2):
        m = chg(f, r, i, 80);
        if m.sum() < 250: return False
        ys, xs = np.nonzero(m); cs.append((xs.mean(), ys.mean()))
    cs = np.array(cs); return cs[:, 0].std() > 0.8 and 0.8 < np.abs(np.diff(cs[:, 0])).mean() < 8


def d_rotated(g, i, c):
    m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1); ang = c["ang"]; M = cv2.getRotationMatrix2D((CX, c["y0"] - c["th"] / 2), ang, 1.0)
    return comp(g, c["col"], cv2.warpAffine(m, M, (W, H)) * sstep(0.1, 0.4, i / FPS))
def g_rotated(src, t0, rng, out):
    ang = rng.choice([-1, 1]) * rng.uniform(10, 20)
    def d(g, i, c): c["ang"] = ang; return d_rotated(g, i, c)
    def t(f, r, c):
        m = chg(f, r, 36, 80); ys, xs = np.nonzero(m)
        if len(xs) < 300: return False
        cov = np.cov(np.vstack([xs, ys])); w, v = np.linalg.eigh(cov); a = math.degrees(math.atan2(v[1, 1], v[0, 1])); a = (a + 90) % 180 - 90
        return diffcount(f, r, 2, 70) < 80 and abs(abs(a) - abs(ang)) < 6 and abs(a) > 7
    return _txt(d, t)(src, t0, rng, out)


def d_highlight(g, i, c):
    u = sstep(0.2, 1.3, i / FPS); pad = 8; x1 = c["x0"] - pad; x2 = c["x0"] + c["tw"] + pad; y1 = c["y0"] - c["th"] - pad; y2 = c["y0"] + pad
    hm = np.zeros((H, W), np.float32); hm[y1:y2, x1: int(x1 + (x2 - x1) * u)] = 1; hm = cv2.GaussianBlur(hm, (0, 0), 0.8)
    g = comp(g, (255, 235, 40), hm * 0.9); return comp(g, (15, 15, 15), tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1) * sstep(0.1, 0.3, i / FPS))
def t_highlight(f, r, c):
    def y(i): h = hsv(f[i]); return int(((np.abs(f[i] - r[i]).max(axis=2) > 60) & (h[..., 0] > 20) & (h[..., 0] < 35) & (h[..., 1] > 150)).sum())
    return y(3) < 200 and y(10) > 500 and y(40) > y(10) * 1.5


def d_underline(g, i, c):
    u = sstep(0.3, 1.2, i / FPS); y = c["y0"] + 10; m = np.zeros((H, W), np.float32); m[y: y + 4, c["x0"]: int(c["x0"] + c["tw"] * u)] = 1
    return comp(comp(g, c["col"], tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1)), (255, 70, 70), m)
def t_underline(f, r, c):
    def run(i): m = chg(f, r, i, 90); rows = m.sum(axis=1); return int(rows[c["y0"] + 8: c["y0"] + 16].max())
    return run(10) < c["tw"] * 0.6 and run(12) > c["tw"] * 0.1 and run(44) > c["tw"] * 0.85 and run(44) > run(12) * 1.4


def d_strike(g, i, c):
    u = sstep(0.6, 1.4, i / FPS); y = int(c["y0"] - c["th"] * 0.4); m = np.zeros((H, W), np.float32); m[y: y + 4, c["x0"] - 6: int(c["x0"] - 6 + (c["tw"] + 12) * u)] = 1
    return comp(comp(g, (240, 240, 240), tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1)), (255, 40, 40), m)
def t_strike(f, r, c):
    def red(i): d = f[i]; return int(((np.abs(f[i] - r[i]).max(axis=2) > 80) & (d[..., 0] > 200) & (d[..., 1] < 90)).sum())
    return red(8) < 40 and red(18) > 40 and red(44) > c["tw"] * 2.5 and red(44) > red(18) * 1.25


def g_ticker(src, t0, rng, out):
    fr = raw(src, t0)[:N]; msg = "   BREAKING   FINAL WHISTLE   LIVE   GAME ON   NEW SEASON   "; msg = msg * 3; v = rng.uniform(3.5, 6.0); bh = 30; sc = 0.6; res = []
    for i, f in enumerate(fr):
        g = f.copy(); g[H - bh:] = g[H - bh:] * 0.15 + np.array((190, 20, 30), np.float32) * 0.85
        u = np.zeros((bh, W), np.uint8); cv2.putText(u, msg, (int(20 - v * i), 21), FONT, sc, 255, 2, cv2.LINE_AA); g[H - bh:] = comp(g[H - bh:], (255, 255, 255), u.astype(np.float32) / 255); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        a = luma(f[12])[H - 24:H - 6]; b = luma(f[30])[H - 24:H - 6]; sh = int(round(v * 18)); c0 = corr(a[:, 60:W - 120], b[:, 60:W - 120]); c1 = corr(a[:, 60 + sh:W - 120 + sh][:, :W - 180], b[:, 60:W - 120][:, :W - 180]) if sh < 118 else 0
        return (f[12][H - 15:, :, 0] - r[12][H - 15:, :, 0]).mean() > 60 and c1 > 0.55 and c1 > c0 + 0.15 and diffcount(f, r, 12, 60) > 4000 and chg(f, r, 12, 60)[: H - bh - 4].sum() < 50
    return {"v": v}, t


def g_credits(src, t0, rng, out):
    fr = raw(src, t0)[:N]; lines = ["DIRECTED BY", "ALEX MORGAN", "", "PRODUCED BY", "SAM RIVERA", "", "EDITED BY", "JORDAN LEE", "", "MUSIC BY", "MAYA OKOYE", "", "THANK YOU"]; v = rng.uniform(2.4, 3.6); res = []
    for i, f in enumerate(fr):
        g = f * 0.38; u = np.zeros((H, W), np.uint8)
        for k, ln in enumerate(lines):
            if ln:
                y = int(H + 10 + k * 26 - v * i * 1.0); tw = text_size(ln, 0.6, 1)[0]
                if -20 < y < H + 20: cv2.putText(u, ln, ((W - tw) // 2, y), FONT, 0.6, 255, 1, cv2.LINE_AA)
        res.append(comp(g, (255, 255, 255), u.astype(np.float32) / 255))
    wr(np.array(res), out)
    def t(f, r):
        dk = luma(f[6]).mean() < 0.6 * luma(r[6]).mean(); a = luma(f[16]); b = luma(f[24]); sh = int(round(v * 8)); w_ = a[:, W // 2 - 80: W // 2 + 80]
        c1 = corr(w_[sh: H - 2], b[:, W // 2 - 80: W // 2 + 80][: H - sh - 2]) if sh < 60 else 0; c0 = corr(w_, b[:, W // 2 - 80: W // 2 + 80])
        return dk and (luma(f[16]) > 200).sum() > 120 and c1 > 0.5 and c1 > c0 + 0.1
    return {"v": v}, t


def d_flicker(g, i, c):
    if "pat" not in c: rr = np.random.default_rng(c["rng"].randrange(1 << 30)); c["pat"] = (rr.random(N) < 0.55)
    on = c["pat"][i] if i > 6 else False
    return comp(g, c["col"], tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1)) if on else g
def t_flicker(f, r, c):
    on = np.array([diffcount(f, r, i, 70) > 600 for i in range(N)]); tr = np.abs(np.diff(on.astype(int))).sum(); return on.sum() >= 12 and (~on[8:]).sum() >= 8 and tr >= 6


def d_caption(g, i, c):
    y1 = H - 52; a = sstep(0.1, 0.3, i / FPS); g = g.copy(); g[y1: H - 14] = g[y1: H - 14] * (1 - 0.65 * a)
    tw, _ = text_size(c["txt"], 0.7, 2); u = np.zeros((H, W), np.uint8); cv2.putText(u, c["txt"].title(), ((W - tw) // 2, H - 26), FONT, 0.7, 255, 2, cv2.LINE_AA); return comp(g, (255, 255, 255), u.astype(np.float32) / 255 * a)
def t_caption(f, r, c):
    m = chg(f, r, 30, 40); return diffcount(f, r, 2, 40) < 100 and (luma(f[30])[H - 52: H - 14] < luma(r[30])[H - 52: H - 14] - 8).mean() > 0.45 and m[: H - 56].sum() < 60 and m[H - 52: H - 14].sum() > 1200 and (luma(f[30])[H - 52:H - 14] > 215).sum() > 120


def g_stacked(src, t0, rng, out):
    fr = raw(src, t0)[:N]; words = rng.choice([["GAME", "DAY", "LIVE"], ["BIG", "NIGHT", "OUT"], ["NEVER", "GIVE", "UP"]]); cols = [(255, 255, 255), (250, 210, 40), (255, 70, 70)]; res = []; x0 = int(rng.uniform(0.08, 0.2) * W)
    for i, f in enumerate(fr):
        g = f * 0.45
        for k, wd in enumerate(words):
            a = sstep(0.25 + 0.4 * k, 0.55 + 0.4 * k, i / FPS)
            if a > 0.01: sc = 1.9 if k == 1 else 1.5; g = comp(g, cols[k], tmask(wd, (x0 + int((1 - a) * -60), 80 + k * 62), sc, 5) * a)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.45; c = [(np.abs(f[i] - rd[i]).max(axis=2) > 90) for i in (3, 12, 20, 46)]; band = lambda m, k: int(m[40 + k * 62: 40 + (k + 1) * 62].sum())
        return c[0].sum() < 600 and band(c[3], 0) > 1200 and band(c[3], 1) > 1200 and band(c[3], 2) > 1000 and c[1].sum() > c[0].sum() + 800 and c[2].sum() > c[1].sum() * 1.1 and c[3].sum() > c[2].sum() * 0.95 and band(c[0], 2) < 100
    return {"w": words}, t


def g_textpath(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["ROAD TO THE FINAL", "NEVER STOP MOVING", "UNDER THE LIGHTS"]); amp = rng.uniform(32, 48); sc = 1.0; chars = list(txt); res = []
    adv = [text_size(ch, sc, 3)[0] + 5 for ch in chars]; tot = sum(adv); x = (W - tot) / 2; xs = []; acc = x
    for a_ in adv: xs.append(acc + a_ / 2); acc += a_
    sg = rng.choice([-1, 1]); layer = np.zeros((H, W), np.float32)
    for ch, cx_ in zip(chars, xs):
        u = (cx_ - W / 2) / (tot / 2); cy_ = H * 0.55 - sg * amp * (1 - u * u) * 0.9 + sg * amp * 0.1; sl = sg * 2 * amp * u / (tot / 2) * 0.9; ang = math.degrees(math.atan(sl))
        patch = np.zeros((64, 64), np.uint8); cv2.putText(patch, ch, (32 - text_size(ch, sc, 3)[0] // 2, 42), FONT, sc, 255, 3, cv2.LINE_AA)
        M = cv2.getRotationMatrix2D((32, 32), ang, 1.0); M[0, 2] += cx_ - 32; M[1, 2] += cy_ - 32; layer = np.maximum(layer, cv2.warpAffine(patch.astype(np.float32) / 255, M, (W, H)))
    for i, f in enumerate(fr): res.append(comp(f, (255, 255, 255), layer * sstep(0.1, 0.5, i / FPS)))
    wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 36, 80); ys, xs_ = np.nonzero(m)
        if len(xs_) < 400: return False
        # curved: the vertical position of changed pixels varies with x by a lot
        cols = [ys[(xs_ > a) & (xs_ < a + 20)].mean() for a in range(int(xs_.min()), int(xs_.max()) - 20, 20) if ((xs_ > a) & (xs_ < a + 20)).sum() > 15]
        return diffcount(f, r, 2, 70) < 80 and len(cols) >= 8 and (max(cols) - min(cols)) > 22 and (cols[len(cols) // 2] - 0.5 * (cols[0] + cols[-1])) * sg < -14
    return {"txt": txt}, t


def g_ransom(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["GAME ON", "NEW SEASON", "BIG NIGHT", "FULL TIME"]); chars = list(txt.replace(" ", "")); n = len(chars); cw = min(54, int(W * 0.8 / n)); pal = [(255, 255, 255), (250, 210, 40), (230, 60, 60), (60, 140, 240), (80, 200, 110), (30, 30, 30)]; layer = np.zeros((H, W, 4), np.float32)
    x = (W - cw * n) // 2
    for k, ch in enumerate(chars):
        bg = pal[rng.randrange(6)]; fg = (20, 20, 20) if sum(bg) > 400 else (255, 255, 255); sz = rng.uniform(0.9, 1.3); patch = np.zeros((cw + 10, cw + 10, 3), np.uint8); patch[:] = bg
        cv2.putText(patch, ch, (6, int((cw + 10) * 0.72)), FONT, sz * cw / 40, fg, 3, cv2.LINE_AA); patch = patch.astype(np.float32); ang = rng.uniform(-14, 14); cx_ = x + k * cw + cw / 2; cy_ = H * 0.5 + rng.uniform(-14, 14)
        M = cv2.getRotationMatrix2D(((cw + 10) / 2, (cw + 10) / 2), ang, 1.0); M[0, 2] += cx_ - (cw + 10) / 2; M[1, 2] += cy_ - (cw + 10) / 2
        wp = cv2.warpAffine(patch, M, (W, H)); wm = cv2.warpAffine(np.ones((cw + 10, cw + 10), np.float32), M, (W, H)); layer[..., :3] = layer[..., :3] * (1 - wm[..., None]) + wp * wm[..., None]; layer[..., 3] = np.maximum(layer[..., 3], wm)
    res = [f * (1 - layer[..., 3:4] * sstep(0.1, 0.5, i / FPS)) + layer[..., :3] * layer[..., 3:4] * sstep(0.1, 0.5, i / FPS) for i, f in enumerate(fr)]; wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 36, 40); h = hsv(f[36])[..., 0][m]; s = hsv(f[36])[..., 1][m]; cols = len({(int(a) // 25) for a, b in zip(h, s) if b > 90}) if m.sum() > 100 else 0
        return diffcount(f, r, 2, 60) < 80 and m.sum() > 2500 and cols >= 3
    return {"txt": txt}, t


def d_textbox(g, i, c):
    u = sstep(0.15, 0.45, i / FPS); pad = 14; x1, y1, x2, y2 = c["x0"] - pad, c["y0"] - c["th"] - pad, c["x0"] + c["tw"] + pad, c["y0"] + pad; m = np.zeros((H, W), np.float32); cv2.rectangle(m, (x1, y1), (x2, y2), 1.0, -1)
    bc = c["bc"]; g = comp(g, bc, m * u * 0.95); bd = np.zeros((H, W), np.float32); cv2.rectangle(bd, (x1, y1), (x2, y2), 1.0, 2); g = comp(g, (255, 255, 255), bd * u)
    return comp(g, (255, 255, 255) if sum(bc) < 450 else (20, 20, 20), tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"]) * u)
def g_textbox(src, t0, rng, out):
    bc = rng.choice([(200, 30, 40), (20, 90, 200), (20, 20, 20), (240, 170, 20)])
    def d(g, i, c): c["bc"] = bc; return d_textbox(g, i, c)
    def t(f, r, c):
        m = chg(f, r, 36, 50); ys, xs = np.nonzero(m)
        if len(xs) < 800: return False
        bw, bh = xs.max() - xs.min() + 1, ys.max() - ys.min() + 1; return diffcount(f, r, 2, 50) < 80 and m.sum() / (bw * bh) > 0.72 and 1.6 < bw / bh < 9
    return _txt(d, t, th=2, lo=0.35, hi=0.55, ypos=(0.3, 0.7))(src, t0, rng, out)


def g_karaoke(src, t0, rng, out):
    fr = raw(src, t0)[:N]; words = rng.choice([["NEVER", "GIVE", "UP", "NOW"], ["ONE", "MORE", "GOAL", "TONIGHT"], ["RISE", "UP", "AND", "SHINE"]]); sc = 0.8; ws = [text_size(w_, sc, 2)[0] for w_ in words]; sp = 14; tot = sum(ws) + sp * (len(words) - 1); x = (W - tot) // 2; xs = []; acc = x
    for w_ in ws: xs.append(acc); acc += w_ + sp
    res = []
    for i, f in enumerate(fr):
        g = f.copy(); y1 = H - 56; g[y1: H - 14] = g[y1: H - 14] * 0.4; tt = i / FPS; k = int(max(-1, (tt - 0.3) // 0.6)); u = np.zeros((H, W), np.uint8); h = np.zeros((H, W), np.uint8)
        for j, wd in enumerate(words):
            tgt = h if j <= k else u; cv2.putText(tgt, wd, (xs[j], H - 28), FONT, sc, 255, 2, cv2.LINE_AA)
        g = comp(g, (255, 255, 255), u.astype(np.float32) / 255); g = comp(g, (255, 215, 20), h.astype(np.float32) / 255); res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        def yel(i): hh = hsv(f[i]); m = (hh[..., 0] > 18) & (hh[..., 0] < 35) & (hh[..., 1] > 150) & (luma(f[i]) > 120); return int(m[H - 56:].sum())
        return yel(2) < 30 and yel(14) > 100 and yel(44) > yel(14) * 2 and (luma(f[44])[H - 56:] > 215).sum() > 40 and chg(f, r, 30, 50)[: H - 60].sum() < 80
    return {"w": words}, t


def g_tracking(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["FINAL WHISTLE", "GAME ON", "NEW SEASON", "BIG NIGHT"]); sc = rng.uniform(0.9, 1.1); y0 = int(rng.uniform(0.45, 0.65) * H); chars = list(txt); adv = [text_size(ch, sc, 3)[0] for ch in chars]; res = []
    for i, f in enumerate(fr):
        u = sstep(0.1, 2.2, i / FPS); gap = 55 * (1 - u) + 3; tot = sum(adv) + gap * (len(chars) - 1); x = (W - tot) / 2; lay = np.zeros((H, W), np.float32)
        for ch, a_ in zip(chars, adv): lay = np.maximum(lay, tmask(ch, (int(x), y0), sc, 3)); x += a_ + gap
        res.append(comp(f, (255, 255, 255), lay * min(1, u * 10)))
    wr(np.array(res), out)
    def t(f, r):
        w = lambda i: pw(chg(f, r, i, 60)); a, b, c_ = w(5), w(20), w(46)
        return a > 0 and diffcount(f, r, 46, 60) > 500 and a > c_ * 1.3 and b > c_ * 1.03 and a >= b * 0.97
    return {"txt": txt}, t


def g_wordpop(src, t0, rng, out):
    fr = raw(src, t0)[:N]; words = rng.choice([["NEVER", "GIVE", "UP"], ["BIG", "NIGHT", "TONIGHT"], ["ONE", "MORE", "GOAL"]]); sc = 1.15; ws = [text_size(w_, sc, 4)[0] for w_ in words]; sp = 22; tot = sum(ws) + sp * 2; x = (W - tot) // 2; xs = []; acc = x
    for w_ in ws: xs.append(acc); acc += w_ + sp
    res = []
    for i, f in enumerate(fr):
        g = f * 0.6; tt = i / FPS
        for j, wd in enumerate(words):
            u = (tt - 0.3 - 0.55 * j) / 0.4
            if u >= 0:
                s = 1 + 0.35 * math.sin(min(u, 1) * math.pi) * (1 - min(u, 1)) * 2 if u < 1 else 1.0; s = max(0.05, min(u * 2.5, 1.0) * (1.15 if 0.3 < u < 0.8 else 1.0)) if u < 1 else 1.0
                m = np.zeros((H, W), np.float32); patch = np.zeros((90, ws[j] + 20), np.uint8); cv2.putText(patch, wd, (10, 62), FONT, sc, 255, 4, cv2.LINE_AA)
                M = np.array([[s, 0, xs[j] - 10 + (ws[j] + 20) * (1 - s) / 2], [0, s, 110 + 45 * (1 - s) - 62 + 0]], np.float32); m = cv2.warpAffine(patch.astype(np.float32) / 255, M, (W, H)); g = comp(g, (255, 255, 255), m)
        res.append(g)
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.6; c = [int((np.abs(f[i] - rd[i]).max(axis=2) > 90).sum()) for i in (6, 12, 22, 46)]; return c[0] < 500 and c[1] > 700 and c[2] > c[1] * 1.3 and c[3] > c[2] * 1.2 and c[3] > 3500
    return {"w": words}, t


def g_elastic(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["GOAL", "FINAL", "RISE", "WINNER"]); sc = 2.4; th = 5; tw, thh = text_size(txt, sc, th); res = []; patch = np.zeros((thh + 40, tw + 40), np.uint8); cv2.putText(patch, txt, (20, thh + 10), FONT, sc, 255, th, cv2.LINE_AA)
    for i, f in enumerate(fr):
        tt = i / FPS - 0.2; s = 0.0 if tt < 0 else 1 - math.exp(-6.5 * tt) * math.cos(15 * tt); s = max(s, 0.02)
        M = np.array([[s, 0, W / 2 - (tw + 40) / 2 * s], [0, s, H / 2 - (thh + 40) / 2 * s]], np.float32); m = cv2.warpAffine(patch.astype(np.float32) / 255, M, (W, H)); res.append(comp(f * 0.7, (255, 255, 255), m))
    wr(np.array(res), out)
    def t(f, r):
        rd = r * 0.7; w = np.array([pw(np.abs(f[i] - rd[i]).max(axis=2) > 70) for i in range(N)]); fin = np.median(w[-8:])
        if fin < 80: return False
        pk = w[4:20].max(); dip = w[int(0.2 * FPS) + 5: int(0.2 * FPS) + 16].min(); return pk > fin * 1.12 and dip < fin * 0.97 and abs(w[-1] - fin) < fin * 0.04
    return {"txt": txt}, t


def d_fadein(g, i, c): return comp(g, c["col"], tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1) * sstep(0.2, 1.4, i / FPS))
def t_fadein(f, r, c):
    def s(i): d = np.abs(f[i] - r[i]).max(axis=2); return float(d.max()), int((d > 30).sum())
    a, b, c_ = s(5), s(16), s(40); return a[1] < 60 and 60 < b[0] < 200 and c_[0] > 200 and c_[1] > 500 and b[0] < c_[0] - 30


def d_wipein(g, i, c):
    u = sstep(0.2, 2.2, i / FPS); m = tmask(c["txt"], (c["x0"], c["y0"]), c["sc"], c["thk"] + 1); cut = c["x0"] - 4 + int((c["tw"] + 8) * u); m = m.copy(); m[:, cut:] = 0; return comp(g, c["col"], m)
def t_wipein(f, r, c):
    w = lambda i: bbox_w(chg(f, r, i, 90)); a, b, c_ = w(8), w(22), w(44); return c_ > c["tw"] * 0.85 and a < b < c_ and a < c_ * 0.55 and b > a * 1.4 and np.abs(f[44] - r[44]).max() > 200


GEN6 = {
    "barrel distortion": _remap_gen(+1), "pincushion distortion": _remap_gen(-1), "defocus": g_defocus, "radial blur": g_radialblur, "motion blur": g_motionblur, "lens streak": g_lensstreak,
    "flash": g_flash, "sunburst": g_sunburst, "sparkle": g_sparkle, "glint": g_glint, "film burn overlay": g_filmburn, "strobing": g_strobing,
    "speed lines": g_speedlines, "confetti": g_confetti, "ripple": g_ripple, "shockwave": g_shockwave, "duplicate layers": g_duplicate,
    "curtain reveal": _rv("curtain", m_curtain, c_curtain), "iris reveal": _rv("iris", m_iris, c_iris), "shutter reveal": _rv("shutter", m_shutter, c_shutter), "split reveal": _rv("split", m_split, c_split),
    "multiple exposure": _blend("mix"), "screen blend": _blend("screen"), "multiply blend": _blend("multiply"), "add blend": _blend("add"), "soft light blend": _blend("soft"),
    "outline text": _txt(d_outline, t_outline, th=3), "drop shadow": _txt(d_shadow, t_shadow), "outer glow": _txt(d_glow, t_glow), "neon text": _txt(d_neon, t_neon, th=2),
    "extruded text": _txt(d_extrude, t_extrude, th=4), "jitter text": _txt(d_jitter, t_jitter), "rotated text": g_rotated, "text highlight": _txt(d_highlight, t_highlight, th=2, lo=0.5, hi=0.7),
    "underline draw": _txt(d_underline, t_underline), "strike-through animation": _txt(d_strike, t_strike), "ticker": g_ticker, "credits roll": g_credits,
    "flicker text": _txt(d_flicker, t_flicker), "caption": _txt(d_caption, t_caption), "stacked type": g_stacked, "text on path": g_textpath, "ransom-note typography": g_ransom,
    "text box": g_textbox, "karaoke captions": g_karaoke, "tracking-in": g_tracking, "word pop": g_wordpop, "elastic animation": g_elastic, "fade-in text": _txt(d_fadein, t_fadein),
    "wipe-in": _txt(d_wipein, t_wipein),
}

if __name__ == "__main__":
    gen.GEN.update(GEN6)
    if len(sys.argv) < 5: sys.argv += list(GEN6)
    gen.main()
