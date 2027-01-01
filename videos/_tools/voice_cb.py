"""Narration with Chatterbox (MIT), voice taken from a reference clip.

usage: voice_cb.py <project_dir> en|ru     (setup_cb.sh once)
RU: the multilingual model reads stress.json (stress_ru.py); a line may start with "@0.9 " to set EXAG for that line only.
EN: Chatterbox Turbo acts acting.json (acting_en.py) phrase by phrase: each has a mood, several takes are recorded at once
    and the one that is clean, closest to the mood's pitch, liveliest and truest to the voice is kept.
env: TAKES, SEED, THREADS, REDO="1,5" keeps the existing wavs except those lines; RU also REF, EXAG, CFG
"""
import ctypes, difflib, json, os, re, subprocess, sys, wave

import librosa, numpy as np, onnx_asr, parselmouth, soundfile as sf, torch
from huggingface_hub import snapshot_download

prj, LANG = os.path.abspath(sys.argv[1]), sys.argv[2]
S = "/home/user/-/.claude/skills/faceless-explainer/scripts"
RU = LANG == "ru"
REF = os.environ.get("REF", "/home/user/f5/ref24.wav")
EXAG, CFG = float(os.environ.get("EXAG", ".55")), float(os.environ.get("CFG", ".45"))
TEMPO = os.environ.get("TEMPO", "1.08")  # English: the acted reading is slower than the channel's pace
TAKES = int(os.environ.get("TAKES", 2 if RU else 5))
torch.set_num_threads(int(os.environ.get("THREADS", 2)))  # leaves cores for a render running alongside
torch.set_grad_enabled(False)
if RU:
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS as Model
    files = ["ve.pt", "t3_mtl23ls_v2.safetensors", "s3gen.pt", "grapheme_mtl_merged_expanded_v1.json", "conds.pt", "Cangjie5_TC.json"]
    tts = Model.from_local(snapshot_download("ResembleAI/chatterbox", allow_patterns=files), "cpu")
    tts.t3.to(torch.bfloat16)

    def bf16(f):
        def run(*a, **k):
            with torch.autocast("cpu", torch.bfloat16):
                r = f(*a, **k)
            return r.float() if torch.is_tensor(r) and r.is_floating_point() else r
        return run

    tts.t3.inference = bf16(tts.t3.inference)
    est = tts.s3gen.flow.decoder.estimator
    est.forward = bf16(est.forward)
else:
    from voice_turbo import Turbo
    tts = None if os.environ.get("REDO") == "none" else Turbo()  # "none": only listen again, after the wavs were changed by hand
asr = onnx_asr.load_model("gigaam-v3-ctc" if RU else "nemo-parakeet-tdt-0.6b-v2", quantization=None if RU else "int8").with_timestamps()

os.chdir(prj)
os.makedirs("assets/voice", exist_ok=True)
lines = [(int(n), t) for n, t in re.findall(r"## Line (\d+) .*?\n\n    (.+)", open("SCRIPT.md").read())]
said, exag = {}, {}
for n, t in json.load(open("stress.json" if RU else "acting.json")).items():
    m = re.match(r"@([\d.]+) (.*)", t)
    exag[int(n)], said[int(n)] = (float(m[1]), m[2]) if m else (EXAG, t)
acting, NOISE = {}, {"ha", "haha", "hahaha", "heh", "hm", "hmm", "hmph", "huh", "ah", "oh", "uh", "ugh", "um"}
if not RU:
    from voice_turbo import phrases
    acting = {n: phrases(t) for n, t in said.items()}
    said = {n: " ".join(p["text"] for p in ps) for n, ps in acting.items()}
norm = lambda w: re.sub(r"[^а-яa-z0-9]", "", w.lower().replace("ё", "е"))
accent = lambda t: re.sub(r"\+(.)", lambda m: m[1] if m[1] in "ёЁ" else m[1] + "\u0301", t)
vpath = lambda n: f"assets/voice/{n:02d}.wav"


def tighten(x, sr, cap=.45):
    """shorten pauses inside a line to at most cap seconds"""
    iv = librosa.effects.split(x, top_db=32, frame_length=int(.032 * sr), hop_length=int(.008 * sr))
    keep, pos = [], 0
    for (_, e), (s, _) in zip(iv, iv[1:]):
        if s - e > cap * sr:
            keep += [x[pos:e + int(cap / 2 * sr)]]
            pos = s - int(cap / 2 * sr)
    return np.concatenate(keep + [x[pos:]])


