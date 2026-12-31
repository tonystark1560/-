"""Lay sound effects under a rendered heist part, timed off the same cues the animation uses.

usage: heist_sfx.py en|ru <part> <in.mp4> <out.mp4>
"""
import re, subprocess, sys

import numpy as np

sys.path.insert(0, "/home/user/-/videos/_tools")
from heist_build import EPS, ru_project
from hf import Project

LIB = "/home/user/-/.claude/skills/media-use/audio/assets/sfx/"
SR = 48000
# action -> (effect, peak level, longest tail in seconds)
SFX = {
    "pop": ("pop", .30, .5), "popall": ("sparkle", .16, 1.2), "flyall": ("whoosh-cinematic", .34, 1.6), "stamp": ("impact-bass-1", .42, 1.4),
    "alarm": ("error", .30, 1.6), "freeze": ("glitch-3", .22, 1.2), "type": ("typing", .22, 1.8), "glitch": ("glitch-1", .28, 1.0),
    "shake": ("impact-bass-2", .40, 1.8), "chainin": ("click", .28, .4), "rewind": ("glitch-2", .26, 1.4), "draw": ("whoosh", .28, 1.0),
    "reddenall": ("error", .26, 1.4), "counter": ("ping", .30, 1.0), "count": ("riser", .16, 1.3), "shrink": ("whoosh", .2, 1.0),
}


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def effect(name, level, tail):
    x = load(LIB + name + ".mp3")
    on = np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max())
    x = x[on:on + int(tail * SR)].copy()
    n = min(len(x), int(.25 * SR))
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x * level / np.abs(x).max()


lang, n, src, dst = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
V = "/home/user/-/videos/binance-heist-"
P = ru_project(f"{V}ru-ep{n}", n) if lang == "ru" else Project(f"{V}ep{n}")
hits, t0 = [], 0
for i, f in enumerate(EPS[n][1], 1):
    if i > 1:
        hits.append((t0 - .1, ("whoosh-short", .16, .7)))
    at = lambda w: P.cue(i, w) if isinstance(w, str) else float(w)
    hits += [(t0 + at(e[0]), SFX[e[1]]) for e in f.get("ev", []) if e[1] in SFX]
    hits += [(t0 + at(t[1]), ("pop", .2, .4)) for t in f.get("tags", [])]
    hits += [(t0 + at(b[3]), ("pop", .3, .4)) for b in f.get("bubbles", [])]
    if "card" in f:
        hits.append((t0 + at(f["card"][1]), ("impact-bass-1", .36, 1.4)))
    t0 += P.dur(i)
mix = load(src)
last = {}
for t, (name, level, tail) in sorted(hits, key=lambda h: h[0]):
    if t - last.get(name, -9) < .25:
        continue
    last[name] = t
    x, a = effect(name, level, tail), int(max(0, t) * SR)
    b = min(len(mix), a + len(x))
    mix[a:b] += x[:b - a]
mix = np.where(np.abs(mix) > .8, np.sign(mix) * (.8 + .18 * np.tanh((np.abs(mix) - .8) / .18)), mix)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], input=mix.astype(np.float32).tobytes(), check=True)
print("sfx", len(last), "kinds", len(hits), "hits", f"{len(mix) / SR:.1f}s")
