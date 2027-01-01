# Живой голос (Qwen3-TTS, Apache 2.0): out/ID.json -> out/ID.lines/NN.wav. Запуск из .venv-tts
# Образец voice/narrator.wav придуман нейросетью по текстовому описанию, это не голос реального человека.
import json,sys,os,hashlib,time,torch,numpy as np,soundfile as sf
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(int(os.environ.get('THREADS','4')))
REF=open('voice/narrator.txt').read().strip(); KEY=hashlib.md5(open('voice/narrator.wav','rb').read()).hexdigest()
m=Qwen3TTSModel.from_pretrained('voices/qwen-ru',device_map='cpu',dtype=torch.bfloat16 if 'amx_bf16' in open('/proc/cpuinfo').read() else torch.float32)
pr=m.create_voice_clone_prompt(ref_audio='voice/narrator.wav',ref_text=REF); B=6
def good(x,sr,s): d=len(x)/sr; n=len(s.replace('\u0301','')); return n/17.5<d<n/7+1.2   # слишком короткая реплика = проглочен конец
for f in sys.argv[1:]:
    o=f[:-5]+'.lines'; os.makedirs(o,exist_ok=True); L=[s['tts'] for s in json.load(open(f))['shots']]; t0=time.time()
    name=lambda s:f'{o}/{hashlib.md5((KEY+s).encode()).hexdigest()[:12]}.wav'
    for att in range(4):
        todo=sorted([s for s in dict.fromkeys(L) if not os.path.exists(name(s))],key=len)
        for i in range(0,len(todo),B):
            b=todo[i:i+B]; torch.manual_seed(int(os.environ.get('SEED','0'))*1000+att*100+i); w,sr=m.generate_voice_clone(text=b,language=['Russian']*len(b),voice_clone_prompt=pr*len(b) if isinstance(pr,list) else pr,max_new_tokens=int(max(map(len,b))/7*12.5)+40)
            for s,x in zip(b,w):
                if good(x,sr,s) or att==3: sf.write(name(s),x,sr)
                else: print('повтор:',s,len(x)/sr)
    print(f,'озвучено за %.0f с'%(time.time()-t0),flush=True)
