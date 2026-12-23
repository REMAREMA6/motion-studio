#!/usr/bin/env python3
"""Pilot generator: makes labelled 3 s clips for 20 element names (+ 'none' negatives).

Each clip is made from a source video with ffmpeg (picture effects) or with a
synthesized sound stem mixed under the source sound (sound effects), then an
automatic test checks the effect is really present. Clips that fail are removed.

usage: gen.py SRC_DIR OUT_DIR N_PER_NAME [name ...]
"""
import sys, os, json, random, subprocess, time, glob, struct, wave, zlib
import numpy as np

W, H, FPS, DUR = 448, 252, 16, 3.0
BASE = f"scale={W}:{H}:flags=fast_bilinear,fps={FPS}"


def run(cmd):
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode()[-400:])


def probe_dur(f):
    o = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True)
    return float(o.stdout.strip())


def frames(path, w=W, h=H):
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    a = np.frombuffer(o, np.uint8)
    n = len(a) // (w * h * 3)
    return a[: n * w * h * 3].reshape(n, h, w, 3).astype(np.float32)


def audio(path):
    o = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "22050", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(o, np.int16).astype(np.float32) / 32768.0


def luma(f):
    return f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114


def encode(vf_or_fc, src, t0, out, extra_in_dur=None, fc=False, af=None, audio_in=None, dur=DUR):
    """vf_or_fc: simple vf string, or filter_complex (ending in [v]) when fc=True."""
    ind = extra_in_dur if extra_in_dur else dur + 0.2
    cmd = ["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{ind:.3f}", "-i", src]
    if audio_in:
        cmd += ["-i", audio_in]
    if fc:
        cmd += ["-filter_complex", vf_or_fc, "-map", "[v]"]
    else:
        cmd += ["-vf", vf_or_fc, "-map", "0:v"]
    if audio_in:
        cmd += ["-map", "1:a"]
    elif af:
        cmd += ["-af", af, "-map", "0:a"]
    else:
        cmd += ["-map", "0:a?"]
    cmd += ["-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "48k", "-ac", "1", "-ar", "22050", out]
    run(cmd)


# ---------------------------------------------------------------- picture effects
# each returns (params, test) ; test(frames_array, ref_frames_array) -> bool

def src_ref(src, t0, dur=DUR):
    """plain version of the same segment, to compare against"""
    tmp = f"/tmp/ref_{os.getpid()}.mp4"
    encode(BASE, src, t0, tmp, dur=dur)
    f = frames(tmp)
    os.remove(tmp)
    return f


def g_none(src, t0, rng, out):
    encode(BASE, src, t0, out)
    return {}, lambda f, r: len(f) >= 40


def g_fade_in(src, t0, rng, out):
    d = rng.uniform(0.8, 1.6)
    encode(f"{BASE},fade=t=in:st=0:d={d:.2f}", src, t0, out, af=f"afade=t=in:d={d:.2f}")
    def t(f, r):
        L = luma(f).mean(axis=(1, 2)); R = luma(r).mean(axis=(1, 2))
        return L[0] < 0.2 * max(R[0], 20) and L[-1] > 0.7 * R[-1]
    return {"d": d}, t


def g_fade_out(src, t0, rng, out):
    d = rng.uniform(0.8, 1.6)
    encode(f"{BASE},fade=t=out:st={DUR - d:.2f}:d={d:.2f}", src, t0, out, af=f"afade=t=out:st={DUR - d:.2f}:d={d:.2f}")
    def t(f, r):
        L = luma(f).mean(axis=(1, 2)); R = luma(r).mean(axis=(1, 2))
        return L[-1] < 0.2 * max(R[-1], 20) and L[0] > 0.7 * R[0]
    return {"d": d}, t



def dip_fc(colour, a):
    """picture fades out to a colour at a+0.5 s, then fades in from it (two segments joined)"""
    m = a + 0.5
    return (f"[0:v]{BASE},split=2[x][y];[x]trim=0:{m:.2f},setpts=PTS-STARTPTS,fade=t=out:st={a:.2f}:d=0.5:color={colour}[v1];"
            f"[y]trim={m:.2f}:{DUR + 0.1:.2f},setpts=PTS-STARTPTS,fade=t=in:st=0:d=0.5:color={colour}[v2];[v1][v2]concat=n=2:v=1:a=0[v]")

def g_dip_white(src, t0, rng, out):
    a = rng.uniform(0.8, 1.3)
    encode(dip_fc("white", a), src, t0, out, fc=True)
    def t(f, r):
        i = int((a + 0.5) * FPS)
        w = luma(f[max(0, i - 2): i + 3]).mean(axis=(1, 2)).max()
        return w > 232 and luma(f[0]).mean() < 232 and luma(f[-1]).mean() < 235
    return {"a": a}, t


COLS = {"red": (255, 0, 0), "blue": (0, 0, 255), "green": (0, 200, 0), "orange": (255, 140, 0)}


def g_dip_colour(src, t0, rng, out):
    name = rng.choice(list(COLS)); a = rng.uniform(0.8, 1.3)
    hexc = "0x%02x%02x%02x" % COLS[name]
    encode(dip_fc(hexc, a), src, t0, out, fc=True)
    def t(f, r):
        i = int((a + 0.5) * FPS)
        m = f[i].mean(axis=(0, 1))
        return np.abs(m - np.array(COLS[name])).max() < 45
    return {"colour": name, "a": a}, t


def g_freeze(src, t0, rng, out):
    t1 = rng.uniform(0.6, 1.1); d = rng.uniform(1.0, 1.5); rest = DUR - t1 - d
    fc = (f"[0:v]{BASE},split=2[a][b];[a]trim=0:{t1:.2f},setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={d:.2f}[v1];"
          f"[b]trim={t1:.2f}:{t1 + rest + 0.1:.2f},setpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=1:a=0[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        i0 = int(t1 * FPS) + 2; i1 = int((t1 + d) * FPS) - 2
        seg = f[i0:i1]
        hold = np.abs(np.diff(seg, axis=0)).mean() if len(seg) > 2 else 99
        mov = np.abs(np.diff(f[: int(t1 * FPS) - 1], axis=0)).mean()
        return hold < 1.2 and (mov > 1.5 * hold or hold < 0.5)
    return {"t1": t1, "hold": d}, t


def g_reverse(src, t0, rng, out):
    encode(f"{BASE},trim=0:{DUR:.2f},setpts=PTS-STARTPTS,reverse", src, t0, out, af="atrim=0:3,areverse")
    def t(f, r):
        n = min(len(f), len(r))
        # reversed frame i should match plain frame n-1-i better than plain frame i
        i = n // 3
        e_rev = np.abs(f[i] - r[n - 1 - i]).mean(); e_fwd = np.abs(f[i] - r[i]).mean()
        return e_rev < e_fwd
    return {}, t


def g_speed_ramp(src, t0, rng, out):
    slow = rng.uniform(0.3, 0.5); fast = rng.uniform(2.2, 3.5); ta = rng.uniform(0.5, 0.8)
    # slow part: source ta seconds at 'slow' speed ; fast part: rest at 'fast' speed
    out_a = ta / slow
    out_b = DUR - out_a
    if out_b < 0.6:
        slow = 0.5; out_a = ta / slow; out_b = DUR - out_a
    fast = max(1.8, min(fast, (3.9 - ta) / out_b))
    src_b = out_b * fast
    fc = (f"[0:v]{BASE},split=2[a][b];[a]trim=0:{ta:.2f},setpts=(PTS-STARTPTS)/{slow:.3f}[v1];"
          f"[b]trim={ta:.2f}:{ta + src_b:.2f},setpts=(PTS-STARTPTS)/{fast:.3f}[v2];[v1][v2]concat=n=2:v=1:a=0[v]")
    encode(fc, src, t0, out, fc=True, extra_in_dur=ta + src_b + 0.3)
    def t(f, r):
        ia = int(out_a * FPS)
        early = np.abs(np.diff(f[2:ia - 1], axis=0)).mean(); late = np.abs(np.diff(f[ia + 1:], axis=0)).mean()
        return late > 1.5 * early
    return {"slow": slow, "fast": fast}, t


def g_jump_cut(src, t0, rng, out):
    a = rng.uniform(0.9, 1.5); g = rng.uniform(0.5, 1.0)
    fc = (f"[0:v]{BASE},split=2[a][b];[a]trim=0:{a:.2f},setpts=PTS-STARTPTS[v1];"
          f"[b]trim={a + g:.2f}:{DUR + g + 0.1:.2f},setpts=PTS-STARTPTS[v2];[v1][v2]concat=n=2:v=1:a=0[v]")
    af = f"aselect='lt(t,{a:.2f})+gte(t,{a + g:.2f})',asetpts=N/SR/TB"
    encode(fc, src, t0, out, fc=True, af=af, extra_in_dur=DUR + g + 0.3)
    def t(f, r):
        d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2, 3))
        i = int(a * FPS)
        near = d[i - 1: i + 2].max()
        rest = np.concatenate([d[: i - 2], d[i + 3:]])
        return near > 2.0 * np.median(rest) and near > rest.max() * 0.9 and near > 8
    return {"a": a, "gap": g}, t


