# Выбор дублей: .venv/bin/python split.py out/ID.json. Распознаёт каждый дубль, отсеивает проглоченные слова, берёт самый живой, ищет границы сцен.
# Пишет out/ID.split.json. Если есть строки «ПЛОХО», добавить дублей: SEED=3 TAKES=2 .venv-tts/bin/python tts.py out/ID.json и повторить.
import sys,json,re,os,glob,subprocess,numpy as np
from difflib import SequenceMatcher as SM
from faster_whisper import WhisperModel
from chunks import chunks,name
m=WhisperModel('small',compute_type='int8',cpu_threads=int(os.environ.get('THREADS','1'))); SR=16000
n=lambda s:re.sub('[^а-яa-z0-9]','',s.lower().replace('ё','е').replace('\u0301',''))
def take(p,g):   # -> (ошибки, границы сцен, услышанный текст)
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        ws=[w for q in m.transcribe(x,language='ru',beam_size=3,condition_on_previous_text=False,word_timestamps=True)[0] for w in q.words]
        h='';T=[]
        for w in ws:
            c=n(w.word); h+=c; T+=[(w.start+(w.end-w.start)*(i+.5)/max(1,len(c))) for i in range(len(c))]
        a=''.join(n(s['tts']) for s in g); mp={}
        for i,j,k in SM(None,a,h,False).get_matching_blocks():
            for q in range(k): mp[i+q]=T[j+q]
        e=np.array([np.sqrt((x[i:i+480]**2).mean()) for i in range(0,len(x),160)]) if len(x) else np.zeros(1); e=np.convolve(e,np.ones(5)/5,'same')
        cuts=[0]; pos=0; msg=[]
        for i,s in enumerate(g):
            L=len(n(s['tts'])); hit=[q for q in range(pos,pos+L) if q in mp]; cov=len(hit)/L; tail=sum(q in mp for q in range(pos+L-10,pos+L))/10
            num=re.search(r'сот|тысяч|дцать|надцат|десят|сорок|перв',s['tts'].replace('\u0301',''))
            if cov<(.45 if num else .72) or tail<.35 and not num: msg.append(f"сцена «{s['say']}» покрытие {cov:.2f} конец {tail:.1f}")
            pos+=L
            if i<len(g)-1:
                l=max([q for q in mp if q<pos] or [0]); r=min([q for q in mp if q>=pos] or [max(mp) if mp else 0]); A=mp.get(l,0);R=mp.get(r,len(x)/SR); lo,hi=int(max(cuts[-1]+.3,A-.12)*100),int((max(R,A+.1)+.12)*100); z=e[lo:hi]
                cuts.append((lo+int(z.argmin()))/100 if len(z) else A)
        cuts.append(len(x)/SR); rate=len(a)/max(.1,len(x)/SR)
        if not 8<rate<19: msg.append(f'темп {rate:.1f} букв/с')
        if ws and ws[0].start<3 and mp and min(mp)==0 and mp[0]>1.2: msg.append('лишнее в начале')
        if any(b-a<.5 for a,b in zip(cuts,cuts[1:])): msg.append('граница сцены')
        return msg,cuts,' '.join(w.word.strip() for w in ws)
for f in sys.argv[1:]:
    out=[]; bad=0
    for g in chunks(f):
        R=[]
        for p in sorted(glob.glob(name(f,' '.join(s['tts'] for s in g)).replace('.wav','.t*.wav'))):
            msg,cuts,h=take(p,g); q=json.load(open(p[:-4]+'.json'))
            # живее = шире размах; чужая высота голоса (медиана далеко от 140 Гц) штрафуется, чтобы диктор был один
            R.append((len(msg)*100-min(q['range'],18)+1.5*max(0,abs(q['med']-5.8)-2.5),p,cuts,msg,h,q))
        if not R: print('НЕТ ДУБЛЕЙ',f,g[0]['say']); bad+=1; continue
        b=min(R,key=lambda r:r[0]); out.append([b[1],b[2]])
        print(f"{'ПЛОХО' if b[3] else 'ок'} {b[1]} дублей {len(R)}, целых {sum(not r[3] for r in R)}, размах {b[5]['range']:.1f}, высота {100*2**(b[5]['med']/12):.0f} Гц | {'; '.join(b[3])} | {b[4]}",flush=True); bad+=bool(b[3])
    json.dump(out,open(f[:-5]+'.split.json','w')); print('ИТОГ',f,'плохих кусков',bad,flush=True)
