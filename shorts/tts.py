# Живой голос (Qwen3-TTS, Apache 2.0): out/ID.json -> out/ID.lines/*.wav. Запуск из .venv-tts
# Рассказ читается крупными кусками по 2-4 сцены: так интонация связная. По одной фразе выходит «робот» и перечисление.
# Образец voice/narrator.wav придуман нейросетью по текстовому описанию, это не голос реального человека.
import json,sys,os,time,torch,numpy as np,soundfile as sf
from chunks import KEY,chunks,name
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(int(os.environ.get('THREADS','4')))
m=Qwen3TTSModel.from_pretrained('voices/qwen-ru',device_map='cpu',dtype=torch.bfloat16 if 'amx_bf16' in open('/proc/cpuinfo').read() else torch.float32)
pr=m.create_voice_clone_prompt(ref_audio='voice/narrator.wav',ref_text=open('voice/narrator.txt').read().strip())[0]; B=6; t0=time.time()
# TAKES дублей на кусок (по умолчанию 3); лучший выбирает split.py по целости текста и размаху интонации из .json рядом
def pitch(p,x,sr):
    import librosa; y=librosa.resample(np.asarray(x,np.float32),orig_sr=sr,target_sr=16000); f0,v,_=librosa.pyin(y,fmin=65,fmax=420,sr=16000,hop_length=640); g=12*np.log2(f0[v]/100); a,b,c=np.percentile(g,[10,50,90]) if len(g) else (0,0,0); json.dump({'med':float(b),'range':float(c-a)},open(p[:-4]+'.json','w'))
T=int(os.environ.get('TAKES','3')); S0=int(os.environ.get('SEED','0'))
todo=[(name(f,x).replace('.wav',f'.t{k}.wav'),x,k) for f in sys.argv[1:] for g in chunks(f) for x in [' '.join(s['tts'] for s in g)] for k in range(S0,S0+T)]
todo=sorted([a for a in todo if not os.path.exists(a[0])],key=lambda a:(a[2],len(a[1])))
for i in range(0,len(todo),B):
    b=todo[i:i+B]; torch.manual_seed(S0*100000+b[0][2]*1000+i)
    w,sr=m.generate_voice_clone(text=[x for _,x,_ in b],language=['Russian']*len(b),voice_clone_prompt=[pr]*len(b),temperature=float(os.environ.get('VOICE_TEMP','1.0')),max_new_tokens=int(max(len(x) for _,x,_ in b)/8*12.5)+50)
    for (p,_,_),x in zip(b,w): os.makedirs(os.path.dirname(p),exist_ok=True); pitch(p,x,sr); sf.write(p,x,sr)
    print('озвучено',min(i+B,len(todo)),'из',len(todo),'за %.0f с'%(time.time()-t0),flush=True)
