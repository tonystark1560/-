"""Painted still -> moving shot: FastWan 2.2 TI2V 5B (Apache-2.0, 3 steps) on the CPU, then a line-art upscaler.

usage: animate.py <jobs.json>      {name: {"img":, "out": x.mp4, "p": prompt, "frames": 33, "w": 448, "h": 800, "seed": 1, "keep": 1.0, "back": false}}
Stages keep one big model in memory at a time: prompts (UMT5) -> clips (Wan) -> pixels (VAE + Real-ESRGAN animevideo). Finished files are skipped.
"""
import gc, json, os, subprocess, sys, time

import numpy as np, torch
from PIL import Image

W = os.environ.get("WAN", "/home/user/wan")
STEPS = [float(x) for x in os.environ.get("STEPS", "1000,757,522").split(",")]
DT = torch.bfloat16
torch.set_num_threads(int(os.environ.get("THREADS", 4)))
torch.set_grad_enabled(False)
J = {k: j for k, j in json.load(open(sys.argv[1])).items() if not os.path.exists(j["out"])}
tmp = lambda j, ext: os.path.splitext(j["out"])[0] + ext
log = lambda *a: print(time.strftime("%T"), *a, flush=True)


def prompts():
    todo = [j for j in J.values() if not os.path.exists(tmp(j, ".emb.pt")) and not os.path.exists(tmp(j, ".lat.pt"))]
    if not todo:
        return
    from transformers import AutoTokenizer, UMT5EncoderModel
    tok = AutoTokenizer.from_pretrained(f"{W}/tokenizer")
    enc = UMT5EncoderModel.from_pretrained(f"{W}/text_encoder", dtype=DT, low_cpu_mem_usage=True).eval()
    log("text encoder loaded")
    for j in todo:
        t = tok(j["p"], padding="max_length", max_length=512, truncation=True, return_tensors="pt")
        e = enc(t.input_ids, t.attention_mask).last_hidden_state
        n = int(t.attention_mask.sum())
        torch.save(e[:, :n].clone(), tmp(j, ".emb.pt"))
    log(len(todo), "prompts")
    del enc
    gc.collect()


def load_vae():
    from diffusers import AutoencoderKLWan
    vae = AutoencoderKLWan.from_pretrained(f"{W}/vae", torch_dtype=DT).eval()
    mean = torch.tensor(vae.config.latents_mean).view(1, -1, 1, 1, 1)
    std = torch.tensor(vae.config.latents_std).view(1, -1, 1, 1, 1)
    return vae, mean, std


def picture(j):
    im, w, h = Image.open(j["img"]).convert("RGB"), j["w"], j["h"]
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return torch.from_numpy(np.asarray(im.crop((x, y, x + w, y + h)))).permute(2, 0, 1)[None, :, None].float() / 127.5 - 1


def clips():
    todo = [(k, j) for k, j in J.items() if not os.path.exists(tmp(j, ".lat.pt"))]
    if not todo:
        return
    vae, mean, std = load_vae()
    cond = {k: ((vae.encode(picture(j).to(DT)).latent_dist.mode().float() - mean) / std) for k, j in todo}
    del vae
    gc.collect()
    log("pictures encoded")
    from diffusers import WanTransformer3DModel
    net = WanTransformer3DModel.from_pretrained(f"{W}/transformer", torch_dtype=DT, low_cpu_mem_usage=True).eval()
    log("video model loaded")
    for k, j in todo:
        T, lh, lw = (j["frames"] - 1) // 4 + 1, j["h"] // 16, j["w"] // 16
        g = torch.Generator().manual_seed(j.get("seed", 1))
        noise = lambda: torch.randn(1, 48, T, lh, lw, generator=g)
        m = torch.ones(1, 1, T, lh, lw)
        m[:, :, 0] = 0
        e = torch.load(tmp(j, ".emb.pt"))
        e = torch.cat([e, e.new_zeros(1, 512 - e.shape[1], e.shape[2])], 1)
        x, t0 = noise(), time.time()
        for i, t in enumerate(STEPS):
            inp = (1 - m) * cond[k] + m * x
            ts = (m[0, 0, :, ::2, ::2] * t).flatten()[None]
            v = net(hidden_states=inp.to(DT), timestep=ts, encoder_hidden_states=e.to(DT), return_dict=False)[0].float()
            x0 = inp - t / 1000 * v
            if i + 1 < len(STEPS):
                s = STEPS[i + 1] / 1000
                x = (1 - s) * x0 + s * noise()
            log(k, "step", i + 1, f"{time.time() - t0:.0f}s")
        torch.save(((1 - m) * cond[k] + m * x0).half(), tmp(j, ".lat.pt"))


def upscaler():
    """SRVGGNetCompact, realesr-animevideov3 weights: x4, made for drawn video"""
    from torch import nn
    sd = torch.load(f"{W}/w/realesr-animevideov3.pth", map_location="cpu")
    sd = sd.get("params", sd)
    n = 16
    body = [nn.Conv2d(3, 64, 3, 1, 1), nn.PReLU(64)] + [x for _ in range(n) for x in (nn.Conv2d(64, 64, 3, 1, 1), nn.PReLU(64))] + [nn.Conv2d(64, 48, 3, 1, 1)]
    net = nn.Sequential(*body)
    net.load_state_dict({k.replace("body.", ""): v for k, v in sd.items()})
    net = net.to(DT).to(memory_format=torch.channels_last).eval()
    shuffle = nn.PixelShuffle(4)
    return lambda x: shuffle(net(x.to(DT).to(memory_format=torch.channels_last)).float()) + nn.functional.interpolate(x, scale_factor=4, mode="nearest")


