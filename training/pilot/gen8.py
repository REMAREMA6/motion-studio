#!/usr/bin/env python3
"""Batch 8 generators (round 7 names). Same contract as gen7.py."""
import sys, os, math, random
import numpy as np, cv2
import gen
from gen import W, H, FPS, DUR, luma, src_ref
from gen2 import corr
from gen4 import others
from gen5 import raw, wr, sstep, text_size, diffcount, FONT, N
from gen6 import (X, Y, CX, CY, RAD, ANG, PHRASES, comp, tmask, fit, chg, pw, bbox_w, bbox_h)

COLS = [(255, 40, 200), (40, 255, 220), (255, 230, 0), (60, 120, 255), (255, 80, 40)]
T0, T1 = 5, 43  # motion window in frames


def _bezier(p1x, p1y, p2x, p2y):
    ts = np.linspace(0, 1, 400); bx = 3 * (1 - ts) ** 2 * ts * p1x + 3 * (1 - ts) * ts ** 2 * p2x + ts ** 3; by = 3 * (1 - ts) ** 2 * ts * p1y + 3 * (1 - ts) * ts ** 2 * p2y + ts ** 3
    return lambda u: float(np.interp(u, bx, by))


def _back(u, c1=1.70158):
    c3 = c1 + 1; return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2


EASE = {
    "linear": lambda u: u,
    "in": lambda u: u ** 2.4,
    "out": lambda u: 1 - (1 - u) ** 2.4,
    "inout": lambda u: u * u * (3 - 2 * u),
    "bezier": _bezier(0.92, 0.0, 0.08, 1.0),
    "overshoot": lambda u: _back(u, 3.6),
    "settle": lambda u: (1 - (1 - u / 0.55) ** 2.4) if u < 0.55 else 1 + 0.06 * math.sin(2 * math.pi * 2.0 * (u - 0.55) / 0.45) * math.exp(-2.5 * (u - 0.55) / 0.45),
    "spring": lambda u: 1 - math.exp(-3.2 * u) * math.cos(2 * math.pi * 2.5 * u),
}


def _disc_clip(src, t0, rng, out, pos, rad=None, alpha=None, r0=16):
    fr = raw(src, t0)[:N]; col = rng.choice(COLS); res = []
    for i, f in enumerate(fr):
        x, y = pos(i); r = r0 if rad is None else r0 * rad(i); a = 1.0 if alpha is None else alpha(i)
        u = np.zeros((H, W), np.uint8)
        if r > 0.5: cv2.circle(u, (int(round(x)), int(round(y))), int(round(r)), 255, -1, cv2.LINE_AA)
        res.append(comp(f, col, u.astype(np.float32) / 255 * a))
    wr(np.array(res), out); return col


def _track(f, r, th=60):
    xs, ys, ar, bw = [], [], [], []
    for i in range(len(f)):
        m = np.abs(f[i] - r[i]).max(axis=2) > th
        if m.sum() < 25: xs.append(np.nan); ys.append(np.nan); ar.append(0); bw.append(0); continue
        yy, xx = np.nonzero(m); xs.append(float(np.median(xx))); ys.append(float(np.median(yy))); ar.append(int(m.sum())); bw.append(int(np.percentile(xx, 99) - np.percentile(xx, 1)))
    return np.array(xs), np.array(ys), np.array(ar), np.array(bw)


def _line_clip(name):
    fn = EASE[name]
    def g(src, t0, rng, out):
        x0 = rng.uniform(0.08, 0.14) * W; x1 = (rng.uniform(0.52, 0.58) if name in ('overshoot', 'spring') else rng.uniform(0.78, 0.88)) * W; y = rng.uniform(0.35, 0.65) * H; flip = rng.random() < 0.5
        if flip: x0, x1 = W - x0, W - x1
        def pos(i):
            u = min(max((i - T0) / (T1 - T0), 0), 1); return x0 + (x1 - x0) * fn(u), y
        _disc_clip(src, t0, rng, out, pos)
        def t(f, r):
            x, _, ar, _ = _track(f, r)
            if np.isnan(x[2:46]).any() or ar[2:46].min() < 60: return False
            s = 1 if x1 > x0 else -1; x = (x - x[3]) * s; rg = x[44] - x[3]
            if rg < 130: return False
            v = np.diff(x); a = np.abs(v[T0:T0 + 13]).mean(); b = np.abs(v[T0 + 13:T0 + 26]).mean(); c = np.abs(v[T0 + 26:T1]).mean(); eps = 1e-6
            ov = (x.max() - x[44]) / rg; rev = int(np.sum((np.sign(v[:-1]) * np.sign(v[1:]) < 0) & (np.abs(v[:-1]) > 0.8) & (np.abs(v[1:]) > 0.8)))
            if name == "linear": return max(a, b, c) < 1.3 * min(a, b, c) and ov < 0.03
            if name == "in": return c > 2.2 * a and ov < 0.03
            if name == "out": return a > 2.2 * c and ov < 0.03
            if name == "inout": return 1.3 < b / (max(a, c) + eps) < 4 and ov < 0.03 and abs(a - c) < 0.6 * max(a, c)
            if name == "bezier": return b / (max(a, c) + eps) > 5 and ov < 0.03
            if name == "overshoot": return ov > 0.11 and rev <= 2
            if name == "settle": return 0.03 < ov < 0.1 and rev >= 2
            if name == "spring": return ov > 0.2 and rev >= 3
        return {"x0": x0}, t
    return g