def perform(n, seed):
    """every phrase of an English line in its own mood, joined with the written pauses"""
    out = []
    for i, p in enumerate(acting[n]):
        best = None
        for batch in range(3):
            for x in tts.takes(p, TAKES, n * 1000 + i * 10 + seed * 100 + batch):
                y = librosa.resample(x, orig_sr=tts.sr, target_sr=16000)
                tw = hear(y)
                bad = len(garbled(p["text"], tw))
                score = tts.score(x, p) - 4 * bad - 1.2 * (len(garbled(p["text"], tw, 1)) - bad)  # "weaning" for "leaning" is let through, not liked
                if best is None or score > best[0]:
                    best = (score, bad, x)
            ctypes.CDLL("libc.so.6").malloc_trim(0)  # two of these run side by side in 15 GB
            if best[1] == 0:
                break
        out += [tts.level(tighten(best[2], tts.sr, .3), p), np.zeros(int(p["pause"] * tts.sr))]
    x = np.concatenate([np.zeros(int(.05 * tts.sr))] + out[:-1] + [np.zeros(int(.12 * tts.sr))])
    x = np.where(np.abs(x) > .8, np.sign(x) * (.8 + .17 * np.tanh((np.abs(x) - .8) / .17)), x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(tts.sr), "-ac", "1", "-i", "-", "-af", f"atempo={TEMPO}", "-ar", "48000", "-c:a", "pcm_s16le", vpath(n)],
                   input=x.astype(np.float32).tobytes(), check=True)


def synth(n, seed):
    if not RU:
        return perform(n, seed)
    torch.manual_seed(n * 100 + seed)
    x = tts.generate(accent(said[n]), "ru", audio_prompt_path=REF, exaggeration=exag[n], cfg_weight=CFG).squeeze().numpy().astype(float)
    sr = tts.sr
    x = tighten(librosa.effects.trim(x, top_db=38)[0], sr)
    loud = np.sqrt((x[np.abs(x) > .01] ** 2).mean())
    x = np.concatenate([np.zeros(int(.05 * sr)), x * min(.14 / loud, .95 / np.abs(x).max()), np.zeros(int(.12 * sr))])
    sf.write(vpath(n), librosa.resample(x, orig_sr=sr, target_sr=48000), 48000, subtype="PCM_16")


def hear(x):
    """[{text, start, end}] as heard in 16 kHz sound"""
    r, out = asr.recognize(x.astype(np.float32), sample_rate=16000), []
    for tok, t in zip(r.tokens, map(float, r.timestamps)):
        if tok.startswith(" ") or not out:
            out.append({"text": "", "start": None, "end": 0})
        if tok.strip():
            w = out[-1]
            w["text"] += tok.strip()
            w["start"] = max(0, t - .04) if w["start"] is None else w["start"]
            w["end"] = min(len(x) / 16000, t + .1)
    return [w for w in out if norm(w["text"])]


def listen(n):
    return hear(librosa.load(vpath(n), sr=16000)[0])


def spell(t, text):
    """the English recogniser writes numbers as digits: 1:42, 18th, 2019, $40 million; picks the reading the text has"""
    from num2words import num2words as w
    want = norm(text)

    def read(m):
        a, b = m[1].replace(",", ""), m[2]
        two = lambda x, y: w(int(x)) + (" o " if y[0] == "0" else " ") + w(int(y))
        ways = [w(int(a), to="ordinal")] if m[3] else []
        if b or (len(a) in (3, 4) and a[-2:] != "00"):
            ways.append(two(a, b) if b else two(a[:-2], a[-2:]))
        ways += [w(int(a)), " ".join(w(int(c)) for c in a)]
        ways += [x.replace(" and ", " ") for x in ways]
        ways += [x[4:] for x in ways if x.startswith("one ")]  # a hundred million
        return " " + next((x for x in ways if norm(x) in want), ways[0]) + " "

    t = re.sub(r"\$([\d,.]+) (million|billion)", r"\1 \2 dollars", t).replace("%", " percent")
    return re.sub(r"(\d[\d,]*)(?:[.:](\d\d)\b)?(st|nd|rd|th)?", read, t)


