"""Chatterbox Turbo (MIT) as an actor: one voice, many moods. Used by voice_cb.py for the English narration."""
import os, re

import librosa, numpy as np, parselmouth, torch
from chatterbox.models.s3gen.const import S3GEN_SIL
from chatterbox.models.t3.modules.cond_enc import T3Cond
from chatterbox.tts_turbo import ChatterboxTurboTTS, Conditionals, punc_norm
from transformers.cache_utils import DynamicLayer
from transformers.pytorch_utils import Conv1D
from transformers import LogitsProcessorList, RepetitionPenaltyLogitsProcessor, TemperatureLogitsWarper, TopKLogitsWarper, TopPLogitsWarper

MODEL = os.environ.get("TURBO", "/home/user/cbt")  # setup_cb.sh
REFS = os.path.dirname(os.path.abspath(__file__)) + "/voice/en_%s.wav"  # the narrator's own lines: tense, excited
# mood: (tag the model knows, which lines to imitate, wanted pitch in semitones from the narrator's middle, loudness in dB)
# measured: "surprised" and "happy" after excited lines reach +3..+6 and swing the widest, "angry" comes out low and flat
MOODS = {
    "calm": ("[narration]", "dark", 0, -1), "low": ("[whispering]", "dark", -4, -3), "sad": ("[dramatic]", "dark", -3, -2),
    "drama": ("[dramatic]", "dark", 0, 0), "fear": ("[fear]", "hot", 3, .5), "proud": ("[dramatic]", "hot", 2, .5),
    "sly": ("[sarcastic]", "hot", 2, -.5), "happy": ("[happy]", "hot", 5, 1), "hot": ("[surprised]", "hot", 5, 1.5), "shout": ("[surprised]", "hot", 7, 2.5),
}
PAUSE = .85  # written pauses are this much shorter


def phrases(line):
    """"mood+sound: words ~pause | ..." → [{mood, sound, text, pause}]"""
    out = []
    for part in line.split(" | "):
        mood, sound, text, pause = re.fullmatch(r"([a-z]+)(?:\+([a-z]+))?: (.+?)(?: ~([\d.]+))?", part).groups()
        out.append({"mood": mood, "sound": sound, "text": text, "pause": PAUSE * float(pause or .12)})
    return out


def remember(self, k, v, *a, **kw):
    """the model's memory in one preallocated block: the stock version copies all of it at every step"""
    if not self.is_initialized:
        self.lazy_initialization(k, v)
        self.n, z = 0, k.shape
        self.kb, self.vb = (k.new_empty(z[0], z[1], z[2] + 900, z[3]) for _ in range(2))
    m = self.n + k.shape[2]
    self.kb[:, :, self.n:m], self.vb[:, :, self.n:m], self.n = k, v, m
    self.keys, self.values = self.kb[:, :, :m], self.vb[:, :, :m]
    return self.keys, self.values


def faster(gpt):
    """same network, half the time on a CPU: plain linear layers in bfloat16"""
    DynamicLayer.update = remember
    for name, c in list(gpt.named_modules()):
        if isinstance(c, Conv1D):
            lin = torch.nn.Linear(*c.weight.shape)
            lin.weight, lin.bias = (torch.nn.Parameter(w, requires_grad=False) for w in (c.weight.T.contiguous(), c.bias))
            parent, _, key = name.rpartition(".")
            setattr(gpt.get_submodule(parent), key, lin)
    gpt.to(torch.bfloat16)


