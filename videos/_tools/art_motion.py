"""Turn a painted still into a living shot: depth parallax camera move, floating snow/embers/dust, light flicker.

usage: art_motion.py <jobs.json>    jobs = [{"img":, "out":, "dur": s, "look": "snow|ember|dust|none", "seed": n, "anim": clip.mp4, "kind": "act|loop"}]
With "anim" (a clip from animate.py) the painted picture itself moves; without it the still gets a depth parallax.
Runs in /home/user/img (torch, transformers, cv2). Depth: Depth-Anything-V2-Small (Apache-2.0), cached next to the still as .depth.png
"""
import json, math, os, subprocess, sys

import cv2, numpy as np

W, H, FPS = 1080, 1920, 30
cv2.setNumThreads(int(os.environ.get("THREADS", len(os.sched_getaffinity(0)))))
_pipe = None


def depth(path):
    f = os.path.splitext(path)[0] + ".depth.png"
    if not os.path.exists(f):
        global _pipe
        from transformers import pipeline
        from PIL import Image
        _pipe = _pipe or pipeline("depth-estimation", "depth-anything/Depth-Anything-V2-Small-hf", device="cpu")
        d = np.asarray(_pipe(Image.open(path).convert("RGB"))["predicted_depth"].squeeze(), np.float32)
        d = (d - np.percentile(d, 1)) / max(1e-6, np.percentile(d, 99) - np.percentile(d, 1))
        cv2.imwrite(f, (np.clip(d, 0, 1) * 255).astype(np.uint8))
    d = cv2.imread(f, 0).astype(np.float32) / 255
    d = cv2.resize(d, (W, H), interpolation=cv2.INTER_CUBIC)
    # grow the near things a little and soften, so the warp stretches background instead of tearing edges
    return cv2.GaussianBlur(cv2.dilate(d, np.ones((9, 9))), (0, 0), 14)


def sprites(look, rng):
    """[(x, y, vx, vy, radius, alpha, sway)]; two depths"""
    n = dict(snow=150, ember=55, dust=45, none=0)[look]
    out = []
    for i in range(n):
        near = rng.random() < .22
        if look == "snow":
            out.append((rng.random() * W, rng.random() * H, rng.uniform(-50, -15) * (2 if near else 1), rng.uniform(230, 330) if near else rng.uniform(70, 150),
                        rng.uniform(5, 10) if near else rng.uniform(1.5, 3.2), rng.uniform(.25, .4) if near else rng.uniform(.45, .85), rng.uniform(8, 26)))
        elif look == "ember":
            out.append((rng.random() * W, rng.random() * H, rng.uniform(-30, 50), -rng.uniform(120, 320), rng.uniform(1.5, 4), rng.uniform(.6, 1), rng.uniform(10, 40)))
        else:
            out.append((rng.random() * W, rng.random() * H, rng.uniform(-14, 14), rng.uniform(-14, 6), rng.uniform(1.2, 3), rng.uniform(.15, .4), rng.uniform(4, 14)))
    return out


def grade(f):
    """one muted sepia ink palette for the whole series: colours at 42 %, shadows and paper pulled to warm brown; fire, flares and aurora stay readable"""
    y = (f * np.array([.114, .587, .299], np.float32)).sum(-1, keepdims=True)
    return (y + (f - y) * .42) * np.array([.80, .96, 1.06], np.float32)


