# Озвучка + музыка + эффекты. python audio.py out/<id>.json  ->  out/<id>.wav и out/<id>.timing.json
import json,sys,subprocess,wave,numpy as np
SR=44100; f=sys.argv[1]; st=json.load(open(f)); base=f[:-5]
def load(p,cuts):   # кусок озвучки режется на сцены по разметке split.py; громкость ровняется один раз на кусок, чтобы шёпот и крик остались. Темп НЕ менять: растяжение даёт двоение
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',f'aresample={SR},highpass=f=60','-ac','1','-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(r,np.float32).copy(); x*=.13/np.sqrt((x[np.abs(x)>.01]**2).mean()); R=[]
    for a,b in zip(cuts,cuts[1:]):
        y=x[int(a*SR):int(b*SR)]; h=441; loud=np.array([np.abs(y[i:i+h]).max()>.012 for i in range(0,len(y),h)]); ix=np.where(loud)[0]
        if len(ix)==0: R.append(y); continue
        keep=np.zeros(len(loud),bool); run=0   # паузы внутри сцены не длиннее 0.42 с, по краям не длиннее 0.16 с
        for i,v in enumerate(loud): run=0 if v else run+1; keep[i]=run<=42
        keep[:max(0,ix[0]-4)]=0; keep[ix[-1]+17:]=0; y=y[:len(loud)*h]; y=np.concatenate([y[i*h:(i+1)*h] for i in np.where(keep)[0]])
        k=min(300,len(y)//4); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); R.append(y)
    return R
lines=[y for p,c in json.load(open(base+'.split.json')) for y in load(p,c)]; assert len(lines)==len(st['shots'])
gap=.03; t=.05; T=[]
for x,s in zip(lines,st['shots']): d=len(x)/SR+gap+s.get('hold',0); T.append([t,d,len(x)/SR]); t+=d
total=t+.5; N=int(total*SR); out=np.zeros(N,np.float32); rnd=np.random.default_rng(len(base)*7+sum(map(ord,base)))
def put(b,x,at,g=1):
    i=int(at*SR); x=x[:max(0,len(b)-i)]; b[i:i+len(x)]+=x*g
for (a,_,_),x in zip(T,lines): put(out,x,a)
tt=lambda d:np.arange(int(d*SR))/SR
def noise(d,lo,hi):
    n=rnd.standard_normal(int(d*SR)); F=np.fft.rfft(n); fr=np.fft.rfftfreq(len(n),1/SR); F[(fr<lo)|(fr>hi)]=0; x=np.fft.irfft(F,len(n)); return x/np.abs(x).max()
def sfx(k):
    if k=='whoosh': u=tt(.28); return noise(.28,400,5000)*np.sin(np.pi*u/.28)**2*.35
    if k=='pop': u=tt(.09); return np.sin(2*np.pi*(380*u+3800*u*u))*np.exp(-u*38)*.5
    if k=='ding': u=tt(.9); return sum(np.sin(2*np.pi*q*u)*w for q,w in((1760,.5),(2637,.3),(3520,.15)))*np.exp(-u*5)*.4
    if k=='boom': u=tt(1.3); return (noise(1.3,20,900)*np.exp(-u*3.4)+np.sin(2*np.pi*(75*u-18*u*u))*np.exp(-u*3))*.75
    if k=='thud': u=tt(.3); return np.sin(2*np.pi*(120*u-130*u*u))*np.exp(-u*13)*.9
    if k=='squish': u=tt(.3); return noise(.3,250,1600)*np.abs(np.sin(u*48))*np.exp(-u*7)*.5
    if k=='heart': u=tt(.75); b=lambda o:np.where(u>o,np.sin(2*np.pi*58*(u-o))*np.exp(-np.maximum(u-o,0)*17),0); return (b(0)+.7*b(.22))*1.2
    if k=='splash': u=tt(.7); return noise(.7,900,8000)*np.exp(-u*6)*.4
    if k=='gulp': u=tt(.5); return sum(np.where((u>o)&(u<o+.11),np.sin(2*np.pi*(180+900*(u-o))*(u-o)),0) for o in(0,.17,.34))*.6
    if k=='clang': u=tt(.8); return sum(np.sin(2*np.pi*q*u) for q in(620,1493,2210,3370))*np.exp(-u*7)*.17
    if k=='wrong': u=tt(.45); return np.sign(np.sin(2*np.pi*(150-60*u)*u))*np.exp(-u*4)*.16
    if k=='wind': u=tt(1.6); return noise(1.6,250,1100)*np.sin(np.pi*u/1.6)*.4
    raise SystemExit('нет эффекта '+k)
fx=np.zeros(N); prev=None
for (a,d,_),s in zip(T,st['shots']):
    put(fx,sfx('whoosh' if s['bg']!=prev else 'pop'),max(0,a-.06),.55); prev=s['bg']
    for q,k in s.get('sfx',[]): put(fx,sfx(k),a+q*d)
# музыка: лёгкое пиццикато в миноре, своё для каждого ролика
mus=np.zeros(N); bpm=104+int(rnd.integers(0,14)); b=60/bpm; root=int(rnd.integers(43,49)); hz=lambda m:440*2**((m-69)/12)
def pluck(m,g,d=.55): u=tt(d); q=hz(m); return sum(np.sin(2*np.pi*q*h*u)*np.exp(-u*(6+3*h))/h for h in(1,2,3,4))*g
def pad(ch,d): u=tt(d); e=np.minimum(1,np.minimum(u/.5,(d-u)/.5)); return sum(np.sin(2*np.pi*hz(m)*u+.4*np.sin(u*5)) for m in ch)*e*.035
prog=[[0,3,7],[8,12,15],[3,7,10],[7,11,14]]; bar=0
while bar*4*b<total:
    ch=prog[bar%4]; o=bar*4*b; put(mus,pad([root+12+c for c in ch],4*b),o)
    for i in(0,2): put(mus,pluck(root+ch[0]-(12 if ch[0]>6 else 0),.42,.8),o+i*b)
    for i in range(8):
        if i%2 or rnd.random()<.55: put(mus,pluck(root+24+ch[int(rnd.integers(3))],.15),o+i*b/2)
        put(mus,noise(.04,6000,14000)*np.exp(-tt(.04)*90),o+i*b/2,.05 if i%2 else .025)
    bar+=1
fade=np.clip((total-np.arange(N)/SR)/1.2,0,1)
mix=out+(mus*.085+fx*.28)*fade
pcm=(np.clip(mix,-1,1)*32767).astype(np.int16)
w=wave.open(base+'.raw.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes(pcm.tobytes());w.close()
subprocess.run(['ffmpeg','-v','error','-y','-i',base+'.raw.wav','-af','acompressor=threshold=-14dB:ratio=1.6:attack=15:release=200,loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000','-ac','2',base+'.wav'],check=True)
w=wave.open(base+'.voice.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((np.clip(out,-1,1)*32767).astype(np.int16).tobytes());w.close()
json.dump({'total':total,'shots':T},open(base+'.timing.json','w')); print(base,'%.1f с'%total)