class Turbo:
    def __init__(self):
        self.m = m = ChatterboxTurboTTS.from_local(MODEL, "cpu")
        m.DEC_COND_LEN = 5 * m.sr  # seconds of the reference that colour the sound: 5 keep the voice as well as 10, and are faster
        self.sr, loud = m.sr, m.norm_loudness
        faster(m.t3.tfmr)
        m.norm_loudness = lambda w, sr, *a: loud(w, sr, *a).astype(np.float32)
        conds = {}
        for name in ("hot", "dark"):
            m.prepare_conditionals(REFS % name)
            conds[name] = m.conds
        self.gen, voice = conds["dark"].gen, conds["dark"].t3.speaker_emb  # one voice for every mood, only the delivery differs
        self.cond = {k: T3Cond(speaker_emb=voice, cond_prompt_speech_tokens=c.t3.cond_prompt_speech_tokens, emotion_adv=c.t3.emotion_adv) for k, c in conds.items()}
        ref = librosa.load(REFS % "dark", sr=self.sr)[0]
        self.me, self.mid = self.print_of(ref), np.median(self.pitch(ref))

    def print_of(self, x):
        e = self.m.ve.embeds_from_wavs([librosa.resample(x.astype(np.float32), orig_sr=self.sr, target_sr=16000)], sample_rate=16000).mean(0)
        return e / np.linalg.norm(e)

    def pitch(self, x):
        f = parselmouth.Sound(x.astype(float), self.sr).to_pitch_ac(time_step=.01, pitch_floor=60, pitch_ceiling=420).selected_array["frequency"]
        return f[f > 0]

    def takes(self, p, n, seed, temperature=.85):
        """n readings of a phrase, recorded in one pass"""
        torch.manual_seed(seed)
        tag, ref = MOODS[p["mood"]][:2]
        t3 = self.m.t3
        ids = self.m.tokenizer(punc_norm(f"{tag} " + (f"[{p['sound']}] " if p["sound"] else "") + p["text"]), return_tensors="pt").input_ids.repeat(n, 1)
        pick = LogitsProcessorList([TemperatureLogitsWarper(temperature), TopKLogitsWarper(1000), TopPLogitsWarper(.95), RepetitionPenaltyLogitsProcessor(1.2)])
        start = t3.hp.start_speech_token * torch.ones_like(ids[:, :1])
        embeds, _ = t3.prepare_input_embeds(t3_cond=self.cond[ref], text_tokens=ids, speech_tokens=start, cfg_weight=0.0)
        past, seen, done = None, start, torch.zeros(n, dtype=torch.bool)
        for _ in range(60 + 5 * len(p["text"])):
            o = t3.tfmr(inputs_embeds=embeds.to(torch.bfloat16), past_key_values=past, use_cache=True)
            past = o.past_key_values
            token = torch.multinomial(torch.softmax(pick(seen, t3.speech_head(o[0][:, -1:].float())[:, -1]), -1), 1)
            seen = torch.cat([seen, token], 1)
            done |= token[:, 0] == t3.hp.stop_speech_token
            if done.all():
                break
            embeds = t3.speech_emb(token)
        out = []
        for row in seen[:, 1:]:
            end = (row == t3.hp.stop_speech_token).nonzero()
            row = row[:end[0, 0]] if len(end) else row
            row = torch.cat([row[row < 6561], torch.tensor([S3GEN_SIL] * 3)])
            x = self.m.s3gen.inference(speech_tokens=row, ref_dict=self.gen, n_cfm_timesteps=2)[0].squeeze(0).numpy()
            x = librosa.effects.trim(self.m.watermarker.apply_watermark(x, sample_rate=self.sr), top_db=40, frame_length=768, hop_length=192)[0]
            out.append(x.astype(np.float32))
        return out

    def score(self, x, p):
        """how well a take is acted: lively, at the mood's pitch, the same voice, a human pace"""
        f = self.pitch(x)
        if len(f) < 8:
            return -9
        st = 12 * np.log2(f / self.mid)
        st = st[np.abs(st - np.median(st)) < 14]
        pace = len(re.sub(r"\W", "", p["text"])) / (len(x) / self.sr)
        slow = (pace < 7 and not p["sound"]) or pace > 24
        return min(st.std(), 7) - .8 * abs(np.median(st) - MOODS[p["mood"]][2]) + 14 * min(float(self.print_of(x) @ self.me), .88) + .2 * min(pace, 18) - 3 * slow

    def level(self, x, p):
        x = x.astype(float)
        a, b = int(.006 * self.sr), int(.03 * self.sr)
        x[:a] *= np.linspace(0, 1, a)
        x[-b:] *= np.linspace(1, 0, b)
        return x * .14 * 10 ** (MOODS[p["mood"]][3] / 20) / np.sqrt((x[np.abs(x) > .01] ** 2).mean())
