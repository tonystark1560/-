"""Russian narration: ESpeech (F5-TTS, Apache-2.0) in the voice of a reference clip, stresses from stress.json,
word timings from GigaAM ctc aligned onto the script words.

usage: voice_ru.py <project_dir>   (run setup_f5.sh once, stress_ru.py after every script change)
env: RU_REF (reference wav, under 12 s), RU_REF_TEXT (its text with + stresses), RU_SPEED, NFE, CFG, TAKES
     PITCH="1.1,1": stretch the pitch swings; off by default, resynthesis sounds robotic
     REDO="1,5" keeps the existing wavs except those lines, SEED for the redone ones
"""
import difflib, json, os, re, subprocess, sys, wave

import librosa, numpy as np, onnx_asr, parselmouth, parselmouth.praat, soundfile as sf, torch
from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder
from f5_tts.model import DiT

prj = os.path.abspath(sys.argv[1])
S = "/home/user/-/.claude/skills/faceless-explainer/scripts"
F5 = "/home/user/f5"
REF, REF_TEXT = os.environ["RU_REF"], os.environ["RU_REF_TEXT"].strip() + " "
SPEED, NFE = float(os.environ.get("RU_SPEED", "1.08")), int(os.environ.get("NFE", 32))
CFG, TAKES = float(os.environ.get("CFG", "2")), int(os.environ.get("TAKES", 2))
SWING, RAISE = map(float, os.environ.get("PITCH", "1,1").split(","))
SR = 24000
torch.set_num_threads(4)
torch.set_grad_enabled(False)
vocoder = load_vocoder(is_local=True, local_path=F5 + "/vocos", device="cpu")
tts = load_model(DiT, dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4), F5 + "/model/espeech.pt",
                 vocab_file=F5 + "/model/vocab.txt", device="cpu")
forward = tts.transformer.forward


def fast(*a, **k):
    with torch.autocast("cpu", dtype=torch.bfloat16):
        return forward(*a, **k).float()


tts.transformer.forward = fast
asr = onnx_asr.load_model("gigaam-v3-ctc").with_timestamps()
os.chdir(prj)
lines = [(int(n), t) for n, t in re.findall(r"## Line (\d+) .*?\n\n    (.+)", open("SCRIPT.md").read())]
stress, speed = {}, {}
for n, t in json.load(open("stress.json")).items():
    m = re.match(r"@([\d.]+) (.*)", t)
    speed[int(n)], stress[int(n)] = (float(m[1]), m[2]) if m else (SPEED, t)
norm = lambda w: re.sub(r"[^а-яёa-z0-9]", "", w.lower()).replace("ё", "е")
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


def act(x, sr):
    """push the pitch swings around the speaker's median, so the read plays rather than reports"""
    call = parselmouth.praat.call
    m = call(parselmouth.Sound(x, sr), "To Manipulation", .01, 65, 350)
    tier = call(m, "Extract pitch tier")
    mid = float(np.median([call(tier, "Get value at index", i + 1) for i in range(call(tier, "Get number of points"))]))
    call(tier, "Formula", f"{mid * RAISE}*(self/{mid})^{SWING}")
    call([tier, m], "Replace pitch tier")
    return call(m, "Get resynthesis (overlap-add)").values[0]


def synth(n, seed=0):
    torch.manual_seed(n * 100 + seed)
    x, sr, _ = infer_process(REF, REF_TEXT, stress[n], tts, vocoder, nfe_step=NFE, cfg_strength=CFG, speed=speed[n], device="cpu")
    x = tighten(librosa.effects.trim(np.asarray(x, dtype=float), top_db=38)[0], sr)
    if (SWING, RAISE) != (1, 1):
        x = act(x, sr)
    loud = np.sqrt((x[np.abs(x) > .01] ** 2).mean())
    x = np.concatenate([np.zeros(int(.05 * sr)), x * min(.14 / loud, .95 / np.abs(x).max()), np.zeros(int(.12 * sr))])
    sf.write(vpath(n), librosa.resample(x, orig_sr=sr, target_sr=48000), 48000, subtype="PCM_16")


def listen(n):
    """[{text, start, end}] as heard in the line"""
    x = librosa.load(vpath(n), sr=16000)[0]
    sf.write("/tmp/line.wav", x, 16000)
    r, out = asr.recognize("/tmp/line.wav"), []
    for tok, t in zip(r.tokens, map(float, r.timestamps)):
        if tok == " " or not out:
            out.append({"text": "", "start": None, "end": 0})
        if tok != " ":
            w = out[-1]
            w["text"] += tok
            w["start"] = max(0, t - .04) if w["start"] is None else w["start"]
            w["end"] = min(len(x) / 16000, t + .1)
    return [w for w in out if w["text"]]


def score(n, tw):
    """0..1 against the stressed text; the line ending counts for half, that is where takes break"""
    a, b = norm(stress[n]), norm("".join(w["text"] for w in tw))
    sim = lambda x, y: difflib.SequenceMatcher(None, x, y, autojunk=False).ratio()
    return (sim(a, b) + sim(a[-14:], b[-14:])) / 2


def liveliness(n):
    """pitch spread of the line in semitones; a flat read is under 4"""
    x, sr = sf.read(vpath(n))
    f = parselmouth.Sound(x, sr).to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=350).selected_array["frequency"]
    st = 12 * np.log2(f[f > 0] / np.median(f[f > 0]))
    return float(st[np.abs(st) < 14].std())


redo, heard = os.environ.get("REDO"), {}
for n, _ in lines:
    if redo is None or str(n) in redo.split(","):
        # keep the liveliest of the takes that say every word
        best, seed0 = None, int(os.environ.get("SEED", 0))
        for seed in range(seed0, seed0 + TAKES + 2):
            synth(n, seed)
            tw = listen(n)
            sc, lv = score(n, tw), liveliness(n)
            rank = (sc >= .96, min(lv, 7) if sc >= .96 else sc)
            if best is None or rank > best[0]:
                best = (rank, tw, open(vpath(n), "rb").read())
            if best[0][0] and (best[0][1] >= 4.2 or seed >= seed0 + TAKES - 1):
                break
        heard[n] = best[1]
        open(vpath(n), "wb").write(best[2])
    else:
        heard[n] = listen(n)
    print(n, "score", round(score(n, heard[n]), 2), "live", round(liveliness(n), 1), " ".join(w["text"] for w in heard[n]), flush=True)
voices = []
for n, text in lines:
    path, tw = vpath(n), heard[n]
    with wave.open(path) as w:
        dur = w.getnframes() / w.getframerate()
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
