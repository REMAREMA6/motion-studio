#!/usr/bin/env python3
"""Batch 9 generators (round 9 names). Same contract as gen8.py: effect + automatic test per name."""
import sys, math
import numpy as np, cv2
import gen
from gen import W, H, FPS, luma, src_ref
from gen2 import corr
from gen4 import others
from gen5 import raw, wr, sstep, text_size, FONT, N
from gen6 import X, Y, CX, CY, comp, tmask, chg, bbox_w, bbox_h

WORDS = ["GAME ON", "BIG NIGHT", "NEW SEASON", "FULL TIME", "RISE UP"]


def _get(src, t0): return raw(src, t0)[:N]
def _other(src, rng):
    (s, t) = others(src, rng, 1)[0]; return raw(s, t)[:N]
def _d(a, b): return float(np.abs(a - b).mean())
def _lap(a): return float(cv2.Laplacian(luma(a).astype(np.float32), cv2.CV_32F).var())
def _zoom(f, z, cx=CX, cy=CY):
    M = cv2.getRotationMatrix2D((cx, cy), 0, z); return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)


def g_keying(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); n = min(len(a), len(b)); cx = rng.uniform(.35, .65) * W
    m = (((X - cx) / 80.0) ** 2 + ((Y - H * .68) / 105.0) ** 2 < 1) | ((X - cx) ** 2 + (Y - H * .25) ** 2 < 38 ** 2); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1)[..., None]
    green = np.zeros((H, W, 3), np.float32); green[:] = (20, 230, 40); res = []
    for i in range(n):
        u = sstep(18, 28, i); bg = green * (1 - u) + b[i] * u; res.append(a[i] * m + bg * (1 - m))
    wr(res, out)
    def t(f, r):
        out_ = m[..., 0] < .02
        gr = lambda i: ((f[i][..., 1] > 180) & (f[i][..., 0] < 90) & (f[i][..., 2] < 100))[out_].mean()
        return gr(4) > .9 and gr(44) < .15
    return {}, t


def g_compositing(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); n = min(len(a), len(b)); x = rng.uniform(.3, .7) * W; rx, ry = rng.uniform(75, 100), rng.uniform(65, 85)
    m = cv2.GaussianBlur(((((X - x) / rx) ** 2 + ((Y - H / 2) / ry) ** 2) < 1).astype(np.float32), (0, 0), 9)[..., None]
    wr([a[i] * (1 - m * sstep(3, 16, i)) + b[i] * m * sstep(3, 16, i) for i in range(n)], out)
    def t(f, r):
        inside = m[..., 0] > .9; outside = m[..., 0] < .02
        d = np.abs(f[30] - r[30]).mean(axis=2); return d[inside].mean() > 25 and d[outside].mean() < 12
    return {}, t


def g_tracking(src, t0, rng, out):
    a = _get(src, t0); txt = rng.choice(["LEGACY", "SEASON", "GLORY", "MATCHDAY"]); sc = 1.2
    widths = [text_size(c, sc, 3)[0] for c in txt]; y = int(H * .56); res = []
    for i, f in enumerate(a):
        sp = -2 + 26 * sstep(3, 44, i); total = sum(widths) + sp * (len(txt) - 1); x = (W - total) / 2; u = np.zeros((H, W), np.uint8)
        for c, w in zip(txt, widths):
            cv2.putText(u, c, (int(x), y), FONT, sc, 255, 3, cv2.LINE_AA); x += w + sp
        res.append(comp(f * .7, (255, 255, 255), u.astype(np.float32) / 255))
    wr(res, out)
    def t(f, r):
        m = lambda i: np.abs(f[i] - r[i] * .7).max(axis=2) > 90
        w = [bbox_w(m(i)) for i in (4, 24, 46)]; return w[0] + 25 < w[1] and w[1] + 25 < w[2] and abs(bbox_h(m(4)) - bbox_h(m(46))) < 14
    return {}, t


