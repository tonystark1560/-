"""Lay sound effects under a rendered heist part, timed off the same cues the animation uses.

usage: heist_sfx.py en|ru <part> <in.mp4> <out.mp4>
"""
import sys

sys.path.insert(0, "/home/user/-/videos/_tools")
from heist_build import EPS, ru_project
from hf import Project
from sfx_mix import mix

# action -> (effect, peak level, longest tail in seconds)
SFX = {
    "pop": ("pop", .30, .5), "popall": ("sparkle", .16, 1.2), "flyall": ("whoosh-cinematic", .34, 1.6), "stamp": ("impact-bass-1", .42, 1.4),
    "alarm": ("error", .30, 1.6), "freeze": ("glitch-3", .22, 1.2), "type": ("typing", .22, 1.8), "glitch": ("glitch-1", .28, 1.0),
    "shake": ("impact-bass-2", .40, 1.8), "chainin": ("click", .28, .4), "rewind": ("glitch-2", .26, 1.4), "draw": ("whoosh", .28, 1.0),
    "reddenall": ("error", .26, 1.4), "counter": ("ping", .30, 1.0), "count": ("riser", .16, 1.3), "shrink": ("whoosh", .2, 1.0),
}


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
mix(src, dst, hits)
