# Расставляет знак ударения (U+0301) во всех словах сценария: out/ID.json -> поле tts. Запуск из .venv
import json,sys,re
from piper import PiperVoice
v=PiperVoice.load('voices/dmitri.onnx'); V='аеёиоуыэюя'; memo={}
def mark(w):
    if '\u0301' in w or 'ё' in w.lower(): return w
    n=[i for i,c in enumerate(w.lower()) if c in V]
    if len(n)<2: return w
    if w not in memo:
        p=''.join(sum(v.phonemize(w.lower()),[])); vs=re.findall(r'ˈ?[aeiouyɑʌəɪɛɔɵʉæɨ]',p); k=[i for i,x in enumerate(vs) if x[0]=='ˈ']
        memo[w]=w[:n[k[0]]+1]+'\u0301'+w[n[k[0]]+1:] if len(vs)==len(n) and len(k)==1 else w
    return memo[w]
for f in sys.argv[1:]:
    d=json.load(open(f))
    for s in d['shots']: s['tts']=re.sub(r'[А-ЯЁа-яё\u0301]+',lambda m:mark(m[0]),s['say'])
    json.dump(d,open(f,'w'),ensure_ascii=False)