def g_vignette(src, t0, rng, out):
    ang = rng.uniform(0.6, 0.95)
    encode(f"{BASE},vignette=a={ang:.2f}", src, t0, out)
    def t(f, r):
        def ratio(x):
            l = luma(x).mean(axis=0)
            c = l[H // 3: 2 * H // 3, W // 3: 2 * W // 3].mean(); k = np.concatenate([l[:30, :40].ravel(), l[-30:, -40:].ravel(), l[:30, -40:].ravel(), l[-30:, :40].ravel()]).mean()
            return k / max(c, 1)
        return ratio(f) < 0.75 * ratio(r) or ratio(f) < 0.4
    return {"angle": ang}, t


def g_grain(src, t0, rng, out):
    s = rng.randint(40, 70)
    encode(f"{BASE},noise=alls={s}:allf=t+u", src, t0, out)
    def t(f, r):
        def hf(x):
            l = luma(x)
            return np.abs(l[:, 1:, :] - l[:, :-1, :]).mean()
        return hf(f) > 1.3 * hf(r) and hf(f) > hf(r) + 1.0
    return {"strength": s}, t


def g_chroma(src, t0, rng, out):
    s = rng.randint(3, 7)
    encode(f"{BASE},format=rgb24,rgbashift=rh=-{s}:bh={s}", src, t0, out)
    def t(f, r):
        # horizontal offset between red and blue channels along luma edges
        def off(x):
            m = x[len(x) // 2]
            rch = m[..., 0].mean(axis=0); bch = m[..., 2].mean(axis=0)
            best, bs = 1e9, 0
            for k in range(-9, 10):
                e = np.abs(np.roll(rch, k) - bch).mean()
                if e < best: best, bs = e, k
            return bs
        return abs(off(f)) >= max(2, s - 2) and abs(off(f)) > abs(off(r))
    return {"shift": s}, t


def g_poster(src, t0, rng, out):
    lv = rng.choice([3, 4, 5]); st = 256 // lv
    e = f"trunc(val/{st})*{st}+{st // 2}"
    encode(f"{BASE},lutrgb=r='{e}':g='{e}':b='{e}'", src, t0, out)
    def t(f, r):
        x = f[len(f) // 2][..., 1].ravel()
        levels = np.array([k * st + st // 2 for k in range(lv)])
        d = np.abs(x[:, None] - levels[None, :]).min(axis=1)
        return (d < 14).mean() > 0.75
    return {"levels": lv}, t


def g_desat(src, t0, rng, out):
    s = rng.uniform(0, 0.12)
    encode(f"{BASE},hue=s={s:.2f}", src, t0, out)
    def t(f, r):
        def sat(x):
            m = x[len(x) // 2]
            mx = m.max(axis=2); mn = m.min(axis=2)
            return ((mx - mn) / np.maximum(mx, 1)).mean()
        return sat(f) < 0.25 * max(sat(r), 0.05) + 0.03
    return {"sat": s}, t


def g_letterbox(src, t0, rng, out):
    bar = rng.choice([32, 36, 44])
    encode(f"{BASE},crop={W}:{H - 2 * bar}:0:{bar},pad={W}:{H}:0:{bar}:black", src, t0, out)
    def t(f, r):
        l = luma(f).mean(axis=0)
        return l[: bar - 3].mean() < 10 and l[-(bar - 3):].mean() < 10 and l[H // 2 - 20: H // 2 + 20].mean() > 15
    return {"bar": bar}, t


def g_vertical(src, t0, rng, out):
    # true 9:16 portrait file (centre crop)
    xo = rng.choice([0.5, 0.35, 0.65])
    encode(f"fps={FPS},crop=ih*9/16:ih:(iw-ih*9/16)*{xo}:0,scale=144:256:flags=fast_bilinear", src, t0, out)
    def t(f, r):
        return True  # checked by ffprobe in check_dims
    return {"x": xo}, t


def g_glow(src, t0, rng, out):
    th = rng.randint(110, 150); sg = rng.uniform(14, 24); op = rng.uniform(0.8, 1.0)
    e = f"if(gt(val,{th}),val,0)"
    fc = (f"[0:v]{BASE},split=2[a][b];[b]lutrgb=r='{e}':g='{e}':b='{e}',gblur=sigma={sg:.1f}[g];"
          f"[a][g]blend=all_mode=screen:all_opacity={op:.2f}[v]")
    encode(fc, src, t0, out, fc=True)
    def t(f, r):
        L = luma(f); R = luma(r)
        return L.mean() > R.mean() * 1.07 and np.abs(L - R).mean() > 4
    return {"thresh": th, "sigma": sg}, t


# ---------------------------------------------------------------- sound effects (stems mixed under source sound)
SR = 22050


def stem_save(x, path):
    x = np.clip(x, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


def shaped_noise(rng, n, cutoffs, band="lp"):
    """time-varying filtered noise: per-block FFT mask, overlap-add"""
    blk = 1024; hop = blk // 2
    win = np.hanning(blk)
    out = np.zeros(n + blk)
    freqs = np.fft.rfftfreq(blk, 1 / SR)
    x = rng.standard_normal(n + blk)
    for i, s in enumerate(range(0, n, hop)):
        c = np.interp(s / n, np.linspace(0, 1, len(cutoffs)), cutoffs)
        spec = np.fft.rfft(x[s: s + blk] * win)
        m = (freqs < c) if band == "lp" else (freqs > c)
        out[s: s + blk] += np.fft.irfft(spec * m) * win
    return out[:n]


def mix_audio(src, t0, stem, level_db, tmp_wav):
    # source sound (3 s) + stem
    base = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{DUR:.2f}", "-i", src, "-vn", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                          capture_output=True).stdout
    b = np.frombuffer(base, np.int16).astype(np.float32) / 32768.0
    n = int(DUR * SR)
    b = np.pad(b, (0, max(0, n - len(b))))[:n]
    rms_b = max(np.sqrt((b ** 2).mean()), 0.02)
    st = stem[:n]
    rms_s = max(np.sqrt((st ** 2).mean()), 1e-6)
    st = st / rms_s * rms_b * 10 ** (level_db / 20)
    m = b + st
    pk = np.abs(m).max()
    if pk > 0.95: m = m / pk * 0.95
    stem_save(m, tmp_wav)
    return b, st, m


def snd_gen(kind):
    def g(src, t0, rng, out):
        n = int(DUR * SR)
        st = np.zeros(n)
        if kind == "sweep":  # white-noise sweep: noise whose bright edge rises
            L = rng.uniform(1.8, 2.6); s0 = int(rng.uniform(0.2, 0.6) * SR)
            m = int(L * SR)
            x = shaped_noise(rng, m, [300, 12000])
            env = np.linspace(0.2, 1, m) ** 1.5
            st[s0: s0 + m] = (x * env)[: n - s0]
        elif kind == "vinyl":  # crackle: sparse clicks + faint hiss
            rate = rng.uniform(10, 30)
            k = int(rate * DUR)
            for p in rng.integers(0, n - 200, k):
                a = rng.uniform(0.3, 1.0) * rng.choice([-1, 1])
                tail = np.exp(-np.arange(120) / rng.uniform(8, 30)) * a
                st[p: p + 120] += tail[: n - p]
            st += rng.standard_normal(n) * 0.01
        elif kind == "revcym":  # reverse cymbal: bright noise swell that ends sharply
            L = rng.uniform(1.4, 2.2); m = int(L * SR)
            x = shaped_noise(rng, m, [3500], band="hp")
            env = np.exp(-np.arange(m) / (0.28 * m))
            c = (x * env)[::-1]
            e = int(rng.uniform(2.3, 2.85) * SR)
            s0 = max(0, e - m)
            seg = c[m - (e - s0):]
            st[s0:e] = seg
        return st
    def make(src, t0, rng, out):
        st = g(src, t0, rng, out)
        wav = f"/tmp/mix_{os.getpid()}.wav"
        b, sc, m = mix_audio(src, t0, st, rng.uniform(-8, -3), wav)
        encode(BASE, src, t0, out, audio_in=wav)
        os.remove(wav)
        return {"kind": kind}, snd_test(kind, st)
    return make


def centroid(x):
    sp = np.abs(np.fft.rfft(x * np.hanning(len(x)))); fr = np.fft.rfftfreq(len(x), 1 / SR)
    return (sp * fr).sum() / max(sp.sum(), 1e-9)


def snd_test(kind, st):
    def t(f, r):
        act = np.where(np.abs(st) > 1e-3)[0]
        if len(act) < SR * 0.3: return False
        a0, a1 = act[0], act[-1]
        seg = st[a0:a1]
        q = len(seg) // 4
        if kind == "sweep":
            return centroid(seg[-q:]) > 1.8 * centroid(seg[:q])
        if kind == "revcym":
            env = np.convolve(np.abs(seg), np.ones(512) / 512, "same")
            return np.argmax(env) > 0.8 * len(seg) and env[: q].mean() < 0.4 * env.max()
        if kind == "vinyl":
            x = seg - seg.mean()
            kurt = (x ** 4).mean() / max((x ** 2).mean() ** 2, 1e-12)
            return kurt > 25
        return False
    return t


GEN = {
    "none": g_none, "fade-in": g_fade_in, "fade-out": g_fade_out, "dip to white": g_dip_white, "dip to colour": g_dip_colour,
    "freeze frame": g_freeze, "reverse motion": g_reverse, "speed ramp": g_speed_ramp, "jump cut": g_jump_cut,
    "vignette": g_vignette, "grain": g_grain, "chromatic aberration": g_chroma, "posterization": g_poster,
    "desaturation": g_desat, "letterbox": g_letterbox, "9:16 vertical": g_vertical, "glow": g_glow,
    "white-noise sweep": snd_gen("sweep"), "vinyl crackle": snd_gen("vinyl"), "reverse cymbal": snd_gen("revcym"),
}


def check_dims(path, name):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    w, h = int(o[0]), int(o[1])
    return (abs(w / h - 9 / 16) < 0.02) if name == "9:16 vertical" else (w, h) == (W, H)


CUTS = json.load(open(os.environ.get("CUTS_FILE") or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cuts.json')))
SEED_OFFSET = int(os.environ.get("SEED_OFFSET", "0"))


def main():
    srcdir, outdir, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    names = sys.argv[4:] or list(GEN)
    srcs = sorted(glob.glob(os.path.join(srcdir, "*.mp4")))
    man = open(os.path.join(outdir, "manifest.jsonl"), "a")
    stats = {}
    for name in names:
        od = os.path.join(outdir, name.replace(" ", "_").replace(":", "x"))
        os.makedirs(od, exist_ok=True)
        ok = bad = 0; secs = 0.0
        for seed in range(SEED_OFFSET, SEED_OFFSET + n):
            t_start = time.time()
            for attempt in range(4):
                rng = random.Random(f"{name}-{seed}-{attempt}")
                nprng = np.random.default_rng(zlib.crc32(f"{name}-{seed}-{attempt}".encode()))
                out = os.path.join(od, f"{seed:04d}.mp4")
                src = None; ref = None
                wins = [(k, w) for k, v in CUTS.items() for w in v["windows"] if w[1] - w[0] >= 4.4]
                k, w = wins[rng.randrange(len(wins))]
                src = os.path.join(srcdir, k)
                t0 = rng.uniform(w[0] + 0.1, w[1] - 4.3)
                ref = src_ref(src, t0, dur=DUR)
                if True:
                    try:
                        g = GEN[name]
                        params, test = g(src, t0, nprng if name in ("white-noise sweep", "vinyl crackle", "reverse cymbal") else rng, out)
                        f = frames(out, *((144, 256) if name == "9:16 vertical" else (W, H)))
                        rr = None if name in ("white-noise sweep", "vinyl crackle", "reverse cymbal", "9:16 vertical", "none") else ref
                        passed = bool(test(f, rr)) and check_dims(out, name)
                    except Exception as e:
                        params, passed = {"error": str(e)[:200]}, False
                if passed: break
            dt = time.time() - t_start
            secs += dt
            if not passed:
                bad += 1
                if os.path.exists(out): os.rename(out, out + ".FAILED")
            else:
                ok += 1
            man.write(json.dumps({"name": name, "seed": seed, "src": os.path.basename(src), "t0": round(t0, 2), "params": params, "passed": passed, "secs": round(dt, 2),
                                  "file": out if passed else None, "bytes": os.path.getsize(out) if passed else 0}) + "\n"); man.flush()
        stats[name] = (ok, bad, round(secs / n, 2))
        print(name, "pass", ok, "fail", bad, "s/clip", round(secs / n, 2), flush=True)
    return stats


if __name__ == "__main__":
    main()