def g_titlebuild(src, t0, rng, out):
    a = _get(src, t0); words = rng.choice([["THE", "FINAL", "CHAPTER"], ["ONE", "LAST", "GAME"], ["RISE", "OF A", "LEGEND"]]); ys = [70, 135, 200]; res = []
    masks = [tmask(w, ((W - text_size(w, 1.6, 4)[0]) // 2, y), 1.6, 4) for w, y in zip(words, ys)]
    for i, f in enumerate(a):
        g = f * .6
        for k, m in enumerate(masks):
            if i >= 6 + 12 * k: g = comp(g, (255, 255, 255), m)
        res.append(g)
    wr(res, out)
    def t(f, r):
        c = [int((np.abs(f[i] - r[i] * .6).max(axis=2) > 90).sum()) for i in (3, 12, 24, 40)]; return c[0] < 80 and c[1] > 300 and c[2] > c[1] + 300 and c[3] > c[2] + 300
    return {}, t


def g_pattern(src, t0, rng, out):
    a = _get(src, t0); kind = rng.choice(["rings", "stripes", "dots"]); col = rng.choice([(255, 60, 160), (40, 220, 255), (255, 210, 30)]); res = []
    for i, f in enumerate(a):
        p = i / FPS
        if kind == "rings": m = np.sin(np.hypot(X - CX, Y - CY) / 9.0 - 7 * p) > .5
        elif kind == "stripes": m = np.sin((X + Y) / 11.0 - 6 * p) > .5
        else: m = (np.sin(X / 8.0 + 4 * p) * np.sin(Y / 8.0)) > .45
        res.append(comp(f, col, m.astype(np.float32) * .7))
    wr(res, out)
    def t(f, r):
        m = lambda i: chg(f, r, i, 55); return .12 < m(10).mean() < .65 and (m(10) ^ m(14)).mean() > .06
    return {"kind": kind}, t


def g_textanim(src, t0, rng, out):
    a = _get(src, t0); mode = rng.choice(["character", "word", "line"]); sc = 1.3
    if mode == "character": parts = list(rng.choice(["CHAMPION", "UNBROKEN"]))
    elif mode == "word": parts = rng.choice([["NEVER", "GIVE", "UP"], ["THIS", "IS", "IT"]])
    else: parts = ["NEW SEASON", "SAME HUNGER", "MORE GOALS"]
    gap = 4 if mode == "character" else 16; sizes = [text_size(p, sc, 3)[0] for p in parts]; total = sum(sizes) + gap * (len(parts) - 1); pos = []; x = (W - total) // 2
    for k, p in enumerate(parts):
        if mode == "line": pos.append(((W - sizes[k]) // 2, 75 + 60 * k))
        else: pos.append((x, int(H * .56))); x += sizes[k] + gap
    step = 30 // len(parts); res = []
    for i, f in enumerate(a):
        g = f * .7
        for k, p in enumerate(parts):
            u = sstep(3 + step * k, 11 + step * k, i)
            if u <= 0: continue
            x0, y0 = pos[k]; dx, dy = (-(1 - u) * W, 0) if mode == "line" else (0, -(1 - u) * 60)
            g = comp(g, (255, 255, 255), tmask(p, (int(x0 + dx), int(y0 + dy)), sc, 3) * min(1.0, u * 2))
        res.append(g)
    wr(res, out)
    def t(f, r):
        c = [int((np.abs(f[i] - r[i] * .7).max(axis=2) > 90).sum()) for i in (2, 14, 46)]; return c[0] < 100 and c[1] > 150 and c[2] > c[1] * 1.3
    return {"mode": mode}, t


def g_graphicmatch(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); n = min(len(a), len(b)); x = int(rng.uniform(.35, .65) * W); rad = int(rng.uniform(55, 75)); cut = rng.randint(20, 28); res = []
    c1, c2 = rng.sample([(245, 245, 245), (255, 150, 20), (250, 220, 40), (230, 50, 50)], 2)
    for i in range(n):
        g = (a if i < cut else b)[i].astype(np.uint8).copy(); cv2.circle(g, (x, H // 2), rad, c1 if i < cut else c2, -1, cv2.LINE_AA)
        cv2.circle(g, (x, H // 2), rad // 2, (30, 30, 30), 4, cv2.LINE_AA); res.append(g)
    wr(res, out)
    def t(f, r):
        m = (X - x) ** 2 + (Y - H / 2) ** 2 < (rad - 6) ** 2
        col = lambda i, c: (np.abs(f[i] - np.array(c, np.float32)).max(axis=2)[m] < 45).mean()
        return col(cut - 3, c1) > .6 and col(cut + 3, c2) > .6 and _d(f[cut - 1][~m], f[cut][~m]) > 18
    return {"cut": cut}, t


def g_echo(src, t0, rng, out):
    a = _get(src, t0); col = rng.choice([(255, 255, 255), (60, 220, 255), (255, 80, 200)]); ph = rng.uniform(0, 6)
    pos = lambda i: (W * (.5 + .36 * math.sin(2.6 * i / FPS + ph)), H * (.5 + .22 * math.sin(3.4 * i / FPS)))
    res = []
    for i, f in enumerate(a):
        g = f.copy()
        for k in range(7, -1, -1):
            x, y = pos(i - 2 * k); u = np.zeros((H, W), np.uint8); cv2.circle(u, (int(x), int(y)), 22, 255, -1, cv2.LINE_AA)
            g = comp(g, col, u.astype(np.float32) / 255 * (1 - k / 8.5))
        res.append(g)
    wr(res, out)
    def t(f, r):
        hits = 0
        for i in (16, 24, 32):
            x, y = pos(i - 8); hits += float(np.abs(f[i] - r[i])[max(int(y) - 6, 0):int(y) + 6, max(int(x) - 6, 0):int(x) + 6].mean()) > 25
        return hits >= 2
    return {}, t


def g_repetition(src, t0, rng, out):
    a = _get(src, t0); ln = rng.choice([10, 12]); wr([a[i % ln] for i in range(N)], out)
    def t(f, r):
        return _d(f[2], f[2 + ln]) < 6 and _d(f[5], f[5 + 2 * ln]) < 6 and _d(r[2], r[2 + ln]) > 9
    return {"len": ln}, t


def g_staccato(src, t0, rng, out):
    a = _get(src, t0); clips = [a] + [_other(src, rng) for _ in range(3)]; res = []; cuts = []; i = 0; k = 0
    while i < N:
        ln = rng.randint(3, 5); c = clips[k % 4]; res += [c[j % len(c)] for j in range(i, min(i + ln, N))]; i += ln; k += 1
        if i < N: cuts.append(i)
    wr(res, out)
    def t(f, r):
        jumps = [_d(f[c - 1], f[c]) for c in cuts]; return len(cuts) >= 9 and np.mean([j > 18 for j in jumps]) > .75
    return {"cuts": cuts}, t


def g_symmetry(src, t0, rng, out):
    a = _get(src, t0); res = []; start = rng.randint(0, W // 2)
    for f in a:
        half = f[:, start:start + W // 2]; res.append(np.concatenate([half, half[:, ::-1]], axis=1))
    wr(res, out)
    def t(f, r):
        return _d(f[24], f[24][:, ::-1]) < 6 and _d(r[24], r[24][:, ::-1]) > 14
    return {}, t


def g_framing(src, t0, rng, out):
    a = _get(src, t0); kind = rng.choice(["door", "arch", "window"]); col = rng.choice([(15, 12, 10), (45, 30, 20), (20, 25, 35)])
    hole = np.zeros((H, W), np.uint8); x0, x1 = int(W * rng.uniform(.22, .3)), int(W * rng.uniform(.7, .78))
    if kind == "door": cv2.rectangle(hole, (x0, 30), (x1, H), 255, -1)
    elif kind == "arch": cv2.rectangle(hole, (x0, 110), (x1, H), 255, -1); cv2.ellipse(hole, ((x0 + x1) // 2, 110), ((x1 - x0) // 2, 85), 0, 180, 360, 255, -1)
    else: cv2.rectangle(hole, (x0, 40), (x1, H - 40), 255, -1)
    m = hole.astype(np.float32)[..., None] / 255; wr([f * m + np.array(col, np.float32) * (1 - m) for f in a], out)
    def t(f, r):
        o = hole == 0; i_ = hole == 255; return _d(f[24][o], np.array(col, np.float32)) < 8 and _d(f[24][i_], r[24][i_]) < 9 and _d(r[24][o], np.array(col, np.float32)) > 20
    return {"kind": kind}, t


def g_slowzoom(src, t0, rng, out):
    a = _get(src, t0); z1 = rng.uniform(1.12, 1.2); inward = rng.random() < .5
    zz = lambda i: 1 + (z1 - 1) * (i / (N - 1) if inward else 1 - i / (N - 1)); wr([_zoom(f, zz(i)) for i, f in enumerate(a)], out)
    def t(f, r):
        ok = lambda i: corr(luma(f[i]), luma(_zoom(r[i], zz(i)))) - corr(luma(f[i]), luma(r[i]))
        k = 46 if inward else 2; return ok(k) > .03
    return {"z1": z1, "in": inward}, t


def g_cropin(src, t0, rng, out):
    a = _get(src, t0); z = rng.uniform(1.6, 2.0); cut = rng.randint(20, 28); cx = rng.uniform(.4, .6) * W; cy = rng.uniform(.35, .55) * H
    wr([f if i < cut else _zoom(f, z, cx, cy) for i, f in enumerate(a)], out)
    def t(f, r):
        return corr(luma(f[cut - 2]), luma(r[cut - 2])) > .95 and corr(luma(f[cut + 2]), luma(_zoom(r[cut + 2], z, cx, cy))) > .93 and _d(f[cut + 2], r[cut + 2]) > 14
    return {"z": z, "cut": cut}, t


def g_anamorphic(src, t0, rng, out):
    a = _get(src, t0); bar = int((H - W / 2.39) / 2); px = rng.uniform(.25, .75) * W; py = rng.uniform(.35, .65) * H; res = []
    flare = (np.exp(-((Y - py) / 2.5) ** 2) * np.exp(-((X - px) / 190.0) ** 2) + .8 * np.exp(-(((X - px) / 7.0) ** 2 + ((Y - py) / 11.0) ** 2))).astype(np.float32)[..., None]
    for i, f in enumerate(a):
        g = f + flare * np.array((90, 170, 255), np.float32) * (.85 + .15 * math.sin(i / 3.0)); g = g.copy(); g[:bar] = 0; g[-bar:] = 0; res.append(g)
    wr(res, out)
    def t(f, r):
        row = f[24][int(py)] - r[24][int(py)]; return f[24][:bar - 3].mean() < 8 and f[24][-bar + 3:].mean() < 8 and row[..., 2].mean() > 30
    return {}, t


def g_pullfocus(src, t0, rng, out):
    a = _get(src, t0); split = rng.uniform(.4, .6) * W; first = rng.random() < .5
    left = cv2.GaussianBlur((X < split).astype(np.float32), (0, 0), 12)[..., None]; res = []
    for i, f in enumerate(a):
        u = sstep(12, 34, i); u = u if first else 1 - u; bl = cv2.GaussianBlur(f, (0, 0), 6); ml = left * (1 - u) + (1 - left) * u; res.append(f * ml + bl * (1 - ml))
    wr(res, out)
    def t(f, r):
        def ratio(i):
            a_ = _lap(f[i][:, :int(split) - 30]) / (_lap(r[i][:, :int(split) - 30]) + 1); b_ = _lap(f[i][:, int(split) + 30:]) / (_lap(r[i][:, int(split) + 30:]) + 1); return a_, b_
        x, y = ratio(3), ratio(45)
        if not first: x, y = y, x
        return x[0] > 2 * x[1] and y[1] > 2 * y[0]
    return {"first": first}, t


def g_breathing(src, t0, rng, out):
    a = _get(src, t0); amp = rng.uniform(.05, .075); fq = rng.uniform(.7, 1.0)
    z = lambda i: 1.02 + amp * (1 + math.sin(2 * math.pi * fq * i / FPS)); bl = lambda i: 2.2 * max(0.0, math.sin(2 * math.pi * fq * i / FPS))
    wr([cv2.GaussianBlur(_zoom(f, z(i)), (0, 0), bl(i) + .01) for i, f in enumerate(a)], out)
    def t(f, r):
        hi, lo = int(round(FPS / fq / 4)), int(round(3 * FPS / fq / 4)); q = lambda i: _lap(f[i]) / (_lap(r[i]) + 1)
        return q(lo) > 1.8 * q(hi) and corr(luma(f[hi]), luma(_zoom(r[hi], z(hi)))) > .9
    return {"amp": amp}, t


def g_exposure(src, t0, rng, out):
    a = _get(src, t0); up = rng.random() < .5; ev = rng.uniform(1.3, 1.8)
    wr([f * 2 ** ((ev if up else -ev) * sstep(8, 40, i)) for i, f in enumerate(a)], out)
    def t(f, r):
        q = lambda i: (luma(f[i]).mean() + 1) / (luma(r[i]).mean() + 1); return .9 < q(3) < 1.1 and (q(45) > 1.4 if up else q(45) < .55)
    return {"up": up}, t


def g_whitebalance(src, t0, rng, out):
    a = _get(src, t0); warm = rng.random() < .5; g = np.array((1.35, 1.02, .68) if warm else (.70, .98, 1.38), np.float32); cut = rng.randint(18, 28)
    wr([f * (1 + (g - 1) * sstep(cut - 5, cut + 5, i)) for i, f in enumerate(a)], out)
    def t(f, r):
        rb = lambda x: (x[..., 0].mean() + 1) / (x[..., 2].mean() + 1); q = lambda i: rb(f[i]) / rb(r[i])
        return .9 < q(3) < 1.1 and (q(45) > 1.35 if warm else q(45) < .72)
    return {"warm": warm}, t


def g_mixedfps(src, t0, rng, out):
    a = _get(src, t0); step = 4; first = rng.random() < .5; half = lambda i: (i < 24) == first
    wr([a[(i // step) * step] if half(i) else a[i] for i in range(N)], out)
    def t(f, r):
        low = range(4, 20) if first else range(28, 44); hi = range(28, 44) if first else range(4, 20)
        held = lambda rng_: np.mean([_d(f[i], f[i - 1]) < 2.0 for i in rng_])
        return held(low) > .6 and held(hi) < .2
    return {"first": first}, t


def g_mixedres(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); n = min(len(a), len(b)); cut = rng.randint(20, 28); k = rng.choice([5, 6]); first = rng.random() < .5
    low = lambda f: cv2.resize(cv2.resize(f, (W // k, H // k), interpolation=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_LINEAR)
    wr([low((a if i < cut else b)[i]) if (i < cut) == first else (a if i < cut else b)[i] for i in range(n)], out)
    def t(f, r):
        x, y = _lap(f[cut - 4]), _lap(f[cut + 4]); return (y > 3 * x) if first else (x > 3 * y)
    return {"cut": cut}, t


def g_mixedaspect(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); n = min(len(a), len(b)); cut = rng.randint(20, 28); kind = rng.choice(["9:16", "4:3", "1:1"]); w = int(H * {"9:16": 9 / 16, "4:3": 4 / 3, "1:1": 1}[kind]); x0 = (W - w) // 2
    res = []
    for i in range(n):
        if i < cut: res.append(a[i])
        else:
            g = np.zeros((H, W, 3), np.float32); g[:, x0:x0 + w] = cv2.resize(b[i][:, x0:x0 + w], (w, H)); res.append(g)
    wr(res, out)
    def t(f, r):
        side = lambda i: f[i][:, :x0 - 4].mean(); return side(cut - 4) > 25 and side(cut + 4) < 8 and f[cut + 4][:, x0 + 8:x0 + w - 8].mean() > 25
    return {"kind": kind, "cut": cut}, t


def g_still(src, t0, rng, out):
    a = _get(src, t0); b = _other(src, rng); at = rng.randint(14, 24); ln = rng.randint(12, 18); s = b[10]
    wr([a[i] if i < at else (s if i < at + ln else a[i - ln]) for i in range(N)], out)
    def t(f, r):
        return _d(f[at + 1], f[at + ln - 2]) < 3 and _d(f[at - 1], f[at + 1]) > 18 and _d(f[at + ln - 2], f[at + ln + 1]) > 18
    return {"at": at, "len": ln}, t


def g_framedrop(src, t0, rng, out):
    a = _get(src, t0); starts = sorted(rng.sample(range(6, 40, 9), 3)); res = list(a)
    for s in starts:
        for i in range(s + 1, s + 4): res[i] = a[s]
    wr(res, out)
    def t(f, r):
        held = all(_d(f[s], f[s + 3]) < 2.5 for s in starts); jump = np.mean([_d(f[s + 3], f[s + 4]) > 1.5 * (_d(r[s + 3], r[s + 4]) + .5) for s in starts]); return held and jump > .6 and _d(r[starts[0]], r[starts[0] + 3]) > 4
    return {"starts": starts}, t


def g_timefreeze(src, t0, rng, out):
    a = _get(src, t0); at = rng.randint(14, 20); z1 = rng.uniform(1.25, 1.4)
    wr([a[i] if i < at else _zoom(a[at], 1 + (z1 - 1) * sstep(at, N - 1, i)) for i in range(N)], out)
    def t(f, r):
        return corr(luma(f[46]), luma(_zoom(r[at], z1))) > .9 and corr(luma(f[46]), luma(r[at])) < .9 and _d(r[at], r[46]) > 8
    return {"at": at}, t


GEN9 = {
    "keying": g_keying, "compositing": g_compositing, "tracking animation": g_tracking, "title build": g_titlebuild, "procedural patterns": g_pattern,
    "character/word/line animation": g_textanim, "graphic match": g_graphicmatch, "echo/trails": g_echo, "repetition": g_repetition, "staccato cutting": g_staccato,
    "symmetry": g_symmetry, "framing within frame": g_framing, "slow zoom": g_slowzoom, "crop-in": g_cropin, "anamorphic lens": g_anamorphic, "pull focus": g_pullfocus,
    "lens breathing": g_breathing, "exposure": g_exposure, "white balance": g_whitebalance, "mixed frame rates": g_mixedfps, "mixed resolutions": g_mixedres,
    "mixed aspect ratios": g_mixedaspect, "still-frame insertion": g_still, "frame drop": g_framedrop, "time freeze": g_timefreeze,
}

if __name__ == "__main__":
    gen.GEN.update(GEN9)
    if len(sys.argv) < 5: sys.argv += list(GEN9)
    gen.main()