def g_hold(src, t0, rng, out):
    x0 = rng.uniform(0.15, 0.25) * W; x1 = rng.uniform(0.75, 0.85) * W; y = rng.uniform(0.35, 0.65) * H; tj = rng.randint(20, 30)
    pos = lambda i: (x0 if i < tj else x1, y); _disc_clip(src, t0, rng, out, pos)
    def t(f, r):
        x, _, ar, _ = _track(f, r)
        if np.isnan(x[:46]).any(): return False
        v = np.abs(np.diff(x[:46])); rg = abs(x[44] - x[2]); return rg > 150 and v.max() > 0.8 * rg and np.sort(v)[-2] < 0.08 * rg
    return {"tj": tj}, t


def g_arcs(src, t0, rng, out):
    x0 = 0.12 * W; x1 = 0.88 * W; yb = rng.uniform(0.7, 0.8) * H; hh = rng.uniform(0.35, 0.5) * H
    def pos(i):
        u = min(max((i - T0) / (T1 - T0), 0), 1); return x0 + (x1 - x0) * u, yb - 4 * hh * u * (1 - u)
    _disc_clip(src, t0, rng, out, pos)
    def t(f, r):
        x, y, ar, _ = _track(f, r)
        if np.isnan(x[2:46]).any(): return False
        k = int(np.nanargmin(y[3:45])) + 3; return (np.diff(x[T0:T1]) > 0).mean() > 0.95 and 14 < k < 34 and y[3] - y[k] > 40 and y[44] - y[k] > 40
    return {"hh": hh}, t


def g_scaleanim(src, t0, rng, out):
    x = rng.uniform(0.3, 0.7) * W; y = rng.uniform(0.4, 0.6) * H
    rad = lambda i: 0.25 + 3.0 * sstep(T0, T1, i)
    _disc_clip(src, t0, rng, out, lambda i: (x, y), rad=rad)
    def t(f, r):
        x_, y_, ar, bw = _track(f, r)
        if ar[3] < 20 and False: return False
        return ar[44] > 6 * max(ar[4], 30) and np.all(np.diff(ar[4:44]) > -0.1 * ar[44]) and np.nanstd(x_[4:45]) < 5 and bw[44] > 2.5 * max(bw[4], 8)
    return {}, t


def g_opacity(src, t0, rng, out):
    x = rng.uniform(0.3, 0.7) * W; y = rng.uniform(0.4, 0.6) * H
    al = lambda i: sstep(T0, T1 - 8, i)
    col = _disc_clip(src, t0, rng, out, lambda i: (x, y), alpha=al, r0=34)
    def t(f, r):
        d = lambda i: float(np.abs(f[i] - r[i])[int(y) - 6:int(y) + 6, int(x) - 6:int(x) + 6].mean())
        m = lambda i: np.abs(f[i] - r[i]).max(axis=2) > 25
        w = lambda i: bbox_w(m(i))
        return d(2) < 8 and 18 < d(20) and d(20) < d(44) * 0.85 + 5 and d(44) > 40 and abs(w(30) - w(44)) < 0.25 * w(44) + 4 and w(44) > 40
    return {}, t


