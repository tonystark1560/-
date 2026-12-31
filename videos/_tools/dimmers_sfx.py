"""Wind, a low drone and story effects for The Dimmers, timed off the same cues as the picture.

usage: dimmers_sfx.py en|ru <part> <project_dir> <in.mp4> <out.mp4>
"""
import sys

sys.path.insert(0, "/home/user/-/videos/_tools")
from dimmers import at, project, spans
from sfx_mix import mix

SFX = {
    "flicker": ("glitch-3", .20, .9), "hl_dim": ("glitch-3", .24, 1.2), "bend": ("whoosh", .16, .9), "lean": ("riser", .20, 1.6), "shrink": ("riser", .18, 1.6),
    "beam_dim": ("riser", .16, 1.8), "darkout": ("impact-bass-1", .42, 1.6), "flare": ("whoosh-cinematic", .42, 1.8), "fire": ("whoosh-cinematic", .42, 2.0),
    "white": ("impact-bass-2", .34, 1.4), "retreat": ("whoosh", .30, 1.0), "burn": ("whoosh-cinematic", .40, 2.2), "wall_split": ("impact-bass-2", .42, 1.8),
    "counter": ("ping", .22, .9), "shake": ("impact-bass-2", .36, 1.6), "step": ("impact-bass-1", .28, .7), "candle_out": ("whoosh-short", .24, .8),
    "town_out": ("impact-bass-1", .26, .9), "wave_stop": ("glitch-1", .24, .9), "show": ("chime", .18, 2.0), "pop": ("click", .22, .4), "tracks": ("glitch-3", .16, 1.0),
}

lang, part, root, src, dst = sys.argv[1], int(sys.argv[2]), *sys.argv[3:6]
P, _, frames, _, _ = project(root, part, lang)
hits, t0 = [], 0
for n, f in enumerate(frames, 1):
    cue = lambda w: t0 + at(P, n, w)
    if n > 1:
        hits.append((t0 - .1, ("whoosh-short", .10, .7)))
    hits += [(t0 + s[1], ("impact-bass-1", .24, 1.0)) for s in spans(P, part, n)[1:]]
    hits += [(cue(e[0]), SFX[e[1]]) for e in f.get("ev", []) if e[1] in SFX]
    hits += [(cue(t[1]), ("pop", .14, .4)) for t in f.get("tags", [])]
    if "card" in f:
        hits.append((cue(f["card"][1]) + .2, ("impact-bass-2", .42, 2.0)))
    t0 += P.dur(n)
mix(src, dst, hits, [("wind", .013, 1.5), ("drone", .016, 2.5)])
