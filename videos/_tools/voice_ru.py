"""Russian narration: XTTS-v2 (default, voice taken from a reference clip), Silero or Piper per line,
then one whisper (ru) pass over the joined lines, timings aligned onto the script words.

usage: voice_ru.py <project_dir> [length_scale]
env: TTS=xtts|silero|piper, RU_REF (reference wav), RU_SPEAKER, RU_TEMPO
     REDO="1,5" keeps the existing wavs except those lines (REDO="" keeps all), SEED for the redone ones
"""
import difflib, json, os, re, subprocess, sys, tempfile, wave

from num2words import num2words

prj = os.path.abspath(sys.argv[1])
ls = sys.argv[2] if len(sys.argv) > 2 else "0.85"
MODEL = "/home/user/-/videos/_tools/piper/ru_RU-dmitri-medium.onnx"
S = "/home/user/-/.claude/skills/faceless-explainer/scripts"
ENGINE = os.environ.get("TTS", "xtts")
SPEAKER = os.environ.get("RU_SPEAKER", "aidar")
TEMPO = os.environ.get("RU_TEMPO", "1.15")
SR, GAP = 24000, 0.8
if ENGINE == "xtts":
    import librosa, numpy as np, soundfile as sf, torch
    import TTS.tts.models.xtts as X
    from TTS.tts.configs.xtts_config import XttsConfig
    torch.set_num_threads(4)
    X.load_audio = lambda p, sr: torch.tensor(librosa.load(p, sr=sr)[0])[None]
    XM = "/home/user/xtts/model"
    cfg = XttsConfig()
    cfg.load_json(XM + "/config.json")
    xtts = X.Xtts.init_from_config(cfg)
    xtts.load_checkpoint(cfg, checkpoint_dir=XM, use_deepspeed=False)
    xtts.eval()
    LAT = xtts.get_conditioning_latents(audio_path=[os.environ["RU_REF"]], gpt_cond_len=16, gpt_cond_chunk_len=6, max_ref_length=16)
elif ENGINE == "silero":
    import torch, soundfile as sf
    torch.set_num_threads(4)
    silero = torch.package.PackageImporter("/home/user/-/videos/_tools/silero/v5_6_ru.pt").load_pickle("tts_models", "model")
os.chdir(prj)
lines = re.findall(r"## Line (\d+) .*?\n\n    (.+)", open("SCRIPT.md").read())
norm = lambda w: re.sub(r"[^а-яёa-z0-9]", "", w.lower()).replace("ё", "е")
vpath = lambda n: f"assets/voice/{n:02d}.wav"


def spoken(text):
    for a, b in (json.load(open("tts_map.json")).items() if os.path.exists("tts_map.json") else []):
        text = re.sub(rf"(?<![\w-]){re.escape(a)}(?![\w-])", b, text)
    return text


def tighten(x, sr, cap=.4):
    """shorten pauses inside a line to at most cap seconds"""
    iv = librosa.effects.split(x, top_db=32, frame_length=int(.032 * sr), hop_length=int(.008 * sr))
    keep, pos = [], 0
    for (_, e), (s, _) in zip(iv, iv[1:]):
        if s - e > cap * sr:
            keep += [x[pos:e + int(cap / 2 * sr)]]
            pos = s - int(cap / 2 * sr)
    return np.concatenate(keep + [x[pos:]])


def synth(n, text, seed=0):
    say, path = spoken(text), vpath(n)
    if ENGINE == "piper":
        subprocess.run(["python3", "-m", "piper", "-m", MODEL, "-f", path, "--length-scale", ls, "--sentence-silence", "0.2"],
                       input=say.encode(), check=True, capture_output=True)
        return
    raw = path + ".raw.wav"
    if ENGINE == "silero":
        sf.write(raw, silero.apply_tts(text=say, speaker=SPEAKER, sample_rate=48000, put_accent=True, put_yo=True).numpy(), 48000, subtype="PCM_16")
    else:
        torch.manual_seed(n * 100 + seed)
        say = re.sub(r"иткоин", "иткойн", say)
        x = np.asarray(xtts.inference(say, "ru", *LAT, temperature=.8, enable_text_splitting=len(say) > 170)["wav"], dtype=float)
        x = tighten(librosa.effects.trim(x, top_db=38)[0], SR)
        loud = np.sqrt((x[np.abs(x) > .01] ** 2).mean())
        x = np.concatenate([np.zeros(int(.05 * SR)), np.tanh(x * .16 / loud), np.zeros(int(.12 * SR))])
        sf.write(raw, x, SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-af", f"atempo={TEMPO}", "-ar", "48000", path], check=True)
    os.remove(raw)


def length(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()


def canon(t):
    """spoken form of a script or whisper text, for comparing the two"""
    t = re.sub(r"(?<=\d)[ .,](?=\d{3})", "", spoken(t).lower())
    t = re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="ru"), t)
    for a, b in (("api", "эй-пи-ай"), ("bnb", "би-эн-би"), ("cz", "си-зи"), ("binance", "бинанс"), ("safu", "сэйфу"), ("chain", "чейн")):
        t = t.replace(a, b)
    return re.sub(r"битк[а-я]{1,3}н", "биткоин", re.sub(r"(.)\1", r"\1", norm(t)))


