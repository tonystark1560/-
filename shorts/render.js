// node render.js <id> script|sheet|video [кадры превью]
const fs=require('fs'),{spawn}=require('child_process'),{GlobalFonts}=require('@napi-rs/canvas'),L=require('./lib.js');
const F=__dirname+'/node_modules/@fontsource/montserrat/files/montserrat-';for(const s of['latin','cyrillic'])GlobalFonts.registerFromPath(`${F}${s}-800-normal.woff2`,'Mont'+(s=='latin'?'L':''));
const {W,H,cl,lerp,ease,createCanvas}=L,[,,id,mode]=process.argv,st=require('./stories/'+id+'.js'),out='out/'+id;fs.mkdirSync('out',{recursive:true});
// ударения, в которых синтезатор ошибается (дополнять после stress.py)
const STRESS={'потом':'пото́м','жене':'жене́','замком':'замко́м','кило':'кило́','маршалл':'ма́ршалл','харлоу':'ха́рлоу','медсестры':'медсестры́','железа':'железа́','другом':'друго́м','земмельвейс':'зе́ммельвейс','земмельвейса':'зе́ммельвейса','коллечка':'ко́ллечка','коллип':'ко́ллип','майстеру':'ма́йстеру','боялся':'боя́лся','уже':'уже́','солсбери':'со́лсбери','томпсона':'то́мпсона','фредерик':'фре́дерик','бантинг':'ба́нтинг','жозеф':'жозе́ф','яростные':'я́ростные','теперь':'тепе́рь','гниют':'гнию́т','груди':'груди́','доярки':'доя́рки','доярке':'доя́рке','настоящей':'настоя́щей','смеются':'смею́тся','ясно':'я́сно','пузырьков':'пузырько́в','дают':'даю́т','декабрь':'дека́брь','южная':'ю́жная'};
const fix=s=>s.replace(/[А-ЯЁа-яё]+/g,w=>STRESS[w.toLowerCase()]||w);
if(mode=='script'){fs.writeFileSync(out+'.json',JSON.stringify({tempo:st.tempo,shots:st.shots.map(s=>({say:fix(s.say||s.s),bg:s.bg,sfx:s.sfx,hold:s.hold}))}));process.exit()}
const tm=fs.existsSync(out+'.timing.json')&&mode!='sheet'?JSON.parse(fs.readFileSync(out+'.timing.json')):{total:st.shots.length*3,shots:st.shots.map((_,i)=>[i*3,3,2.9])};
// виньетка и бумажное зерно
const ov=createCanvas(W,H);{const c=ov.getContext('2d'),r=L.rng(1);const g=c.createRadialGradient(540,860,620,540,900,1250);g.addColorStop(0,'rgba(20,8,24,0)');g.addColorStop(1,'rgba(20,8,24,.5)');c.fillStyle=g;c.fillRect(0,0,W,H);for(let i=0;i<9000;i++){c.fillStyle=r()<.5?'rgba(255,245,220,.055)':'rgba(40,20,10,.055)';c.fillRect(r()*W,r()*H,2+r()*5,2+r()*3)}}
// субтитры: группы по 2-3 слова, время пропорционально длине слов
const subs=st.shots.map((s,i)=>{const ws=s.s.split(/\s+/).filter(w=>w!='—'),g=[];let cur=[];const n=a=>a.join(' ').length;
 for(const w of ws){if(cur.length&&(cur.length>=3||n([...cur,w])>19||/[.!?]$/.test(cur.at(-1))||/[:,]$/.test(cur.at(-1))&&n(cur)>5)){g.push(cur);cur=[]}cur.push(w)}g.push(cur);
 const wt=g.map(a=>a.reduce((q,w)=>q+w.length+1.2+(/[.!?:]$/.test(w)?2.6:/,$/.test(w)?1.2:0),0)),S=wt.reduce((a,b)=>a+b);let t=tm.shots[i][0];
 return g.map((a,j)=>{const d=wt[j]/S*tm.shots[i][2],o={t,e:t+d,x:a.join(' ').replace(/\.{3}/g,"…").replace(/[.,«»;]/g,'')};t+=d;return o})});
subs.forEach(a=>a.at(-1).e+=.12);
const cv=createCanvas(W,H),c=cv.getContext('2d');
function frame(T){let i=tm.shots.findIndex(([a,d])=>T<a+d);if(i<0)i=tm.shots.length-1;const s=st.shots[i],[a,d]=tm.shots[i],t=Math.max(0,T-a),p=cl(t/d);
 const nb=i==0||st.shots[i-1].bg!=s.bg,[z0,z1]=s.z||[1.04,1.14],[f0,f1]=[s.at||[540,820],s.to||s.at||[540,820]],k=ease(p);
 let z=lerp(z0,z1,k)*(1+(nb?.16:.05)*Math.pow(1-cl(t/.22),3)),fx=lerp(f0[0],f1[0],k),fy=lerp(f0[1],f1[1],k);
 fx=cl(fx,540/z-120,1200-540/z);fy=cl(fy,800/z-100,2040-1120/z);let sx=0,sy=0;for(const[q,m]of s.shake||[]){const w=t-q*d;if(w>0&&w<.5){const m2=m*(1-w*2);sx+=Math.sin(w*90)*m2;sy+=Math.cos(w*77)*m2}}
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.save();c.translate(540+sx,800+sy);c.scale(z,z);c.translate(-fx,-fy);L.drawBg(c,s.bg);if(s.bg=='blue')L.dust(c,T);c.save();s.f(c,p,t,T);c.restore();c.restore();
 c.drawImage(ov,0,0);
 const u=subs[i].find(u=>T<u.e&&T>=u.t-.02);if(u){const q=.9+.1*L.back((T-u.t)/.12);c.save();c.translate(540,1392);c.scale(q,q);c.font='800 66px Mont, MontL';c.textAlign='center';c.lineJoin='round';c.shadowColor='rgba(0,0,0,.55)';c.shadowBlur=10;c.shadowOffsetY=5;c.lineWidth=15;c.strokeStyle='#120a10';const m=c.measureText(u.x).width;if(m>960)c.scale(960/m,960/m);c.strokeText(u.x,0,0);c.shadowColor='transparent';c.fillStyle='#fff';c.fillText(u.x,0,0);c.restore()}}
if(mode=='sheet'){const n=st.shots.length,q=Math.ceil(n/6)*0+8,rows=Math.ceil(n/q),k=createCanvas(q*270,rows*480),x=k.getContext('2d');x.imageSmoothingQuality='high';tm.shots.forEach(([a,d],i)=>{frame(a+d*(+process.argv[4]||.6));x.drawImage(cv,i%q*270,(i/q|0)*480,270,480)});fs.writeFileSync(out+'.sheet.png',k.toBuffer('image/png'))}
else (async()=>{const FPS=30,N=Math.floor(tm.total*FPS),ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${W}x${H}`,'-r',FPS,'-i','-','-i',out+'.wav','-c:v','libx264','-preset','veryfast','-crf','21','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',out+'.mp4'],{stdio:['pipe','inherit','inherit']});
 for(let i=0;i<N;i++){frame(i/FPS);if(!ff.stdin.write(Buffer.from(cv.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();ff.on('close',k=>{console.log(id,k?'ОШИБКА':'готово',N,'кадров');process.exit(k)})})();