def garbled(text, tw, near=.93 if RU else .6):
    """words of the text that were not heard as written; near misses of the recogniser are let through"""
    a = [w for w in map(norm, text.split()) if w]
    b = [w for w in map(norm, (" ".join(w["text"] for w in tw) if RU else spell(" ".join(w["text"] for w in tw), text)).split()) if w]
    a, b = ([re.sub("^б[эе]р+$", "бэр", w) for w in x] for x in (a, b))  # the dog's name, spelled the recogniser's way
    if difflib.SequenceMatcher(None, "".join(a), "".join(b), autojunk=False).ratio() > .995:
        return []
    bad = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        x, y = "".join(a[i:j]), "".join(b[k:m])
        if op == "equal" or {x, y} == {"щас", "сейчас"} or (op == "insert" and (len(y) < 3 or y in NOISE)) or (op == "delete" and len(x) < 2):
            continue
        if x != y and difflib.SequenceMatcher(None, x, y, autojunk=False).ratio() < near:
            bad += a[i:j] or b[k:m]
    return bad


def liveliness(n):
    """pitch spread of the line in semitones; a flat read is under 4"""
    x, sr = sf.read(vpath(n))
    f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350).selected_array["frequency"]
    st = 12 * np.log2(f[f > 0] / np.median(f[f > 0]))
    return float(st[np.abs(st) < 14].std())


redo, heard = os.environ.get("REDO"), {}
for n, _ in lines:
    if redo is None or str(n) in redo.split(","):
        # clean words first, then the liveliest take
        best, seed0 = None, int(os.environ.get("SEED", 0))
        for seed in range(seed0, seed0 + (TAKES + 4 if RU else 3)):
            synth(n, seed)
            tw = listen(n)
            rank = (-len(garbled(said[n], tw)), min(liveliness(n), 6.5))
            if best is None or rank > best[0]:
                best = (rank, tw, open(vpath(n), "rb").read())
            if best[0][0] == 0 and (not RU or best[0][1] >= 4.3 or seed >= seed0 + TAKES - 1):
                break
        heard[n] = best[1]
        open(vpath(n), "wb").write(best[2])
    else:
        heard[n] = listen(n)
    print(n, "bad", garbled(said[n], heard[n]), "live", round(liveliness(n), 1), " ".join(w["text"] for w in heard[n]), flush=True)

voices = []
for n, text in lines:
    tw = heard[n]
    with wave.open(vpath(n)) as w:
        dur = w.getnframes() / w.getframerate()
    sw = text.split()
    a, b = [norm(w) for w in sw], [norm(w["text"]) for w in tw]
    st, en = [None] * len(sw), [None] * len(sw)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            st[blk.a + k], en[blk.a + k] = tw[blk.b + k]["start"], tw[blk.b + k]["end"]
    i = 0
    while i < len(sw):  # unmatched words share the gap between their matched neighbours by length
        if st[i] is not None:
            i += 1
            continue
        j = i
        while j < len(sw) and st[j] is None:
            j += 1
        t0 = en[i - 1] if i > 0 else (tw[0]["start"] if tw else .05)
        t1 = st[j] if j < len(sw) else (tw[-1]["end"] if tw else dur - .1)
        t1 = t1 if t1 > t0 else t0 + .25 * (j - i)
        tot, c = sum(len(sw[k]) for k in range(i, j)), t0
        for k in range(i, j):
            st[k] = c
            c += (t1 - t0) * len(sw[k]) / tot
            en[k] = c
        i = j
    words = [{"id": f"w{k}", "text": sw[k], "start": round(st[k], 3), "end": round(max(en[k], st[k] + .05), 3)} for k in range(len(sw))]
    voices.append({"frame": n, "path": vpath(n), "duration_s": round(dur, 3), "words": words})
json.dump({"bgm": None, "bgm_pending": False, "voices": voices, "sfx": []}, open("audio_meta.json", "w"), indent=1, ensure_ascii=False)
subprocess.run(["node", f"{S}/audio.mjs", "sync-durations", "--audio-meta", "./audio_meta.json", "--storyboard", "./STORYBOARD.md"], check=True)
s = open("STORYBOARD.md").read()
s = re.sub(r"- duration: ([\d.]+)s", lambda m: f"- duration: {float(m.group(1)) + 0.45:.3f}s", s)
open("STORYBOARD.md", "w").write(s)
print("VOICE_DONE", sum(v["duration_s"] for v in voices))