def transcribe(part):
    """one whisper pass over the given lines joined with silence -> {n: words timed from the line start}"""
    d, args, flt = tempfile.mkdtemp(), [], ""
    for k, (n, _) in enumerate(part):
        args += ["-i", vpath(n)]
        flt += f"[{k}]aresample=16000,apad=pad_dur={GAP}[a{k}];"
    flt += "".join(f"[a{k}]" for k in range(len(part))) + f"concat=n={len(part)}:v=0:a=1"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", flt, "-ac", "1", f"{d}/all.wav"], check=True)
    subprocess.run(["npx", "hyperframes", "transcribe", f"{d}/all.wav", "--model", "small", "--language", "ru", "--dir", d], capture_output=True, timeout=900)
    tw = json.load(open(f"{d}/transcript.json"))
    t0, t = {}, 0
    for n, _ in part:
        t0[n] = (t, length(vpath(n)))
        t += t0[n][1] + GAP
    # whisper blurs word times around the gaps, so words go to a line by text first, by time only when unmatched
    own = [(n, norm(w)) for n, text in part for w in text.split()]
    line = [None] * len(tw)
    for blk in difflib.SequenceMatcher(None, [w for _, w in own], [norm(w["text"]) for w in tw], autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            line[blk.b + k] = own[blk.a + k][0]
    order = [n for n, _ in part]
    for i, w in enumerate(tw):
        if line[i] is None:
            lo = next((line[k] for k in range(i - 1, -1, -1) if line[k]), order[0])
            hi = next((line[k] for k in range(i + 1, len(tw)) if line[k]), order[-1])
            mid = (w["start"] + w["end"]) / 2
            line[i] = min((n for n in order if lo <= n <= hi), key=lambda n: max(t0[n][0] - mid, mid - t0[n][0] - t0[n][1]), default=lo)
    out = {n: [] for n in order}
    for i, w in enumerate(tw):
        a, L = t0[line[i]]
        s = min(max(0, w["start"] - a), L - .1)
        out[line[i]].append(dict(w, start=s, end=min(L, max(s + .05, w["end"] - a))))
    return out


def score(text, tw):
    """0..1; the line ending counts for half, that is where takes break"""
    a, b = canon(text), canon(" ".join(w["text"] for w in tw))
    sim = lambda x, y: difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
    return (sim(a, b) + sim(a[-14:], b[-14:])) / 2


lines = [(int(n), t) for n, t in lines]
redo = os.environ.get("REDO")
for n, text in lines:
    if redo is None or str(n) in redo.split(","):
        synth(n, text, int(os.environ.get("SEED", 0)))
    elif ENGINE == "xtts":
        x, r = sf.read(vpath(n))
        sf.write(vpath(n), tighten(x, r), r, subtype="PCM_16")
heard = transcribe(lines)
if ENGINE == "xtts":
    # a sampled voice can slur or drop a word: redo the badly heard lines, keep the best take
    for seed in (1, 2, 3, 4):
        bad = [(n, t) for n, t in lines if score(t, heard[n]) < .92]
        if not bad:
            break
        print("retake", [(n, round(score(t, heard[n]), 2)) for n, t in bad], flush=True)
        for n, t in bad:
            os.replace(vpath(n), vpath(n) + ".old")
            synth(n, t, seed)
        new = transcribe(bad)
        for n, t in bad:
            if score(t, new[n]) > score(t, heard[n]):
                heard[n] = new[n]
                os.remove(vpath(n) + ".old")
            else:
                os.replace(vpath(n) + ".old", vpath(n))
voices = []
for n, text in lines:
    path, tw = vpath(n), heard[n]
    dur = length(path)
    sw = text.split()
    a, b = [norm(w) for w in sw], [norm(w["text"]) for w in tw]
    st = [None] * len(sw)
    en = [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            st[blk.a + k], en[blk.a + k] = tw[blk.b + k]["start"], tw[blk.b + k]["end"]
    # interpolate unmatched words between their matched neighbours (by character length)
    i = 0
    while i < len(sw):
        if st[i] is not None:
            i += 1
            continue
        j = i
        while j < len(sw) and st[j] is None:
            j += 1
        t0 = en[i - 1] if i > 0 else (tw[0]["start"] if tw else 0.05)
        t1 = st[j] if j < len(sw) else (tw[-1]["end"] if tw else dur - 0.1)
        if t1 <= t0:
            t1 = t0 + 0.25 * (j - i)
        tot = sum(len(sw[k]) for k in range(i, j))
        c = t0
        for k in range(i, j):
            st[k] = c
            c += (t1 - t0) * len(sw[k]) / tot
            en[k] = c
        i = j
    words = [{"id": f"w{k}", "text": sw[k], "start": round(st[k], 3), "end": round(max(en[k], st[k] + .05), 3)} for k in range(len(sw))]
    voices.append({"frame": n, "path": path, "duration_s": round(dur, 3), "words": words})
    print(n, f"{dur:.2f}s", f"matched {sum(1 for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() for _ in range(x.size))}/{len(sw)}", " ".join(b), flush=True)
json.dump({"bgm": None, "bgm_pending": False, "voices": voices, "sfx": []}, open("audio_meta.json", "w"), indent=1, ensure_ascii=False)
subprocess.run(["node", f"{S}/audio.mjs", "sync-durations", "--audio-meta", "./audio_meta.json", "--storyboard", "./STORYBOARD.md"], check=True)
s = open("STORYBOARD.md").read()
s = re.sub(r"- duration: ([\d.]+)s", lambda m: f"- duration: {float(m.group(1)) + 0.45:.3f}s", s)
open("STORYBOARD.md", "w").write(s)
print("VOICE_DONE", sum(v["duration_s"] for v in voices))
