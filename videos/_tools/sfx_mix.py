"""Mix sound effects under a rendered video. mix(src, dst, hits, beds)

hits: [(seconds, (name, peak level, longest tail in seconds))]; beds: [(name, level, fade)] loop under the whole video
A name is a file in the media-use library or in _tools/sfx.
"""
import os, subprocess

import numpy as np

LIBS = ("/home/user/-/.claude/skills/media-use/audio/assets/sfx/", "/home/user/-/videos/_tools/sfx/")
SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def find(name):
    return next(d + name + ".mp3" for d in LIBS if os.path.exists(d + name + ".mp3"))


def effect(name, level, tail):
    x = load(find(name))
    on = np.argmax(np.abs(x).max(1) > .02 * np.abs(x).max())
    x = x[on:on + int(tail * SR)].copy()
    n = min(len(x), int(.25 * SR))
    x[-n:] *= np.linspace(1, 0, n)[:, None]
    return x * level / np.abs(x).max()


def mix(src, dst, hits, beds=()):
    out = load(src)
    for name, level, fade in beds:
        x = load(find(name))
        x = np.tile(x, (len(out) // len(x) + 1, 1))[:len(out)] * level / np.sqrt((x ** 2).mean())
        f = int(fade * SR)
        x[:f] *= np.linspace(0, 1, f)[:, None]
        x[-f:] *= np.linspace(1, 0, f)[:, None]
        out += x
    last = {}
    for t, (name, level, tail) in sorted(hits, key=lambda h: h[0]):
        if t - last.get(name, -9) < .25:
            continue
        last[name] = t
        x, a = effect(name, level, tail), int(max(0, t) * SR)
        b = min(len(out), a + len(x))
        out[a:b] += x[:b - a]
    out = np.where(np.abs(out) > .8, np.sign(out) * (.8 + .18 * np.tanh((np.abs(out) - .8) / .18)), out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], input=out.astype(np.float32).tobytes(), check=True)
    print("sfx", len(last), "kinds", len(hits), "hits", f"{len(out) / SR:.1f}s")
