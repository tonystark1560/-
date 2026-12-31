# Контроль озвучки: распознаём голос и печатаем рядом со сценарием. python check.py out/<id>
import sys,json,wave,numpy as np
from faster_whisper import WhisperModel
b=sys.argv[1]; w=wave.open(b+'.voice.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
n=int(len(a)*16000/44100); a=np.interp(np.arange(n)*44100/16000,np.arange(len(a)),np.convolve(a,np.ones(3)/3,'same')).astype(np.float32)
m=WhisperModel('small',compute_type='int8',cpu_threads=1); s,_=m.transcribe(a,language='ru',beam_size=1)
print('СЛЫШНО:',' '.join(x.text.strip() for x in s)); print('СЦЕНАРИЙ:',' '.join(x['say'] for x in json.load(open(b+'.json'))['shots']))