def tiny_decoder():
    """TAEHV decoder with the lightx2v lighttaew2_2_v2 weights (Apache-2.0): about 90x faster than the full VAE here; wants the un-normalised latents"""
    from safetensors.torch import load_file
    from torch import nn
    F = nn.functional
    sd = {k[8:]: v.to(DT).to(memory_format=torch.channels_last) if v.ndim == 4 else v.to(DT) for k, v in load_file(f"{W}/w/{os.environ.get('TAE', 'lighttaew2_2_v2')}.safetensors").items() if k.startswith("decoder.")}
    conv = lambda x, n: F.conv2d(x, sd[n + ".weight"], sd.get(n + ".bias"), padding=sd[n + ".weight"].shape[-1] // 2)

    def mem(x, n):
        y = torch.cat([x, torch.cat([torch.zeros_like(x[:1]), x[:-1]])], 1)
        return F.relu(conv(F.relu(conv(F.relu(conv(y, f"{n}.conv.0")), f"{n}.conv.2")), f"{n}.conv.4") + x)

    def decode(lat):
        """1,48,T,h,w -> 4T-3, 3, 16h, 16w in 0..1"""
        x = (torch.tanh(lat[0].permute(1, 0, 2, 3) / 3) * 3).to(DT).to(memory_format=torch.channels_last)
        x = F.relu(conv(x, "1"))
        for a in (3, 9, 15):
            for i in range(3):
                x = mem(x, a + i)
            x = F.interpolate(x.float(), scale_factor=2, mode="nearest").to(DT)
            g = conv(x, f"{a + 4}.conv")
            x = conv(g.reshape(-1, x.shape[1], *x.shape[2:]), str(a + 5))
        return F.pixel_shuffle(conv(F.relu(x), "22").float(), 2).clamp(0, 1)[3:]
    return decode


def recolour(vid, still):
    """the 3-step model lifts brightness and contrast after the first picture: one curve per channel brings the painter's colours back"""
    grid, out = torch.linspace(0, 1, 256), torch.empty_like(vid)
    q = torch.linspace(0, 1, 512)
    for c in range(3):
        a = torch.quantile(vid[5:10, c].flatten()[::7].float(), q)
        b = torch.quantile(still[c].flatten()[::2].float(), q)
        a = a + torch.arange(512) * 1e-6
        i = torch.searchsorted(a, grid).clamp(1, 511)
        lut = b[i - 1] + (b[i] - b[i - 1]) * ((grid - a[i - 1]) / (a[i] - a[i - 1])).clamp(0, 1)
        lut = nn_smooth(lut)
        x = vid[:, c] * 255
        lo = x.floor().long().clamp(0, 254)
        out[:, c] = lut[lo] + (lut[lo + 1] - lut[lo]) * (x - lo)
    return out.clamp(0, 1)


def nn_smooth(lut, k=9):
    p = torch.cat([lut[:1].expand(k // 2), lut, lut[-1:].expand(k // 2)])
    return p.unfold(0, k, 1).mean(-1)


def pixels():
    todo = [(k, j) for k, j in J.items() if os.path.exists(tmp(j, ".lat.pt"))]
    if not todo:
        return
    full = os.environ.get("VAE") == "full"
    if full:
        vae = load_vae()[0]
    else:
        tiny = tiny_decoder()
    cfg = json.load(open(f"{W}/vae/config.json"))
    mean, std = (torch.tensor(cfg[k]).view(1, -1, 1, 1, 1) for k in ("latents_mean", "latents_std"))
    up = upscaler()
    for k, j in todo:
        t0 = time.time()
        lat = torch.load(tmp(j, ".lat.pt")).float() * std + mean
        vid = ((vae.decode(lat.to(DT), return_dict=False)[0].float() + 1) / 2).clamp(0, 1)[0].permute(1, 0, 2, 3) if full else tiny(lat)
        vid = recolour(vid, (picture(j)[0, :, 0] + 1) / 2)[4:]  # the first 4 frames hold the jump from the still
        vid = vid[:round(len(vid) * j.get("keep", 1))]
        vid = vid.flip(0) if j.get("back") else vid
        log(k, "decoded", tuple(vid.shape), f"{time.time() - t0:.0f}s")
        ow, oh = j.get("ow", 1080), j.get("oh", 1920)
        ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{j['w'] * 4}x{j['h'] * 4}", "-r", "24", "-i", "-",
                               "-vf", f"scale={ow}:{oh}:force_original_aspect_ratio=increase:flags=lanczos,crop={ow}:{oh}", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
                               "-pix_fmt", "yuv420p", j["out"] + ".part.mp4"], stdin=subprocess.PIPE)
        for f in vid:
            ff.stdin.write((up(f[None])[0].clamp(0, 1) * 255).round().byte().permute(1, 2, 0).numpy().tobytes())
        ff.stdin.close()
        if ff.wait() == 0:
            os.replace(j["out"] + ".part.mp4", j["out"])
        log(k, "done", f"{time.time() - t0:.0f}s")


prompts()
clips()
pixels()
print("ANIMATED")
