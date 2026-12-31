# Печатает все слова сценариев с ударением (заглавная гласная), чтобы глазами найти ошибки. Правка: поле say с акутом (замко́м)
import json,sys,re
from piper import PiperVoice
v=PiperVoice.load('voices/dmitri.onnx'); W={}
for f in sys.argv[1:]:
    for s in json.load(open(f))['shots']:
        for w in re.findall(r'[а-яё\u0301-]+',s['say'].lower()): W[w]=1
o=[]
for w in sorted(W):
    q=w.replace('\u0301',''); n=[i for i,c in enumerate(q) if c in 'аеёиоуыэюя']
    if len(n)<2 or 'ё' in q: continue
    p=''.join(sum(v.phonemize(w),[])); vs=re.findall(r'ˈ?[aeiouyɑʌəɪɛɔɵʉæɨ]',p); k=[i for i,x in enumerate(vs) if x[0]=='ˈ']
    if len(vs)!=len(n) or len(k)!=1: o.append(q+'['+p+']'); continue
    i=n[k[0]]; o.append(q[:i]+q[i].upper()+q[i+1:])
print(' '.join(o))