def g_anticip(src, t0, rng, out):
    x = rng.uniform(0.3, 0.7) * W; y = rng.uniform(0.4, 0.6) * H
    def rad(i):
        u = min(max((i - 6) / 30.0, 0), 1)
        if u < 0.3: return 1 - 0.45 * math.sin(math.pi * u / 0.3 * 0.5) ** 1  # shrink
        return 0.55 + (1.45 - 0.55) * min((u - 0.3) / 0.15, 1) - 0.45 * sstep(0.45, 1.0, u)  # pop then settle to 1.0
    _disc_clip(src, t0, rng, out, lambda i: (x, y), rad=lambda i: rad(i), r0=26)
    def t(f, r):
        _, _, ar, _ = _track(f, r, 50)
        a0 = ar[4]; mn = ar[5:14].min(); mx = ar[10:30].max(); fin = ar[44]
        return a0 > 300 and mn < 0.6 * a0 and mx > 1.35 * a0 and 0.6 * a0 < fin < 1.4 * a0 and int(np.argmin(ar[5:30])) + 5 < int(np.argmax(ar[8:36])) + 8
    return {}, t


# ---------------------------------------------------------------- camera
def _warp(frames_, fn, zoom):
    res = []
    for i, f in enumerate(frames_):
        tx, ty, rot = fn(i); M = cv2.getRotationMatrix2D((CX, CY), rot, zoom); M[0, 2] += tx; M[1, 2] += ty
        res.append(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
    return np.array(res)


def _shift_est(f, r, zoom, i):
    M = cv2.getRotationMatrix2D((CX, CY), 0, zoom); b = cv2.warpAffine(r[i], M, (W, H), borderMode=cv2.BORDER_REFLECT)
    (dx, dy), resp = cv2.phaseCorrelate(luma(b).astype(np.float32), luma(f[i]).astype(np.float32)); return dx, dy


def g_drift(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ang = rng.uniform(0, 2 * math.pi); amp = rng.uniform(22, 34); zoom = 1.14
    fn = lambda i: (amp * math.cos(ang) * i / N, amp * math.sin(ang) * i / N, 0)
    wr(_warp(fr, fn, zoom), out)
    def t(f, r):
        e = [_shift_est(f, r, zoom, i) for i in (2, 12, 24, 36, 45)]; d = np.array([np.hypot(*p) for p in e])
        return d[4] > 12 and d[0] < d[1] < d[2] < d[3] < d[4] + 3 and 0.3 < d[2] / (d[4] + 1e-6) < 0.7
    return {"amp": amp}, t


def g_idle(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ph = rng.uniform(0, 6); amp = rng.uniform(7, 11); zoom = 1.12; fq = rng.uniform(0.8, 1.1)
    fn = lambda i: (amp * math.sin(2 * math.pi * fq * i / FPS + ph), amp * 0.6 * math.sin(2 * math.pi * fq * 0.7 * i / FPS + ph), 0.8 * math.sin(2 * math.pi * fq * i / FPS + 1 + ph))
    wr(_warp(fr, fn, zoom), out)
    def t(f, r):
        e = np.array([_shift_est(f, r, zoom, i) for i in range(2, 46, 2)]); d = e[:, 0]
        rev = int(np.sum(np.sign(np.diff(d[:-1])) * np.sign(np.diff(d[1:])) < 0)); return d.max() - d.min() > 8 and rev >= 3 and abs(d.mean()) < 0.5 * (d.max() - d.min())
    return {}, t


# ---------------------------------------------------------------- strokes
RING_R = 62


def _ring_mask(frac, off=0.0, dash=None, wd=7):
    a = (ANG + math.pi / 2 - off) % (2 * math.pi) / (2 * math.pi); m = (np.abs(RAD - RING_R) < wd / 2).astype(np.float32)
    if dash is not None: m *= (np.floor(a * dash) % 2 == 0)
    return m * (a <= frac)


def _ring_cov(f, r, i, col):
    d = np.abs(f[i] - np.array(col, np.float32)).max(axis=2) < 100; band = np.abs(RAD - RING_R) < 5; a = ((ANG + math.pi / 2) % (2 * math.pi) / (2 * math.pi) * 36).astype(int) % 36
    return np.array([(d & band & (a == k)).sum() / max(((band & (a == k)).sum()), 1) for k in range(36)])


def g_trim(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = rng.choice(COLS); res = []
    for i, f in enumerate(fr):
        u = sstep(T0, T1 - 4, i); res.append(comp(f * 0.85, col, cv2.GaussianBlur(_ring_mask(u), (0, 0), 0.6)))
    wr(np.array(res), out)
    def t(f, r):
        c = lambda i: (_ring_cov(f, r, i, col) > 0.3).mean()
        return c(3) < 0.1 and 0.35 < c(23) < 0.75 and c(46) > 0.9 and c(12) < c(23) < c(34)
    return {}, t


def g_strokeanim(src, t0, rng, out):
    fr = raw(src, t0)[:N]; col = rng.choice(COLS); res = []; dsh = rng.choice([12, 16]); spd = rng.uniform(0.25, 0.4)
    for i, f in enumerate(fr):
        res.append(comp(f * 0.85, col, cv2.GaussianBlur(_ring_mask(1.0, off=2 * math.pi * spd * i / FPS, dash=dsh), (0, 0), 0.5)))
    wr(np.array(res), out)
    def t(f, r):
        a, b = _ring_cov(f, r, 6, col), _ring_cov(f, r, 36, col); cv_ = lambda x: x.mean()
        return 0.18 < a.mean() < 0.75 and 0.18 < b.mean() < 0.75 and np.corrcoef(a, b)[0, 1] < 0.7
    return {}, t


def g_strokereveal(src, t0, rng, out):
    fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); wd = rng.uniform(58, 72); ph = rng.uniform(0, 3); res = []
    yc = H / 2 + 38 * np.sin(X / 70.0 + ph); band = (np.abs(Y - yc) < wd / 2).astype(np.float32); band = cv2.GaussianBlur(band, (0, 0), 1.2)
    for i in range(n):
        u = sstep(T0, T1 - 3, i); m = (band * (X < u * (W + 40) - 20).astype(np.float32))[..., None]; res.append(fa[i] * (1 - m) + fb[i] * m)
    wr(np.array(res), out); rb = src_ref(s2, t2)
    def t(f, r):
        db = lambda i: (np.abs(f[i] - rb[i]).max(axis=2) < 25) & (np.abs(f[i] - r[i]).max(axis=2) > 25)
        cols = lambda i: (db(i).sum(axis=0) > 12).mean(); m46 = db(46)
        return cols(10) < 0.4 and 0.35 < cols(24) < 0.75 and cols(46) > 0.8 and 0.12 < m46.mean() < 0.45
    return {}, t


def _script(txt, sc, th):
    (w, h), _ = cv2.getTextSize(txt, cv2.FONT_HERSHEY_SCRIPT_COMPLEX, sc, th); return w, h


def _script_mask(txt, org, sc, th):
    u = np.zeros((H, W), np.uint8); cv2.putText(u, txt, org, cv2.FONT_HERSHEY_SCRIPT_COMPLEX, sc, 255, th, cv2.LINE_AA); return u.astype(np.float32) / 255


def _writeon(pen):
    def g(src, t0, rng, out):
        fr = raw(src, t0)[:N]; txt = rng.choice(["Game on", "New season", "Never give up", "Final whistle", "Big night"]); sc = 2.0; w, h = _script(txt, sc, 3); x0 = (W - w) // 2; y0 = int(rng.uniform(0.5, 0.65) * H)
        m0 = _script_mask(txt, (x0, y0), sc, 3); res = []
        for i, f in enumerate(fr):
            xr = x0 - 6 + (w + 14) * sstep(T0, T1 - 4, i); m = m0 * (X < xr); g = comp(f, (250, 250, 240), m)
            if pen and T0 <= i <= T1 - 3: cv2.circle(g, (int(xr), y0 - 8), 5, (255, 40, 40), -1, cv2.LINE_AA)
            res.append(g)
        wr(np.array(res), out)
        def t(f, r):
            m = lambda i: (np.abs(f[i] - r[i]).max(axis=2) > 80) & ~((f[i][..., 0] > 200) & (f[i][..., 1] < 90) & (f[i][..., 2] < 90))
            red = lambda i: ((f[i][..., 0] > 200) & (f[i][..., 1] < 90) & (f[i][..., 2] < 90) & (np.abs(f[i] - r[i]).max(axis=2) > 80)).sum()
            wa, wb, wc = bbox_w(m(16)), bbox_w(m(26)), bbox_w(m(46)); ok = 15 < wa < wb < wc and wc > 120 and wa < 0.5 * wc + 20 and diffcount(f, r, 2, 80) < 80
            return ok and ((red(26) > 25 and red(46) < 10) if pen else red(26) < 12)
        return {"txt": txt}, t
    return g


# ---------------------------------------------------------------- text
def g_crawl(src, t0, rng, out):
    fr = raw(src, t0)[:N]; lines = rng.choice([["A LONG TIME AGO", "IN A STADIUM FAR AWAY", "THE GAME BEGAN", "AND NOBODY WAS READY", "FOR WHAT CAME NEXT"], ["EPISODE ONE", "THE FINAL WHISTLE", "THE TEAM WAS DOWN", "BUT THE FANS STAYED", "AND THEN THE GOAL"]])
    cw, chh = 640, 520; can = np.zeros((chh * 2, cw), np.uint8)
    for k, ln in enumerate(lines):
        tw = text_size(ln, 1.2, 3)[0]; cv2.putText(can, ln, ((cw - tw) // 2, 60 + 80 * k), FONT, 1.2, 255, 3, cv2.LINE_AA)
    src_q = np.float32([[0, 0], [cw, 0], [cw, chh], [0, chh]]); dst = np.float32([[W * 0.38, H * 0.12], [W * 0.62, H * 0.12], [W * 0.98, H * 0.98], [W * 0.02, H * 0.98]]); M = cv2.getPerspectiveTransform(src_q, dst); res = []
    for i, f in enumerate(fr):
        off = int(-chh * 0.9 + 12 * i * 1.0 * 1.6); view = can[max(off, 0):max(off, 0) + chh] if off >= 0 else np.vstack([np.zeros((-off, cw), np.uint8), can[:chh + off]])
        if view.shape[0] < chh: view = np.vstack([view, np.zeros((chh - view.shape[0], cw), np.uint8)])
        w_ = cv2.warpPerspective(view.astype(np.float32) / 255, M, (W, H)); res.append(comp(f * 0.35, (255, 215, 0), np.clip(w_ * 1.2, 0, 1)))
    wr(np.array(res), out)
    def t(f, r):
        yl = lambda i: ((np.abs(f[i] - np.array((255, 215, 0), np.float32)).max(axis=2) < 80) & (np.abs(f[i] - r[i]).max(axis=2) > 60))
        a, b = yl(8), yl(22)
        if a.sum() < 150 or b.sum() < 150: return False
        ra = np.nonzero(a.any(axis=1))[0]; rb = np.nonzero(b.any(axis=1))[0]
        def slope(m):
            ys = [y for y in range(H) if m[y].sum() > 3]; ws = [bbox_w(m[y:y + 1]) for y in ys]
            return np.corrcoef(ys, ws)[0, 1] if len(ys) > 12 else -1
        return rb.min() < ra.min() - 20 and slope(b) > 0.5
    return {}, t


def g_texttilt(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(PHRASES); sc = 1.5; w, h = text_size(txt, sc, 4); sgn = rng.choice([-1, 1]); a1 = sgn * rng.uniform(12, 18); res = []
    base = tmask(txt, ((W - w) // 2, int(H * 0.55)), sc, 4)
    for i, f in enumerate(fr):
        ang = a1 * sstep(T0, T1 - 6, i); M = cv2.getRotationMatrix2D((CX, H * 0.55 - h / 2), ang, 1.0); m = cv2.warpAffine(base, M, (W, H)); res.append(comp(f * 0.8, (255, 255, 255), m))
    wr(np.array(res), out)
    def t(f, r):
        def angle(i):
            m = (np.abs(f[i] - r[i] * 0.8).max(axis=2) > 80).astype(np.uint8); ys, xs = np.nonzero(m)
            if len(xs) < 600: return None
            c = np.cov(np.vstack([xs, ys])); ev, evec = np.linalg.eigh(c); v = evec[:, 1]; return math.degrees(math.atan2(v[1], v[0]))
        a, b = angle(3), angle(46); a = None if a is None else ((a + 90) % 180) - 90; b = None if b is None else ((b + 90) % 180) - 90
        return a is not None and b is not None and abs(a) < 4 and abs(b - a) > 8
    return {"a1": a1}, t


def _rough(txt, sc, th, font, org, seed, jit=1.2):
    rr = np.random.default_rng(seed); u = np.zeros((H, W), np.uint8); cv2.putText(u, txt, org, font, sc, 255, th, cv2.LINE_AA); m = u.astype(np.float32) / 255; return m


def g_marker(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["GAME ON", "BIG NIGHT", "GOAL", "FULL TIME", "NEW SEASON"]); sc = 1.9; w, h = text_size(txt, sc, 9); org = ((W - w) // 2, int(H * 0.58)); m = tmask(txt, org, sc, 9)
    m = cv2.GaussianBlur(m, (0, 0), 1.3); m = np.clip((m - 0.35) * 3, 0, 1); col = rng.choice([(255, 235, 0), (255, 60, 60), (60, 255, 160)])
    rr = np.random.default_rng(rng.randrange(1 << 30)); streak = (rr.random((H, W)) > 0.08).astype(np.float32); streak = cv2.GaussianBlur(streak, (0, 0), 0.6)
    res = [comp(f * 0.8, col, m * (0.9 + 0.1 * streak) * sstep(0.1, 0.4, i / FPS)) for i, f in enumerate(fr)]; wr(np.array(res), out)
    def t(f, r):
        mm = chg(f, r, 30, 80); area = mm.sum(); bw_, bh_ = bbox_w(mm), bbox_h(mm)
        return diffcount(f, r, 2, 80) < 80 and area > 1400 and area / max(bw_ * bh_, 1) > 0.4 and bh_ > 34 and (np.abs(f[30] - np.array(col, np.float32)).max(axis=2) < 70)[mm].mean() > 0.7
    return {}, t


def g_brush(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["Game on", "Big night", "New season", "Rise up"]); sc = 2.6; w, h = _script(txt, sc, 6); org = ((W - w) // 2, int(H * 0.6)); m = _script_mask(txt, org, sc, 6)
    rr = np.random.default_rng(rng.randrange(1 << 30)); st = rr.random((H, W)).astype(np.float32); st = cv2.GaussianBlur(st, (0, 0), 0.1); st = cv2.blur(st, (13, 1)); st = (st > 0.44).astype(np.float32)
    m = m * (0.25 + 0.75 * st); col = rng.choice([(255, 255, 255), (255, 70, 60), (255, 210, 40)])
    res = [comp(f * 0.8, col, m * sstep(0.1, 0.4, i / FPS)) for i, f in enumerate(fr)]; wr(np.array(res), out)
    def t(f, r):
        mm = chg(f, r, 30, 70); ys, xs = np.nonzero(mm)
        if len(xs) < 700: return False
        bb = mm[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; h_ = bb.shape[0]
        runs = [np.sum(np.diff(np.concatenate([[0], row.astype(int), [0]])) == 1) for row in bb[h_ // 4:3 * h_ // 4]]
        return diffcount(f, r, 2, 80) < 80 and np.mean(runs) > 4.0 and (xs.max() - xs.min()) > 140
    return {}, t


def g_collage(src, t0, rng, out):
    fr = raw(src, t0)[:N]; words = rng.sample(["GAME", "ON", "NEW", "SEASON", "RISE", "GOAL", "LIVE", "NIGHT", "FINAL"], 5)
    boxes = []; lay = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    slots = [(0.05, 0.08), (0.55, 0.1), (0.3, 0.42), (0.04, 0.68), (0.58, 0.66)]
    for (fx, fy), wd in zip(slots, words):
        sc = rng.uniform(0.9, 1.4); tw, th = text_size(wd, sc, 3); pad = 8; bg = rng.choice([(250, 250, 240), (255, 220, 40), (240, 60, 70), (40, 40, 40)]); fg = (20, 20, 20) if bg in [(250, 250, 240), (255, 220, 40)] else (255, 255, 255)
        patch = np.zeros((th + 2 * pad + 6, tw + 2 * pad, 3), np.uint8); patch[:] = bg; cv2.putText(patch, wd, (pad, th + pad), FONT, sc, fg, 3, cv2.LINE_AA)
        ang = rng.uniform(-14, 14); hp, wp = patch.shape[:2]; M = cv2.getRotationMatrix2D((wp / 2, hp / 2), ang, 1.0); M[0, 2] += fx * W; M[1, 2] += fy * H
        pr = cv2.warpAffine(patch, M, (W, H)); mk = cv2.warpAffine(np.ones((hp, wp), np.float32), M, (W, H)); lay = lay * (1 - mk[..., None]) + pr * mk[..., None]; al = np.maximum(al, mk)
    res = []
    for i, f in enumerate(fr):
        a = al * min(1.0, 0.2 + 0.8 * sstep(0.1, 0.5, i / FPS)); res.append(f * (1 - a[..., None]) + lay * a[..., None])
    wr(np.array(res), out)
    def t(f, r):
        m = chg(f, r, 30, 60).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
        big = [s for s in st[1:] if s[4] > 700]; return len(big) >= 4 and 0.10 < m.mean() < 0.55 and diffcount(f, r, 2, 80) < 80
    return {}, t


def g_poster(src, t0, rng, out):
    fr = raw(src, t0)[:N]; bgc = rng.choice([(235, 60, 50), (250, 215, 30), (30, 60, 150), (240, 240, 230)]); fgc = (255, 255, 255) if sum(bgc) < 400 else (20, 20, 20); acc = rng.choice([(255, 230, 0), (255, 120, 40), (60, 210, 255)]) if sum(bgc) < 400 else (200, 30, 30)
    words = rng.sample(["GAME", "DAY", "LIVE", "FINAL", "ROAR", "TEAM", "NIGHT"], 3); poster = np.zeros((H, W, 3), np.float32); poster[:] = bgc; y = 20
    for k, wd in enumerate(words):
        sc = [3.3, 2.0, 2.8][k]; tw, th = text_size(wd, sc, 8); x = 14 if k % 2 == 0 else W - tw - 14; u = np.zeros((H, W, 3), np.uint8); cv2.putText(u, wd, (x, y + th), FONT, sc, (255, 255, 255), 8, cv2.LINE_AA)
        mk = (u[..., 0] > 128).astype(np.float32)[..., None]; poster = poster * (1 - mk) + np.array(acc if k == 1 else fgc, np.float32) * mk; y += th + 18
    res = []
    for i, f in enumerate(fr):
        a = sstep(0.05, 0.5, i / FPS); res.append(f * (1 - a) + poster * a)
    wr(np.array(res), out)
    def t(f, r):
        im = f[46]; dom = (np.abs(im - np.array(bgc, np.float32)).max(axis=2) < 40).mean(); txt = (np.abs(im - np.array(fgc, np.float32)).max(axis=2) < 50).mean()
        return 0.3 < dom < 0.85 and txt > 0.04 and corr(luma(im), luma(r[46])) < 0.5
    return {}, t


def g_tracked(src, t0, rng, out):
    fr = raw(src, t0)[:N]; lab = rng.choice(["TARGET", "PLAYER 7", "BALL", "FOCUS"]); sc = 0.55; tw, th = text_size(lab, sc, 2); ph = rng.uniform(0, 3); res = []; col = (0, 255, 120)
    def pos(i): return W * (0.5 + 0.28 * math.sin(0.9 * i / FPS + ph)), H * (0.5 + 0.18 * math.sin(1.4 * i / FPS + ph * 0.5))
    for i, f in enumerate(fr):
        x, y = pos(i); g = f.copy(); u = g.astype(np.uint8); cv2.rectangle(u, (int(x - 24), int(y - 24)), (int(x + 24), int(y + 24)), col, 2, cv2.LINE_AA); cv2.line(u, (int(x + 24), int(y - 24)), (int(x + 40), int(y - 40)), col, 2, cv2.LINE_AA)
        cv2.putText(u, lab, (int(x + 42), int(y - 40)), FONT, sc, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(u, lab, (int(x + 42), int(y - 40)), FONT, sc, (255, 255, 255), 1, cv2.LINE_AA); res.append(u.astype(np.float32))
    wr(np.array(res), out)
    def t(f, r):
        gx, wx = [], []
        for i in (4, 14, 24, 34, 44):
            m = np.abs(f[i] - r[i]).max(axis=2) > 70; gr = (np.abs(f[i] - np.array(col, np.float32)).max(axis=2) < 70) & m; wh = (f[i].min(axis=2) > 200) & m
            if gr.sum() < 60 or wh.sum() < 8: return False
            gy, gxx = np.nonzero(gr); wy, wxx = np.nonzero(wh); gx.append((gxx.mean(), gy.mean())); wx.append((wxx.mean() - gxx.mean(), wy.mean() - gy.mean()))
        gx = np.array(gx); wx = np.array(wx); return np.ptp(gx[:, 0]) > 60 and wx.std(axis=0).max() < 14
    return {}, t


# ---------------------------------------------------------------- mattes
def g_trackmatte(src, t0, rng, out):
    fr = raw(src, t0)[:N]; txt = rng.choice(["GOAL", "LIVE", "GAME", "ROAR"]); sc = 4.2; w, h = text_size(txt, sc, 14); m = tmask(txt, ((W - w) // 2, (H + h) // 2), sc, 14); res = []
    for i, f in enumerate(fr): res.append(f * (m * min(1.0, i / 4.0))[..., None])
    wr(np.array(res), out)
    def t(f, r):
        i = 30; lit = luma(f[i]) > 30; return 0.08 < lit.mean() < 0.4 and (np.abs(f[i] - r[i]).max(axis=2)[lit] < 40).mean() > 0.75 and (luma(f[i])[~lit].mean() < 12) and (luma(f[i]) < 14).mean() > 0.55
    return {}, t


def g_lumamatte(src, t0, rng, out):
    fr = raw(src, t0)[:N]; ang = rng.choice([0, math.pi]); res = []; w = rng.uniform(150, 210)
    for i, f in enumerate(fr):
        c = -80 + (W + 160) * sstep(T0, T1, i); c = c if ang == 0 else W - c; d = (X - c) * (1 if ang == 0 else -1); m = np.clip(1 - np.abs(d) / w, 0, 1) ** 1.0; res.append(f * m[..., None])
    wr(np.array(res), out)
    def t(f, r):
        def prof(i):
            rt = (luma(f[i]) + 1) / (luma(r[i]) + 1); ok = luma(r[i]) > 60; cs = []
            for x in range(0, W, 8):
                col = rt[:, x:x + 8][ok[:, x:x + 8]]; cs.append(np.median(col) if col.size > 30 else np.nan)
            return np.array(cs)
        p1, p2 = prof(14), prof(34)
        if np.isnan(p1).sum() > 20 or np.isnan(p2).sum() > 20: return False
        k1, k2 = np.nanargmax(p1), np.nanargmax(p2); soft = ((p1 > 0.1) & (p1 < 0.9)).mean()
        return abs(k1 - k2) > 8 and np.nanmax(p1) > 0.8 and soft > 0.3 and np.nanmin(p1) < 0.15
    return {}, t


def g_mattereveal(src, t0, rng, out):
    fa = raw(src, t0)[:N]; (s2, t2) = others(src, rng, 1)[0]; fb = raw(s2, t2)[:N]; n = min(len(fa), len(fb)); rr = np.random.default_rng(rng.randrange(1 << 30)); nz = cv2.GaussianBlur(rr.random((H, W)).astype(np.float32), (0, 0), 14); nz = (nz - nz.min()) / (nz.max() - nz.min()); res = []
    for i in range(n):
        u = sstep(T0, T1, i) * 1.2 - 0.1; m = np.clip((u - nz) * 14, 0, 1)[..., None]; res.append(fa[i] * (1 - m) + fb[i] * m)
    wr(np.array(res), out); rb = src_ref(s2, t2)
    def t(f, r):
        def bfrac(i): return ((np.abs(f[i] - rb[i]).max(axis=2) < 25) & (np.abs(f[i] - r[i]).max(axis=2) > 25)).mean()
        a, b, c = bfrac(14), bfrac(26), bfrac(36)
        mid = ((np.abs(f[26] - rb[26]).max(axis=2) < 25) & (np.abs(f[26] - r[26]).max(axis=2) > 25)).astype(np.uint8); nn, _, st, _ = cv2.connectedComponentsWithStats(mid)
        return a < b < c and a < 0.4 and c > 0.5 and nn - 1 >= 4 and corr(luma(f[46]), luma(rb[46])) > 0.9
    return {}, t


def g_banding(src, t0, rng, out):
    fr = raw(src, t0)[:N]; lv = rng.choice([5, 6]); step = 255.0 / (lv - 1)
    res = [np.round(cv2.GaussianBlur(f, (0, 0), 1.5) / step) * step for f in fr]; wr(np.array(res), out)
    def t(f, r):
        im = f[24]; lvl = np.arange(lv) * step; d = np.abs(im[..., None] - lvl).min(axis=3); return (d < 22).mean() > 0.85 and corr(luma(im), luma(r[24])) > 0.9 and lap_ok(im, r[24])
    return {"lv": lv}, t


def lap_ok(a, b):
    la = cv2.Laplacian(luma(a).astype(np.float32), cv2.CV_32F).var(); lb = cv2.Laplacian(luma(b).astype(np.float32), cv2.CV_32F).var(); return la > 0.2 * lb


GEN8 = {
    "linear motion": _line_clip("linear"), "easing in": _line_clip("in"), "easing out": _line_clip("out"), "ease-in-out": _line_clip("inout"), "bezier easing": _line_clip("bezier"),
    "overshoot": _line_clip("overshoot"), "settle": _line_clip("settle"), "spring animation": _line_clip("spring"), "hold keyframe": g_hold, "arcs": g_arcs, "scale animation": g_scaleanim,
    "opacity animation": g_opacity, "anticipation pop": g_anticip, "slow drift": g_drift, "idle motion": g_idle, "trim paths": g_trim, "stroke animation": g_strokeanim, "stroke reveal": g_strokereveal,
    "write-on": _writeon(False), "handwriting animation": _writeon(True), "crawl": g_crawl, "text tilt": g_texttilt, "marker font": g_marker, "brush font": g_brush, "text collage": g_collage,
    "typographic poster": g_poster, "tracked text": g_tracked, "track matte": g_trackmatte, "luma matte": g_lumamatte, "matte reveal": g_mattereveal, "banding": g_banding,
}

if __name__ == "__main__":
    gen.GEN.update(GEN8)
    if len(sys.argv) < 5: sys.argv += list(GEN8)
    gen.main()
