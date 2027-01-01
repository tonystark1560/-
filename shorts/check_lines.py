# Проверка каждой реплики отдельно: .venv/bin/python check_lines.py out/ID [...] [--del]. Ловит проглоченные слова; --del удаляет плохие реплики, чтобы make.sh озвучил их заново
import sys,json,re,hashlib,os,subprocess,numpy as np
from difflib import SequenceMatcher as SM
from faster_whisper import WhisperModel
m=WhisperModel('small',compute_type='int8',cpu_threads=1)
KEY=hashlib.md5(open('voice/narrator.wav','rb').read()).hexdigest()
n=lambda s:re.sub('[^а-яa-z0-9]','',s.lower().replace('ё','е').replace('\u0301',''))
for b in [a for a in sys.argv[1:] if a!='--del']:
    for i,s in enumerate(json.load(open(b+'.json'))['shots']):
        p=f"{b}.lines/{hashlib.md5((KEY+s['tts']).encode()).hexdigest()[:12]}.wav"
        if not os.path.exists(p): print(b,i+1,'нет файла'); continue
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
        h=' '.join(q.text for q in m.transcribe(np.pad(x,(3000,8000)),language='ru',beam_size=3,condition_on_previous_text=False)[0]); a,c=n(s['tts']),n(h)
        # конец фразы: последние буквы должны найтись в конце распознанного
        r=SM(None,a,c,False).ratio(); e=SM(None,a[-9:],c[-11:],False).ratio()
        num=bool(re.search(r'\d',h)); bad=e<.45 and not (num and re.search(r'\d\D{0,9}$',h)) or r<.7 and not num
        if bad or r<.8 and not num:
            print(f"{'ПЛОХО' if bad else 'глянуть'} {b} {i+1} сходство {r:.2f} конец {e:.2f} {len(x)/16000:.1f}с | {s['tts'].replace(chr(769),'')} | {h.strip()}",flush=True)
            if bad and '--del' in sys.argv: os.remove(p)
