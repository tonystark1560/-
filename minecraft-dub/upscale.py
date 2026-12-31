"""Нейросетевое увеличение кадров (Real-ESRGAN, компактная модель realesr-animevideov3).

Модель хорошо подходит для Minecraft: чёткие пиксели, ровные края, без «мыла».
Веса: https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth
"""
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

MODEL_URL = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-animevideov3.pth"
MODEL_PATH = Path(os.environ.get("ESRGAN_MODEL", Path.home() / ".cache" / "realesr-animevideov3.pth"))


class SRVGGNetCompact(nn.Module):
    def __init__(self, num_feat=64, num_conv=16, upscale=4):
        super().__init__()
        self.upscale = upscale
        body = [nn.Conv2d(3, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
        for _ in range(num_conv):
            body += [nn.Conv2d(num_feat, num_feat, 3, 1, 1), nn.PReLU(num_parameters=num_feat)]
        body.append(nn.Conv2d(num_feat, 3 * upscale * upscale, 3, 1, 1))
        self.body = nn.ModuleList(body)
        self.upsampler = nn.PixelShuffle(upscale)

    def forward(self, x):
        out = x
        for layer in self.body:
            out = layer(out)
        return self.upsampler(out) + F.interpolate(x, scale_factor=self.upscale, mode="nearest")


def load_model():
    if not MODEL_PATH.exists():
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["curl", "-sSfL", "-o", str(MODEL_PATH), MODEL_URL], check=True)
    m = SRVGGNetCompact()
    sd = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
    m.load_state_dict(sd.get("params", sd))
    m.eval()
    torch.set_num_threads(os.cpu_count() or 4)
    return m


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height,r_frame_rate,nb_frames", "-of", "csv=p=0", str(video)],
                         check=True, capture_output=True, text=True).stdout.strip().split(",")
    w, h, fps = int(out[0]), int(out[1]), out[2]
    return w, h, fps


def upscale_video(src, dst, vf_before="", out_w=None, out_h=None, batch=4):
    """Пропускает кадры src через модель x4 и пишет dst (без звука).

    vf_before — ffmpeg-фильтры до нейросети (например, обрезка), чтобы не тратить время
    на области, которые всё равно уйдут в размытый фон.
    """
    model = load_model()
    # размер после vf_before узнаём, прогнав один кадр
    probe_cmd = ["ffmpeg", "-v", "error", "-i", str(src), "-frames:v", "1"]
    if vf_before:
        probe_cmd += ["-vf", vf_before]
    first = subprocess.run(probe_cmd + ["-f", "image2pipe", "-vcodec", "ppm", "-"],
                           check=True, capture_output=True).stdout
    hdr = first.split(b"\n", 3)
    w, h = map(int, hdr[1].split())
    _, _, fps = probe(src)

    dec = ["ffmpeg", "-v", "error", "-i", str(src)]
    if vf_before:
        dec += ["-vf", vf_before]
    dec += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    ow, oh = (out_w or w * 4), (out_h or h * 4)
    enc = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w * 4}x{h * 4}",
           "-r", fps, "-i", "-", "-vf", f"scale={ow}:{oh}:flags=lanczos",
           "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", str(dst)]
    pd = subprocess.Popen(dec, stdout=subprocess.PIPE)
    pe = subprocess.Popen(enc, stdin=subprocess.PIPE)
    size = w * h * 3
    n, t0 = 0, time.time()
    with torch.inference_mode():
        while True:
            frames = []
            for _ in range(batch):
                buf = pd.stdout.read(size)
                if len(buf) < size:
                    break
                frames.append(np.frombuffer(buf, np.uint8).reshape(h, w, 3))
            if not frames:
                break
            x = torch.from_numpy(np.stack(frames)).permute(0, 3, 1, 2).float() / 255
            y = model(x).clamp(0, 1).mul(255).round().byte().permute(0, 2, 3, 1).numpy()
            pe.stdin.write(y.tobytes())
            n += len(frames)
            if n % 60 < batch:
                print(f"    кадр {n}, {n / (time.time() - t0):.2f} к/с", flush=True)
    pe.stdin.close()
    pe.wait()
    pd.wait()
    return dst


if __name__ == "__main__":
    upscale_video(sys.argv[1], sys.argv[2])