class Clip:
    """a generated clip as a function of time: drawn frames stretched over the shot, in-betweens by optical flow; "loop" repeats with a soft seam"""
    LOOP_FPS, SEAM = 14, 7

    def __init__(self, j):
        cap, self.fr = cv2.VideoCapture(j["anim"]), []
        while True:
            ok, f = cap.read()
            if not ok:
                break
            self.fr.append(f)
        self.loop, self.dur, self.pair = j.get("kind") == "loop", j["dur"], None
        self.flow = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        self.grid = np.stack(np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32)), -1)

    def between(self, p):
        i = min(int(p), len(self.fr) - 2)
        a = p - i
        if a < .04:
            return self.fr[i].astype(np.float32)
        if a > .96:
            return self.fr[i + 1].astype(np.float32)
        if self.pair is None or self.pair[0] != i:
            g = [cv2.resize(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY), (W // 3, H // 3), interpolation=cv2.INTER_AREA) for x in self.fr[i:i + 2]]
            self.pair = (i, *[cv2.resize(self.flow.calc(g[k], g[1 - k], None), (W, H)) * 3 for k in (0, 1)])
        A = cv2.remap(self.fr[i], self.grid - self.pair[1] * a, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        B = cv2.remap(self.fr[i + 1], self.grid - self.pair[2] * (1 - a), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        # a hard-ish hand-over keeps the ink lines single where the two warps disagree
        w = min(max((a - .5) * 2.2 + .5, 0), 1)
        return cv2.addWeighted(A, 1 - w, B, w, 0).astype(np.float32)

    def at(self, t):
        last = len(self.fr) - 1
        if not self.loop:
            return self.between(min(t / max(.1, self.dur - .1), 1) * last)
        span = last - self.SEAM
        p = t * self.LOOP_FPS % span
        f = self.between(p + self.SEAM) if p >= self.SEAM or t * self.LOOP_FPS < span else None
        if f is None:  # the tail of the last round melts into the head of the next one
            u = p / self.SEAM
            f = self.between(p + self.SEAM) * u + self.between(min(p + self.SEAM + span, last)) * (1 - u)
        return f


def shot(j):
    clip = Clip(j) if j.get("anim") else None
    if not clip:
        img = cv2.imread(j["img"])
        s = max(W / img.shape[1], H / img.shape[0])
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
        y0, x0 = (img.shape[0] - H) // 2, (img.shape[1] - W) // 2
        img = img[y0:y0 + H, x0:x0 + W]
        dm = depth(j["img"])
    rng = np.random.default_rng(j["seed"])
    n = math.ceil(j["dur"] * FPS)
    gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
    side = 1 if j["seed"] % 2 else -1
    zin = j["seed"] % 3 != 0  # two shots in three push in, the rest pull out
    parts = sprites(j["look"], rng)
    colour = dict(snow=(255, 246, 236), ember=(60, 150, 255), dust=(150, 190, 225), none=(0, 0, 0))[j["look"]]
    vy, vx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    vig = np.clip(1.08 - .42 * (vx ** 2 * .8 + vy ** 2 * .7), .35, 1)[..., None]
    noise = [rng.normal(0, 1.5, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    noise = [cv2.resize(x, (W, H))[..., None] for x in noise]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", "-movflags", "+faststart", j["out"]], stdin=subprocess.PIPE)
    flick = 0.0
    for k in range(n):
        t = k / FPS
        u = k / max(1, n - 1)
        if clip:  # the characters move by themselves: only a slow push of the camera
            z = 1.0 + .06 * (u if zin else 1 - u)
            f = cv2.warpAffine(clip.at(t), np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .45 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        z = 1.06 + .10 * (u if zin else 1 - u)
        px = side * (u - .5) * 62                     # pixels of travel between far and near
        py = math.sin(t * .9) * 5
        if not clip:
            mx = (gx - W / 2) / z + W / 2 + (dm - .45) * px
            my = (gy - H * .45) / z + H * .45 + (dm - .45) * (py - 26 * (u - .5))
            f = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        f = grade(f)
        flick = .82 * flick + .18 * rng.normal(0, .16)
        f *= vig * (1 + flick)
        layer = np.zeros((H, W), np.uint8)
        for x, y, sx, sy, r, a, sway in parts:
            xx = (x + sx * t + sway * math.sin(t * 1.3 + x)) % (W + 40) - 20
            yy = (y + sy * t) % (H + 40) - 20
            tw = a * (.6 + .4 * math.sin(t * 7 + y)) if j["look"] == "ember" else a
            cv2.circle(layer, (int(xx * 8), int(yy * 8)), int(r * 8), int(255 * tw), -1, cv2.LINE_AA, 3)
        if parts:
            layer = cv2.GaussianBlur(layer, (0, 0), 1.6 if j["look"] != "ember" else 1.2).astype(np.float32)[..., None] / 255
            f = f * (1 - layer) + np.array(colour, np.float32) * layer
        f += noise[k % 6]
        ff.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait():
        raise SystemExit(f"ffmpeg failed on {j['out']}")


for j in json.load(open(sys.argv[1])):
    if os.path.exists(j["out"]) and os.path.getmtime(j["out"]) > os.path.getmtime(j.get("anim") or j["img"]) and not os.environ.get("FORCE"):
        continue
    shot(j)
    print(os.path.basename(j["out"]), j["dur"], flush=True)
