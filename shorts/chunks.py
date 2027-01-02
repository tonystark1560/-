# Общая нарезка сценария на куски для озвучки (tts.py, split.py, audio.py)
import json,hashlib
KEY=hashlib.md5(open('voice/narrator.wav','rb').read()).hexdigest()
def chunks(f,top=230):
    S=json.load(open(f))['shots']; n=lambda g:sum(len(s['say'])+1 for s in g); total=n(S); k=max(1,round(total/(top*.9))); G=[[]]
    for s in S:
        if G[-1] and n(G[-1])+len(s['say'])/2>total/k: G.append([])
        G[-1].append(s)
    return G
name=lambda f,t:f"{f[:-5]}.lines/{hashlib.md5((KEY+'кусок'+t).encode()).hexdigest()[:12]}.wav"
