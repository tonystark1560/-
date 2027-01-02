// Рисовальная библиотека: персонажи, фоны, схемы. Кадр 1080x1920.
const {createCanvas}=require('@napi-rs/canvas');
const INK='#1b1216',W=1080,H=1920,TAU=Math.PI*2;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), lerp=(a,b,k)=>a+(b-a)*k;
const ease=x=>{x=cl(x);return x*x*(3-2*x)}, back=x=>{x=cl(x);const s=1.7;return 1+(s+1)*(x-1)**3+s*(x-1)**2};
const seg=(p,a,b)=>cl((p-a)/(b-a));
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
function shade(h,k){const n=parseInt(h.slice(1),16);const f=v=>Math.round(k<0?v*(1+k):v+(255-v)*k);return`rgb(${f(n>>16)},${f(n>>8&255)},${f(n&255)})`}
// путь + заливка + контур
function sh(c,f,fill,lw=8,ink=INK){c.beginPath();f(c);if(fill){c.fillStyle=fill;c.fill()}if(lw){c.lineWidth=lw;c.strokeStyle=ink;c.lineJoin=c.lineCap='round';c.stroke()}}
const poly=(...p)=>c=>{c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1]);c.closePath()};
const line=(...p)=>c=>{c.moveTo(p[0],p[1]);for(let i=2;i<p.length;i+=2)c.lineTo(p[i],p[i+1])};
const ell=(x,y,a,b=a,r=0)=>c=>c.ellipse(x,y,a,b,r,0,TAU);
const rr=(x,y,w,h,r=12)=>c=>c.roundRect(x,y,w,h,r);
// гладкая кривая через точки
const spl=(p,close)=>c=>{const n=p.length,g=i=>close?p[(i+n)%n]:p[cl(i,0,n-1)];c.moveTo(...p[0]);for(let i=0;i<(close?n:n-1);i++){const a=g(i-1),b=g(i),d=g(i+1),e=g(i+2);c.bezierCurveTo(b[0]+(d[0]-a[0])/6,b[1]+(d[1]-a[1])/6,d[0]-(e[0]-b[0])/6,d[1]-(e[1]-b[1])/6,d[0],d[1])}if(close)c.closePath()};
function at(c,x,y,s,r,f){c.save();c.translate(x,y);if(r)c.rotate(r);if(Array.isArray(s))c.scale(...s);else c.scale(s,s);f(c);c.restore()}
function glow(c,x,y,r,col,a=1){if(!(r>1)||!(a>0))return;c.save();c.globalAlpha*=a;const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,col.length==7?col+'00':'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);c.restore()}
function hatch(c,f,r,col='rgba(40,15,10,.13)',step=15){c.save();c.beginPath();f(c);c.clip();c.beginPath();const[x,y,w,h]=r;for(let i=-h;i<w;i+=step){c.moveTo(x+i,y+h);c.lineTo(x+i+h*.6,y)}c.strokeStyle=col;c.lineWidth=3;c.stroke();c.restore()}
function vg(c,y0,y1,...cs){const g=c.createLinearGradient(0,y0,0,y1);cs.forEach((k,i)=>g.addColorStop(i/(cs.length-1),k));return g}
function hg(c,x0,x1,...cs){const g=c.createLinearGradient(x0,0,x1,0);cs.forEach((k,i)=>g.addColorStop(i/(cs.length-1),k));return g}
const metal=(c,y0,y1)=>vg(c,y0,y1,'#5d6670','#e9eff4','#a4aeb8','#4b535c'), gold=(c,y0,y1)=>vg(c,y0,y1,'#a8741a','#ffe48a','#d9a22e','#8a5a12');

/* ---------- ПЕРСОНАЖ. Начало координат — ступни, рост ~490 ---------- */
function face(c,o,t,rx,ry){
 const e=o.e||'ok',dx=(o.dir??1)*20,g=(o.gaze??(o.dir??1))*7,bl=((t+(o.seed||0)*1.7)%3.1)<.11;
 const L=dx-31,R=dx+31,y=-8,k=INK;c.lineCap='round';
 const eye=x=>{
  if(e=='pain'){const s=x<dx?1:-1;sh(c,line(x-13*s,y-12,x+11*s,y,x-13*s,y+12),0,7);return}
  if(bl||e=='sleep'||e=='calm'){sh(c,c=>c.arc(x,y-4,13,.2,Math.PI-.2),0,6);return}
  if(e=='happy'&&o.big){sh(c,c=>c.arc(x,y+6,13,Math.PI+.2,-.2),0,7);return}
  if(e=='dead'){sh(c,line(x-11,y-11,x+11,y+11),0,7);sh(c,line(x+11,y-11,x-11,y+11),0,7);return}
  if(e=='shock'){sh(c,ell(x,y,23),'#fff',6);sh(c,ell(x+g*.7,y,6),k,0);return}
  sh(c,ell(x+g*.4,y,8,e=='smirk'?7:12),k,0);
  if(e=='smirk'||e=='tired')sh(c,line(x-14,y-9,x+14,y-9),0,6)};
 eye(L);eye(R);
 const br=(x,s)=>{const m={angry:[-26,-40],pain:[-26,-38],shock:[-50,-46],sad:[-44,-32],smirk:[-26,-32],tired:[-36,-28]}[e]||[-36,-38];sh(c,line(x-s*15,y+m[0],x+s*15,y+m[1]),0,8,o.brow||k)};
 br(L,-1);br(R,1);
 const talk=o.talk?Math.abs(Math.sin(t*13)):0,my=38;
 if(o.mask){sh(c,c=>{c.moveTo(-rx*.8,16);c.quadraticCurveTo(dx,4,rx*.86,16);c.quadraticCurveTo(rx*.6,ry*.95,dx*.5,ry*.92);c.quadraticCurveTo(-rx*.6,ry*.9,-rx*.8,16)},'#cfe6e4',6);sh(c,line(dx-30,34,dx+34,34),0,3,'#8fb3b1');sh(c,line(dx-30,48,dx+30,48),0,3,'#8fb3b1');return}
 if(talk>.15)sh(c,ell(dx+4,my,15,5+13*talk),'#7c1f28',6);
 else if(e=='shock')sh(c,ell(dx+4,my+4,12,16),'#7c1f28',6);
 else if(e=='happy')sh(c,c=>{c.moveTo(dx-24,my-8);c.quadraticCurveTo(dx+4,my+32,dx+32,my-8);c.closePath()},'#7c1f28',6);
 else if(e=='pain'){sh(c,rr(dx-22,my-8,48,20,8),'#fff',6);sh(c,line(dx-6,my-8,dx-6,my+12),0,4);sh(c,line(dx+10,my-8,dx+10,my+12),0,4)}
 else if(e=='sad'||e=='tired')sh(c,c=>c.arc(dx+4,my+16,17,Math.PI+.4,-.4),0,6);
 else if(e=='smirk')sh(c,c=>{c.moveTo(dx-12,my+4);c.quadraticCurveTo(dx+12,my+10,dx+26,my-8)},0,6);
 else if(e=='angry')sh(c,line(dx-12,my+4,dx+20,my),0,6);
 else sh(c,c=>c.arc(dx+4,my-10,17,.4,Math.PI-.4),0,6);
 const f=o.hairc||'#5a3a22';
 if(o.must)sh(c,c=>{c.moveTo(dx+4,20);c.quadraticCurveTo(dx+34,14,dx+44,34);c.quadraticCurveTo(dx+20,34,dx+4,28);c.quadraticCurveTo(dx-14,34,dx-36,34);c.quadraticCurveTo(dx-26,14,dx+4,20)},f,5);
 if(o.glasses){sh(c,ell(L,y,25),'rgba(200,230,255,.25)',5);sh(c,ell(R,y,25),'rgba(200,230,255,.25)',5);sh(c,line(L+25,y,R-25,y),0,5)}
 if(o.sick){glow(c,dx,20,60,'#7fae3a',.5)}
 if(o.sweat){const q=(t*1.3)%1;sh(c,c=>{c.moveTo(-rx*.6,-40+q*50);c.quadraticCurveTo(-rx*.6-14,-14+q*50,-rx*.6,-12+q*50);c.quadraticCurveTo(-rx*.6+14,-14+q*50,-rx*.6,-40+q*50)},'#8fd4ff',4)}
}
function hair(c,o,rx,ry){const f=o.hairc||'#5a3a22',d=o.dir??1;
 if(o.hair=='bald')return;
 const st=o.hair||'short';
 c.save();c.scale(d,1);
 if(st=='long')sh(c,spl([[-rx-10,70],[-rx-16,-10],[-rx*.7,-ry-8],[0,-ry-20],[rx*.75,-ry*.8],[rx*.9,-ry*.4],[rx*.2,-ry*.55],[-rx*.45,-ry*.3],[-rx*.62,20],[-rx*.55,80]],1),f,8);
 else sh(c,spl([[-rx-6,28],[-rx-10,-20],[-rx*.7,-ry-4],[0,-ry-18],[rx*.72,-ry*.86],[rx*.98,-ry*.3],[rx*.7,-ry*.5],[st=='part'?rx*.1:0,st=='part'?-ry*.42:-ry*.62],[-rx*.5,-ry*.5],[-rx*.72,-8]],1),f,8);
 if(st=='curly')for(let i=0;i<8;i++){const a=Math.PI*(1.02+i*.12);sh(c,ell(Math.cos(a)*rx*.98,Math.sin(a)*ry*1.02,22),f,6)}
 sh(c,line(-rx*.5,-ry*.86,-rx*.1,-ry*.98),0,4,shade(f,.25));c.restore();
 if(o.side){sh(c,spl([[-d*rx*.98,0],[-d*rx*.6,6],[-d*rx*.55,48],[-d*rx*.8,56]],1),f,6)}
}
function hat(c,o,rx,ry){const h=o.hat,k=o.hatc;if(!h)return;const y=-ry*.55;
 if(h=='top'){sh(c,poly(-62,y-150,66,y-150,58,y-6,-54,y-6),k||'#2c2a35',8);sh(c,poly(-55,y-40,59,y-40,58,y-10,-54,y-10),'#7a2b33',5);sh(c,ell(2,y-4,112,17),k||'#2c2a35',8);sh(c,line(-42,y-138,-38,y-54),0,6,'#5d5a6b')}
 if(h=='nurse'){sh(c,c=>{c.moveTo(-70,y-4);c.lineTo(-62,y-62);c.quadraticCurveTo(0,y-92,64,y-62);c.lineTo(72,y-4);c.quadraticCurveTo(0,y-30,-70,y-4)},'#fbfbf4',8);sh(c,line(0,y-66,0,y-34),0,11,'#d33');sh(c,line(-16,y-50,16,y-50),0,11,'#d33')}
 if(h=='surg'){sh(c,c=>{c.moveTo(-rx-2,y+20);c.bezierCurveTo(-rx,-ry-62,rx,-ry-62,rx+2,y+20);c.quadraticCurveTo(0,y-14,-rx-2,y+20)},k||'#e9f3f0',8);sh(c,c=>{c.moveTo(-rx+2,y);c.quadraticCurveTo(0,y-34,rx-2,y)},0,4,'#a9c6c0')}
 if(h=='ushanka'){sh(c,rr(-rx-18,y-10,36,96,16),k||'#6b4a30',8);sh(c,rr(rx-16,y-10,36,96,16),k||'#6b4a30',8);sh(c,c=>{c.moveTo(-rx,y);c.bezierCurveTo(-rx,-ry-66,rx,-ry-66,rx,y)},'#4a5a48',8);sh(c,rr(-rx-8,y-44,2*rx+16,52,24),k||'#6b4a30',8);sh(c,ell(0,y-20,11),'#d33',5)}
 if(h=='cap'){sh(c,c=>{c.moveTo(-rx+4,y+4);c.bezierCurveTo(-rx-14,-ry-58,rx+6,-ry-58,rx-2,y+2);c.closePath()},k||'#7a6146',8);const d=o.dir??1;sh(c,c=>{c.moveTo(d*4,y+4);c.quadraticCurveTo(d*70,y-14,d*122,y+20);c.quadraticCurveTo(d*60,y+24,d*4,y+4)},shade(k||'#7a6146',-.3),8);hatch(c,ell(0,y-40,70,40),[-90,y-90,180,90])}
 if(h=='bowler'){sh(c,c=>{c.moveTo(-66,y);c.bezierCurveTo(-70,y-112,72,y-112,68,y)},k||'#3a2f2c',8);sh(c,ell(0,y,108,15),k||'#3a2f2c',8)}
 if(h=='beanie'){sh(c,c=>{c.moveTo(-rx+2,y+6);c.bezierCurveTo(-rx,-ry-70,rx,-ry-70,rx-2,y+6)},k||'#b23b34',8);sh(c,rr(-rx-6,y-22,2*rx+12,36,16),shade(k||'#b23b34',.2),8);for(let i=-3;i<4;i++)sh(c,line(i*24,y-14,i*24,y+6),0,4)}
}
function torso(c,o){const k=o.col||'#4c6a8f',b=o.body||'shirt',w=62,w2=o.fat?104:80;
 const f=c=>{c.moveTo(-w,-322);c.quadraticCurveTo(0,-344,w,-322);c.quadraticCurveTo(w2+4,-210,w2,-96);c.quadraticCurveTo(0,-78,-w2,-96);c.quadraticCurveTo(-w2-4,-210,-w,-322)};
 sh(c,f,k,9);hatch(c,f,[-110,-344,110,270]);c.save();c.beginPath();f(c);c.clip();const d=o.dir??1;
 c.fillStyle='rgba(20,8,20,.16)';c.fillRect(d>0?-120:40,-350,80,280);
 if(b=='coat'||b=='frock'){sh(c,poly(-30,-345,34,-345,8,-215),b=='coat'?(o.col2||'#5f86ad'):'#f4efe2',6);sh(c,poly(-4,-318,12,-318,14,-240,4,-226,-6,-240),o.tie||'#a83232',5);sh(c,line(4,-215,2,-80),0,6);sh(c,poly(-34,-345,-54,-270,-20,-250,4,-215),shade(k,b=='coat'?-.06:.12),6);sh(c,poly(38,-345,58,-270,26,-250,4,-215),shade(k,b=='coat'?-.06:.12),6);[-180,-140].forEach(y=>sh(c,ell(20,y,6),b=='coat'?'#cdd5d8':'#d9a22e',4));sh(c,rr(-62,-170,42,46,6),shade(k,-.05),5);if(b=='coat')sh(c,rr(34,-265,30,30,4),shade(k,-.05),4)}
 if(b=='vest'){sh(c,poly(-24,-345,28,-345,16,-90,-14,-90),'#efe5cf',6);[-290,-250,-210].forEach(y=>sh(c,ell(2,y,5),INK,0));sh(c,c=>c.rect(-110,-140,220,22),'#4a2f1d',6);sh(c,rr(-18,-146,36,34,5),'#e2b43c',6);c.fillStyle='#4b4a58';c.fillRect(-110,-118,220,60);sh(c,rr(38,-230,30,28,4),shade(k,-.15),5)}
 if(b=='nurse'){sh(c,rr(-42,-290,86,240,14),'#fbfaf2',6);sh(c,line(2,-272,2,-226),0,13,'#d33');sh(c,line(-20,-249,24,-249),0,13,'#d33')}
 if(b=='gown'){for(let y=-300;y<-90;y+=34)sh(c,line(-120,y,120,y),0,5,shade(k,-.18));sh(c,poly(-22,-345,26,-345,2,-296),'#fbf6e4',6)}
 if(b=='parka'){sh(c,line(2,-340,2,-80),0,8);sh(c,rr(-70,-190,52,56,8),shade(k,-.12),6);sh(c,rr(22,-190,52,56,8),shade(k,-.12),6);sh(c,c=>c.rect(-120,-116,240,40),'#e8dfcc',6)}
 if(b=='dress'){sh(c,c=>c.rect(-120,-232,240,18),shade(k,-.35),5);sh(c,spl([[-46,-345],[-20,-300],[0,-290],[24,-300],[50,-345]]),'#f3ead6',6);for(let i=-3;i<4;i++)sh(c,line(i*18,-212,i*30,-80),0,4,shade(k,-.3))}
 if(b=='shirt'){sh(c,poly(-28,-345,32,-345,2,-300),'#fff',5);sh(c,line(2,-300,2,-140),0,4);c.fillStyle='#3e3b49';c.fillRect(-120,-132,240,70);sh(c,line(-120,-132,120,-132),0,6)}
 c.restore();sh(c,f,0,9);
 if(o.fur)sh(c,spl([[-70,-322],[-40,-344],[0,-334],[40,-344],[70,-322],[40,-300],[0,-306],[-40,-300]],1),'#e8dfcc',7)}
function arm(c,sx,hx,hy,item,r=0,sl){const mx=(sx+hx)/2+(hx>sx?-10:10)+(hy<-250?(hx-sx)*.35:0),my=Math.max(-300,hy)/2-150+ (hy<-250?30:52);
 sh(c,c=>{c.moveTo(sx,-298);c.quadraticCurveTo(mx,my,hx,hy)},0,17);if(sl){c.save();c.setLineDash([52,999]);sh(c,c=>{c.moveTo(sx,-298);c.quadraticCurveTo(mx,my,hx,hy)},0,30);sh(c,c=>{c.moveTo(sx,-298);c.quadraticCurveTo(mx,my,hx,hy)},0,18,sl);c.restore()}
 if(item)at(c,hx,hy,1,r,item);sh(c,ell(hx,hy,15),INK,0)}
// o: x,y,s,dir,e,talk,body,col,hat,hatc,hair,hairc,must,side,glasses,mask,L:[x,y],R:[x,y],itemL,itemR,walk,noLegs,rot,fat
function man(c,o,t){const q=t*2.4+(o.seed||0)*2,bob=o.still?0:Math.sin(q)*3,sq=o.walk?Math.abs(Math.sin(t*8))*8:0,shk=o.shake?Math.sin(t*60)*o.shake:0;
 if(!o.noLegs)at(c,o.x,o.y,o.s||1.6,0,c=>{c.fillStyle='rgba(20,10,10,.25)';c.beginPath();c.ellipse(0,6,110,16,0,0,TAU);c.fill()});
 at(c,o.x+shk,o.y,o.s||1.6,o.rot||0,c=>{const d=o.dir??1;
 if(!o.noLegs){const w=o.walk?Math.sin(t*8):0;[-1,1].forEach(i=>{const fx=i*30+i*w*38,fy=o.walk?-Math.max(0,i*Math.cos(t*8))*18:0;sh(c,line(i*28,-100,i*30+i*w*20,-50,fx,fy),0,15);sh(c,ell(fx+d*13,fy-3,21,10),INK,0)})}
 c.translate(0,-sq+bob);
 const sl=o.sleeve||(['coat','frock','nurse','parka','gown'].includes(o.body)?o.col:null),hl=o.L||[-92,-160],hr=o.R||[92,-160];
 const back=d>0?'L':'R';const da=w=>w=='L'?arm(c,-58,hl[0],hl[1]+bob,o.itemL,o.rL,sl):arm(c,58,hr[0],hr[1]+bob,o.itemR,o.rR,sl);
 if(!o.front)da(back);torso(c,o);
 c.save();c.translate(d*4,-402);c.rotate((o.tilt||0)+(o.still?0:Math.sin(q*.7)*.025));const rx=94,ry=84;
 if(o.fur)sh(c,ell(0,2,rx+20,ry+20),'#e8dfcc',8);
 sh(c,ell(0,0,rx,ry),'#fdf9e8',9);c.save();c.beginPath();ell(0,0,rx-4,ry-4)(c);c.clip();c.fillStyle='rgba(190,150,90,.16)';c.beginPath();c.ellipse(-d*70,30,60,100,0,0,TAU);c.fill();c.restore();
 hair(c,o,rx,ry);if(o.beard)sh(c,spl([[-rx*.86,18],[-rx*.6,30],[0,24],[rx*.6,28],[rx*.92,14],[rx*.7,ry+14],[0,ry+34],[-rx*.7,ry+10]],1),o.hairc||'#5a3a22',7);
 face(c,o,t,rx,ry);hat(c,o,rx,ry);if(o.onHead)o.onHead(c);c.restore();
 if(o.front)da(back);da(back=='L'?'R':'L');if(o.over)o.over(c)})}

/* ---------- ФОНЫ (рисуются один раз) ---------- */
const FY=1130,cache={};
function cloud(c,x,y,s,col='#fff7e4'){at(c,x,y,s,0,c=>{const p=[[-150,20],[-120,-50],[-50,-60],[-10,-120],[70,-100],[100,-45],[160,-30],[170,25],[0,40]];sh(c,spl(p,1),col,0);c.save();c.beginPath();spl(p,1)(c);c.clip();c.fillStyle='rgba(120,130,170,.18)';c.beginPath();c.ellipse(-30,60,190,62,0,0,TAU);c.fill();c.restore();sh(c,spl(p,1),0,5,'rgba(70,60,80,.55)')})}
function pine(c,x,y,s,col='#3f6b4a'){at(c,x,y,s,0,c=>{sh(c,c=>c.rect(-9,-30,18,40),'#5a3c26',5);for(let i=0;i<3;i++)sh(c,poly(-70+i*15,-20-i*50,0,-120-i*50,70-i*15,-20-i*50),shade(col,i*.09),6)})}
function planks(c,x,y,w,h,col,step,r,vert){for(let i=0;i<(vert?w:h);i+=step){c.fillStyle=shade(col,(r()-.5)*.16);const b=vert?[x+i,y,step,h]:[x,y+i,w,step];c.fillRect(...b);c.strokeStyle='rgba(35,18,12,.6)';c.lineWidth=5;c.strokeRect(...b);for(let j=0;j<5;j++){c.strokeStyle='rgba(40,20,10,.16)';c.lineWidth=3;c.beginPath();if(vert){const px=x+i+r()*step,py=y+r()*h;c.moveTo(px,py);c.lineTo(px,py+120)}else{const px=x+r()*w,py=y+i+r()*step;c.moveTo(px,py);c.lineTo(px+140,py)}c.stroke()}}}
function bricks(c,x,y,w,h,col,bw,bh,r){c.fillStyle=shade(col,-.4);c.fillRect(x,y,w,h);c.save();c.beginPath();c.rect(x,y,w,h);c.clip();for(let j=0;j*bh<h;j++)for(let i=-1;i*bw<w;i++){const k=shade(col,(r()-.5)*.22),a=x+i*bw+(j%2)*bw/2+3,b=y+j*bh+3;c.fillStyle=k;c.beginPath();c.roundRect(a,b,bw-6,bh-6,7);c.fill();c.fillStyle='rgba(255,255,255,.1)';c.fillRect(a+6,b+5,bw-22,5);if(r()<.2){c.fillStyle='rgba(30,10,10,.12)';c.fillRect(a+10,b+bh*.55,bw*.5,4)}}c.restore()}
function floorT(c,col,r){const y=FY,h=900;c.save();c.beginPath();c.rect(-200,y,1500,h);c.clip();let yy=y,hh=46;for(let j=0;yy<y+h;j++){const n=9,k0=(yy-y)/h,k1=(yy+hh-y)/h,X=(i,k)=>540+(i-n/2)*(150+k*230);for(let i=-4;i<n+4;i++){const f=(i+j)%2?col:shade(col,-.17);sh(c,poly(X(i,k0),yy,X(i+1,k0),yy,X(i+1,k1),yy+hh,X(i,k1),yy+hh),f,4,'rgba(35,18,12,.5)')}yy+=hh;hh*=1.28}c.restore()}
function floorP(c,col,r){c.save();c.beginPath();c.rect(-200,FY,1500,900);c.clip();for(let i=-14;i<15;i++){const a=540+i*105,b=540+(i+1)*105,a2=540+i*300,b2=540+(i+1)*300;sh(c,poly(a,FY,b,FY,b2,2040,a2,2040),shade(col,(r()-.5)*.18),5,'rgba(35,18,12,.55)')}c.restore()}
const ITEMS={
 window(c,x,y,n){sh(c,rr(x-105,y-160,210,320,10),'#6b4a30',8);const f=rr(x-86,y-141,172,282,6);sh(c,f,vg(c,y-140,y+140,n=='night'?'#16264c':'#9fd0ea',n=='night'?'#32477a':'#f7ecc4'),6);if(n=='snow'){for(let i=0;i<22;i++)sh(c,ell(x-76+(i*37%152),y-130+(i*61%262),6),'#fff',0)}sh(c,line(x,y-140,x,y+140),0,11,'#6b4a30');sh(c,line(x-86,y,x+86,y),0,11,'#6b4a30');sh(c,rr(x-122,y+150,244,26,6),'#7d5839',7)},
 shelf(c,x,y){const r=rng(x);sh(c,rr(x-150,y-10,300,24,4),'#7a5233',7);const k=['#a8483c','#4d7a86','#c9973a','#6f8f58','#7a5a8a'];let p=x-135;while(p<x+110){const w=26+r()*18,h=70+r()*50,q=k[r()*5|0];if(r()<.6)sh(c,rr(p,y-10-h,w,h,3),q,6),sh(c,line(p+6,y-h+8,p+w-6,y-h+8),0,4,'#f1d98b');else{sh(c,rr(p,y-64,w+6,54,8),'rgba(205,228,220,.9)',6);c.fillStyle=q;c.fillRect(p+4,y-40,w-2,26);sh(c,rr(p+6,y-78,w-6,16,3),'#7a5233',5)}p+=w+10}},
 picture(c,x,y){sh(c,rr(x-90,y-110,180,220,6),'#c9973a',8);sh(c,rr(x-68,y-88,136,176,3),'#4b5f58',6);sh(c,ell(x,y-20,34,38),'#f4e6c8',5);sh(c,spl([[x-56,y+86],[x-34,y+30],[x+34,y+30],[x+56,y+86]]),'#2b2b38',5)},
 fireplace(c,x,y){sh(c,c=>c.rect(x-170,FY-360,340,360),'#9c8a7a',8);bricks(c,x-165,FY-355,330,350,'#a2917f',82,50,rng(3));sh(c,c=>{c.moveTo(x-105,FY);c.lineTo(x-105,FY-180);c.quadraticCurveTo(x,FY-270,x+105,FY-180);c.lineTo(x+105,FY)},'#22130f',8);glow(c,x,FY-60,130,'#ff8a2a',.9);sh(c,spl([[x-60,FY-5],[x-52,FY-80],[x-24,FY-60],[x,FY-140],[x+22,FY-60],[x+50,FY-90],[x+60,FY-5]],1),'#ff8d2b',5);sh(c,spl([[x-28,FY-5],[x,FY-80],[x+28,FY-5]],1),'#ffdf70',0);sh(c,rr(x-200,FY-385,400,34,6),'#6b4a30',8)},
 lamp(c,x,y){sh(c,line(x,-100,x,y-50),0,7);sh(c,c=>{c.moveTo(x-80,y);c.quadraticCurveTo(x-60,y-66,x,y-66);c.quadraticCurveTo(x+60,y-66,x+80,y);c.closePath()},'#3f7a5c',8);sh(c,ell(x,y+6,24),'#fff3b0',5);glow(c,x,y+10,330,'#ffe9a0',.55)},
 curtain(c,x){for(let i=0;i<5;i++)sh(c,c=>{c.moveTo(x+i*56,-100);c.quadraticCurveTo(x+i*56+18,500,x+i*56-4,FY+20);c.lineTo(x+i*56+56,FY+20);c.quadraticCurveTo(x+i*56+70,500,x+i*56+56,-100);c.closePath()},i%2?'#b4231f':'#9a1a1c',7)},
 clock(c,x,y){sh(c,ell(x,y,68),'#7a5233',8);sh(c,ell(x,y,53),'#f8f0da',5);for(let i=0;i<12;i++)sh(c,ell(x+Math.sin(i/6*Math.PI)*42,y+Math.cos(i/6*Math.PI)*42,4),INK,0);sh(c,line(x,y,x,y-34),0,6);sh(c,line(x,y,x+24,y+10),0,6)},
 map(c,x,y){sh(c,rr(x-140,y-100,280,200,4),'#ecdcae',8);sh(c,spl([[x-100,y-30],[x-40,y-66],[x+10,y-30],[x-20,y+30],[x-80,y+40]],1),'#9fb77c',5);sh(c,spl([[x+40,y-50],[x+100,y-40],[x+90,y+40],[x+50,y+50]],1),'#c9a35c',5)},
 cross(c,x,y){sh(c,ell(x,y,62),'#f8f4e6',7);sh(c,line(x,y-32,x,y+32),0,24,'#cf2f2f');sh(c,line(x-32,y,x+32,y),0,24,'#cf2f2f')},
 cabinet(c,x){sh(c,rr(x-140,FY-520,280,530,8),'#dfe5dc',8);for(let j=0;j<3;j++){sh(c,rr(x-120,FY-500+j*160,240,140,4),'#a9c9cc',6);const r=rng(j+x);for(let i=0;i<5;i++)sh(c,rr(x-108+i*46,FY-430+j*160+10,34,58,8),['#8a5a2e','#5d8a6a','#e8e2cc','#4d6f9a'][r()*4|0],5)}},
 stove(c,x){sh(c,line(x+50,FY-300,x+50,-100),0,44);sh(c,line(x+50,FY-300,x+50,-100),0,30,'#57555e');sh(c,rr(x-110,FY-310,240,320,14),'#4a4850',9);sh(c,rr(x-60,FY-220,140,110,8),'#ff8d2b',8);glow(c,x+10,FY-165,170,'#ff9a3a',.7)}
};
function room(c,o){const r=rng(7),w=o.wall||'#b9a68c';
 if(o.type=='plank')planks(c,-120,-100,1320,FY+100,w,74,r,1);else if(o.type=='brick')bricks(c,-120,-100,1320,FY+100,w,120,58,r);else if(o.type=='stone')bricks(c,-120,-100,1320,FY+100,w,190,96,r);
 else{c.fillStyle=w;c.fillRect(-120,-100,1320,FY+100);if(o.type=='tile'){c.strokeStyle='rgba(60,80,80,.28)';c.lineWidth=4;for(let i=-120;i<1200;i+=92){c.strokeRect(i,520,92,700);}for(let j=520;j<FY;j+=92){c.beginPath();c.moveTo(-120,j);c.lineTo(1200,j);c.stroke()}sh(c,line(-120,520,1200,520),0,16,shade(w,-.35))}else for(let i=-120;i<1200;i+=130){c.fillStyle='rgba(60,25,25,.1)';c.fillRect(i,-100,60,FY+100);for(let j=-60;j<FY;j+=170)at(c,i+95,j+(i%260?0:85),1,0,c=>sh(c,spl([[0,-26],[16,0],[0,26],[-16,0]],1),'rgba(255,230,170,.3)',0))}}
 (o.floor=='plank'?floorP:floorT)(c,o.fcol||'#a9794f',r);sh(c,c=>c.rect(-140,FY-26,1400,30),shade(o.fcol||'#a9794f',-.35),7);
 for(const[n,x,y,a]of o.items||[])ITEMS[n](c,x,y,a);
 // луч света
 if(!o.dark){c.save();c.globalAlpha=.17;c.fillStyle=hg(c,0,1100,'#fff3b8','rgba(255,240,180,0)');poly(100,-100,420,-100,1000,1500,430,1500)(c.beginPath()||c);c.fill();c.restore()}else{c.fillStyle='rgba(24,14,50,.38)';c.fillRect(-120,-100,1400,2200)}}
function sky(c,a,b){c.fillStyle=vg(c,-100,FY,a,b);c.fillRect(-120,-100,1400,FY+200)}
const BG={
 rail(c){const r=rng(5);sky(c,'#7fbfe6','#fbeec2');cloud(c,820,330,1.8);cloud(c,190,560,1.2);cloud(c,520,760,.9);
  sh(c,spl([[-160,1000],[60,820],[260,900],[480,760],[720,900],[980,790],[1260,960],[1260,1300],[-160,1300]],1),'#9db98a',6);for(let i=0;i<13;i++)pine(c,-60+i*98+r()*30,1080+r()*20,.8+r()*.5);
  sh(c,poly(-160,700,60,730,130,820,200,860,215,1000,300,1160,-160,1160),'#a59684',9);[[-60,760,40,900],[80,820,60,1000],[150,900,200,1080]].forEach(p=>sh(c,line(...p),0,6,'#6f6253'));
  c.fillStyle=vg(c,FY,2000,'#c79a62','#8d6236');c.fillRect(-160,FY-6,1500,1000);sh(c,line(-160,FY,1260,FY),0,7);
  for(let i=0;i<60;i++)sh(c,ell(-100+r()*1300,FY+30+r()*760,6+r()*18,4+r()*8),shade('#a57a4a',(r()-.5)*.4),4,'rgba(40,20,10,.5)');
  for(let i=0;i<9;i++)sh(c,poly(-160+i*170,1660,-40+i*170,1660,-60+i*170,1710,-190+i*170,1710),'#6a452a',6);[1665,1700].forEach(y=>{sh(c,line(-160,y,1260,y),0,18);sh(c,line(-160,y-2,1260,y-2),0,8,'#aab3bb')})},
 snow(c){const r=rng(9);sky(c,'#5c86b8','#dbeaf2');cloud(c,260,360,1.6,'#e9f1f7');cloud(c,880,560,1.3,'#e9f1f7');
  sh(c,poly(-160,1000,80,760,190,850,330,680,520,960,700,820,860,900,1010,730,1260,1000,1260,1200,-160,1200),'#a9c9dd',8);sh(c,poly(330,680,250,790,330,770,370,830,420,800),'#fff',5);sh(c,poly(1010,730,930,820,1010,800,1080,840),'#fff',5);
  c.fillStyle=vg(c,FY,2000,'#f6fbff','#a9c5db');c.fillRect(-160,FY-6,1500,1000);sh(c,line(-160,FY,1260,FY),0,7,'#54718c');for(let i=0;i<26;i++){const x=r()*1200-60,y=FY+40+r()*760;sh(c,c=>{c.moveTo(x,y);c.quadraticCurveTo(x+70,y-16,x+150,y)},0,5,'rgba(90,125,160,.5)')}
  at(c,760,FY+30,1,0,c=>{sh(c,rr(-260,-270,520,270,8),'#b5502f',9);planks(c,-255,-265,510,260,'#c2583a',52,rng(2),1);sh(c,poly(-310,-260,-230,-390,230,-390,310,-260),'#eef6fb',9);sh(c,rr(-50,-190,110,190,6),'#5a3626',8);sh(c,rr(-210,-190,110,100,6),'#ffdf86',8);sh(c,rr(110,-190,100,100,6),'#ffdf86',8);sh(c,line(-160,-390,-160,-470),0,20);sh(c,line(290,-260,290,-620),0,10);sh(c,poly(290,-615,400,-585,290,-550),'#d8322e',7)})},
 street(c){const r=rng(4);sky(c,'#8d9a8f','#e6d9a6');for(let i=0;i<4;i++){const x=-140+i*340,h=820+(i*137%200),k=['#9c5a45','#8a6a55','#a86a4c','#7d5a52'][i];sh(c,c=>c.rect(x,FY-h,340,h),k,9);bricks(c,x+4,FY-h+4,332,h-8,k,76,38,r);sh(c,poly(x-14,FY-h,x+40,FY-h-120,x+300,FY-h-120,x+354,FY-h),'#54474c',9);sh(c,c=>c.rect(x+60,FY-h-210,56,100),'#8a5140',7);
   for(let a=0;a<2;a++)for(let b=0;b<3;b++){const wx=x+50+a*140,wy=FY-h+70+b*200;if(wy>FY-260)continue;sh(c,rr(wx,wy,96,130,4),(a+b+i)%3?'#40505c':'#f4cf78',8,'#2b1a18');sh(c,line(wx+48,wy,wx+48,wy+130),0,6,'#e9ddc2');sh(c,line(wx,wy+62,wx+96,wy+62),0,6,'#e9ddc2')}sh(c,rr(x+110,FY-220,120,226,[50,50,0,0]),['#2f5a4d','#5a2f3a','#33476a','#6a4a2a'][i],8);sh(c,ell(x+205,FY-100,7),'#e2b43c',4)}
  c.fillStyle=vg(c,FY,1950,'#9a9184','#5d554f');c.fillRect(-160,FY,1500,1000);let y=FY+10,h=26;for(let j=0;y<2050;j++){for(let i=-1;i<13;i++)sh(c,rr(-160+i*110+(j%2)*55,y,104,h-5,h/3),shade('#8d857a',(r()-.5)*.25),4,'rgba(30,20,20,.55)');y+=h;h*=1.13}
  sh(c,line(-160,FY+4,1260,FY+4),0,12);c.fillStyle=vg(c,300,1200,'rgba(220,205,150,.05)','rgba(220,205,150,.28)');c.fillRect(-160,200,1500,1000)},
 fort(c){const r=rng(6);sky(c,'#79b6dc','#fdeec0');cloud(c,300,380,1.7);cloud(c,880,620,1.1);sh(c,c=>c.rect(-160,930,1500,220),'#5f9fc0',7);for(let i=0;i<14;i++){const x=-100+r()*1200,y=950+r()*140;sh(c,line(x,y,x+70,y),0,5,'rgba(255,255,255,.5)')}
  for(let i=0;i<9;i++)pine(c,-80+i*60,960,.9+r()*.5);for(let i=0;i<12;i++){const x=620+i*54;sh(c,poly(x,1150,x,770,x+27,725,x+54,770,x+54,1150),shade('#8a623c',(r()-.5)*.2),7)}sh(c,line(820,725,820,440),0,12);sh(c,c=>c.rect(824,446,230,140),'#f3ead2',7);for(let i=0;i<4;i++)sh(c,c=>c.rect(828,464+i*36,222,16),'#c2352f',0);sh(c,c=>c.rect(824,446,96,76),'#2f4d86',5);
  c.fillStyle=vg(c,FY,2000,'#a8b46a','#6f7a3e');c.fillRect(-160,FY,1500,1000);sh(c,line(-160,FY,1260,FY),0,7);for(let i=0;i<50;i++){const x=-100+r()*1250,y=FY+30+r()*750;sh(c,line(x-10,y-20,x,y,x+4,y-26),0,5,'#59662f')}},
 field(c){const r=rng(6);sky(c,'#79b6dc','#fdeec0');cloud(c,300,380,1.7);cloud(c,880,600,1.2);sh(c,spl([[-160,1010],[120,880],[420,980],[720,860],[1000,960],[1260,880],[1260,1300],[-160,1300]],1),'#8fae6a',7);for(let i=0;i<9;i++)pine(c,-60+i*145+r()*40,1100,.7+r()*.5);c.fillStyle=vg(c,FY,2000,'#a8b46a','#6f7a3e');c.fillRect(-160,FY,1500,1000);sh(c,line(-160,FY,1260,FY),0,7);for(let i=0;i<50;i++){const x=-100+r()*1250,y=FY+30+r()*750;sh(c,line(x-10,y-20,x,y,x+4,y-26),0,5,'#59662f')}},
 snowtown(c){BG.fort(c);c.save();c.beginPath();c.rect(-160,FY-6,1500,1000);c.clip();c.fillStyle=vg(c,FY,2000,'#f6fbff','#b5cde0');c.fillRect(-160,FY-6,1500,1000);c.restore();sh(c,line(-160,FY-6,1260,FY-6),0,7);const r=rng(5);for(let i=0;i<90;i++)sh(c,ell(-100+r()*1300,r()*1900,5+r()*8),'#fff',0)},
 dream(c){c.fillStyle=vg(c,-100,2000,'#f7c948','#fdeeb0');c.fillRect(-160,-100,1500,2200);c.save();c.globalAlpha=.25;for(let i=0;i<16;i+=2){const a=i/16*TAU,b=(i+1)/16*TAU;c.fillStyle='#fff';c.beginPath();c.moveTo(540,900);c.lineTo(540+2000*Math.cos(a),900+2000*Math.sin(a));c.lineTo(540+2000*Math.cos(b),900+2000*Math.sin(b));c.fill()}c.restore();cloud(c,140,330,1.3);cloud(c,900,240,1.5);cloud(c,960,1500,1.4);cloud(c,120,1620,1.5)},
 stage(c){const r=rng(3);c.fillStyle='#16284f';c.fillRect(-160,-100,1500,2200);for(let i=0;i<13;i++)sh(c,c=>{const x=-130+i*105;c.moveTo(x,-100);c.quadraticCurveTo(x+24,500,x,FY);c.lineTo(x+105,FY);c.quadraticCurveTo(x+129,500,x+105,-100);c.closePath()},i%2?'#24448a':'#1c3672',6);floorP(c,'#a86f3a',r);sh(c,c=>c.rect(-160,FY-20,1500,28),'#d9a22e',7);[230,850].forEach(x=>{sh(c,rr(x-70,FY-170,140,190,8),'#e8e0cc',8);for(let i=0;i<9;i++)sh(c,ell(x-60+i*15,FY-190-(i%3)*24,22),['#e2574c','#f2c14e','#fff'][i%3],5)});glow(c,540,700,760,'#ffe9a0',.5)},
 ward:c=>room(c,{type:'tile',wall:'#c8d8cc',fcol:'#8fa79c',items:[['window',250,330],['cabinet',900],['cross',620,300]]}),
 lab:c=>room(c,{type:'tile',wall:'#d9d3b8',fcol:'#9c7f62',items:[['shelf',260,390],['window',820,330],['clock',540,260]]}),
 office:c=>room(c,{type:'paper',wall:'#7f4a42',floor:'plank',fcol:'#8a5a36',items:[['picture',250,380],['shelf',800,440],['clock',540,250],['curtain',980]]}),
 cabin:c=>room(c,{type:'plank',wall:'#a8774c',floor:'plank',fcol:'#7d5534',items:[['window',250,400,'snow'],['shelf',790,400],['stove',960]]}),
 polar:c=>room(c,{type:'plank',wall:'#c79a66',floor:'plank',fcol:'#8a6240',items:[['window',230,380,'snow'],['map',800,360],['lamp',520,330]]}),
 polarN:c=>room(c,{type:'plank',wall:'#a87d52',floor:'plank',fcol:'#6f4d31',dark:1,items:[['window',230,380,'night'],['map',860,360],['lamp',520,330]]}),
 post:c=>room(c,{type:'plank',wall:'#9a6b42',floor:'plank',fcol:'#7a5232',items:[['shelf',260,380],['shelf',800,340],['shelf',800,600],['fireplace',180]]}),
 xray:c=>room(c,{type:'tile',wall:'#5f7480',fcol:'#54606c',dark:1,items:[['cabinet',170],['clock',560,260]]}),
 home:c=>room(c,{type:'paper',wall:'#86a08c',floor:'plank',fcol:'#a5774c',items:[['window',250,380],['picture',800,400],['clock',540,250]]}),
 parlor:c=>room(c,{type:'paper',wall:'#4f6a72',floor:'plank',fcol:'#7a5232',items:[['picture',800,400],['window',500,360],['fireplace',170]]}),
 hold:c=>room(c,{type:'plank',wall:'#8a5f3c',floor:'plank',fcol:'#6a482c',dark:1,items:[['lamp',540,330]]}),
 deck(c){const r=rng(14);sky(c,'#6fb4df','#fbeecb');cloud(c,220,360,1.7);cloud(c,860,560,1.3);sh(c,c=>c.rect(-160,900,1500,300),'#3f86a8',8);for(let i=0;i<26;i++){const x=-120+r()*1250,y=920+r()*190;sh(c,spl([[x,y],[x+22,y-10],[x+44,y],[x+66,y-10],[x+88,y]]),0,5,'rgba(255,255,255,.55)')}sh(c,line(880,-100,880,FY),0,58);sh(c,line(880,-100,880,FY),0,42,'#8a5a36');sh(c,c=>{c.moveTo(560,40);c.quadraticCurveTo(470,330,540,600);c.lineTo(1200,600);c.quadraticCurveTo(1130,330,1200,40);c.closePath()},'#f5ecd4',9);sh(c,line(520,34,1240,34),0,24);sh(c,line(520,606,1240,606),0,24);for(let i=0;i<12;i++)sh(c,rr(-130+i*118,960,26,180,8),'#a87446',7);sh(c,rr(-180,930,1560,40,8),'#7a4e2d',9);floorP(c,'#b98a58',r);sh(c,line(-160,FY,1260,FY),0,9)},
 blue(c){c.fillStyle=vg(c,-100,2050,'#1d3a6b','#1c3764','#0c1830','#070e1d');c.fillRect(-160,-100,1500,2200);glow(c,540,760,820,'#3f73bd',.75)}
};
function bg(n){if(cache[n])return cache[n];const k=createCanvas(1320,2140),c=k.getContext('2d');c.translate(120,100);BG[n](c);return cache[n]=k}
const drawBg=(c,n)=>c.drawImage(bg(n),-120,-100);
function dust(c,t){const r=rng(11);for(let i=0;i<46;i++){const x=(r()*1080+Math.sin(t*.5+i)*18),y=((r()*1920-t*(10+r()*22))%1920+1920)%1920,a=.2+.5*Math.abs(Math.sin(t*1.2+i));c.fillStyle=`rgba(190,215,255,${a})`;c.beginPath();c.arc(x,y,2+r()*4,0,TAU);c.fill()}}

/* ---------- РЕКВИЗИТ ---------- */
const X={
 // ладонь пальцами вверх; o.col, o.bones — рентген, o.ring
 hand(c,o={}){const F=[[-78,-60,-112,-230,42],[-28,-80,-40,-300,46],[28,-80,34,-310,46],[80,-56,108,-250,42]],T=[-90,60,-190,-50,50],col=o.col||'#eec09b';const P=rr(-106,-90,212,240,60),A=poly(-66,120,66,120,74,420,-74,420);
  if(o.bones){c.save();c.globalAlpha*=.42}[1,0].forEach(k=>{const z=k?26:0,q=k?INK:col;if(o.bones&&k)return;sh(c,A,q,z,q);sh(c,P,q,z,q);[...F,T].forEach(a=>sh(c,line(...a.slice(0,4)),0,a[4]+z+14,q))});if(o.bones)c.restore();
  if(o.bones){const b='#eef8fb',B=(x0,y0,x1,y1,w)=>{sh(c,line(x0,y0,x1,y1),0,w,b);[[x0,y0],[x1,y1]].forEach(e=>sh(c,ell(...e,w*.8),b,0))};[...F,T].forEach(a=>{const[x0,y0,x1,y1]=a;B(x0*.55,90,x0*.95,y0+6,15);[0,.42,.74].forEach((u,i)=>{const v=[.36,.68,.97][i];B(lerp(x0,x1,u+.05),lerp(y0,y1,u+.05),lerp(x0,x1,v),lerp(y0,y1,v),12-i*2)})});for(let i=0;i<7;i++)sh(c,ell(-48+i%4*32,112+(i>3)*32,17),b,0);B(-28,180,-34,410,24);B(30,180,34,410,20)}
  if(o.ring)sh(c,ell(89,-125,37,17,.15),o.bones?'#fff':'#e2b43c',o.bones?0:7)},
 dog(c,t,o={}){const k=o.col||'#9a6a42',m=o.mad,w=Math.sin(t*(m?16:8));[-70,-38,52,84].forEach((x,i)=>sh(c,line(x,40,x+(m?w*14*(i%2?1:-1):0),128),0,32));[-70,-38,52,84].forEach((x,i)=>sh(c,line(x,40,x+(m?w*14*(i%2?1:-1):0),126),0,18,k));sh(c,spl([[-104,-10],[-150,-60],[-160-w*6,-110]]),0,32);sh(c,spl([[-104,-10],[-150,-60],[-160-w*6,-110]]),0,18,k);sh(c,spl([[-116,0],[-90,-52],[20,-50],[104,-62],[116,20],[40,58],[-80,54]],1),k,8);sh(c,ell(128,-86,62,56),k,8);sh(c,rr(150,-92,86,52,22),shade(k,.2),8);sh(c,ell(232,-82,13),INK,0);sh(c,spl([[86,-120],[58,-150],[44,-60],[80,-56]],1),shade(k,-.3),7);if(m){sh(c,poly(160,-46,232,-46,222,-14,164,-14),'#7c1f28',6);[168,188,208].forEach(x=>sh(c,poly(x,-46,x+14,-46,x+7,-28),'#fff',3));for(let i=0;i<5;i++)sh(c,ell(172+i*14,-10+(t*60+i*23)%40,9),'#fff',3);sh(c,line(116,-118,150,-104),0,8);sh(c,ell(138,-94,9),'#e33a2e',5)}else{sh(c,ell(140,-98,8),INK,0);sh(c,c=>c.arc(190,-52,14,.2,2.6),0,6)}},
 cow(c,t,o={}){const k=o.col||'#a5603a';[-96,-56,60,100].forEach(x=>{sh(c,line(x,40,x,150),0,40);sh(c,line(x,40,x,146),0,24,k)});sh(c,ell(20,62,40,26),'#f0b0a8',7);at(c,-138,-30,1,Math.sin(t*3)*.15,c=>{sh(c,spl([[0,0],[-26,50],[-16,100]]),0,10);sh(c,ell(-16,108,12,18),INK,0)});const f=rr(-146,-76,292,140,56);sh(c,f,k,9);c.save();c.beginPath();f(c);c.clip();sh(c,ell(-40,-30,60,36,.3),'#fbf3e2',0);sh(c,ell(80,40,50,30,-.4),'#fbf3e2',0);c.restore();at(c,166,-84,1,Math.sin(t*2)*.04,c=>{[-1,1].forEach(d=>{sh(c,spl([[d*34,-44],[d*62,-62],[d*58,-92]]),0,18);sh(c,spl([[d*34,-44],[d*62,-62],[d*58,-92]]),0,8,'#f3e6c4');sh(c,ell(d*66,-24,26,13,d*.3),k,7)});sh(c,ell(0,0,54,62),k,9);sh(c,ell(0,-20,14,30),'#fbf3e2',0);sh(c,ell(0,38,46,30),'#f0b8ae',8);[-16,16].forEach(x=>{sh(c,ell(x,36,5,7),INK,0);sh(c,ell(x*1.4,-12,13,15),'#fff',5);sh(c,ell(x*1.4+3,-10,5),INK,0)})})},
 mosq(c,t,o={}){const w=Math.sin(t*50)*.35;[-1,1].forEach(d=>at(c,0,-20,1,d*(.7+w),c=>sh(c,ell(0,-74,22,70),'rgba(215,235,250,.8)',6)));[-50,-24,4,30].forEach((x,i)=>sh(c,line(x*.5,10,x*1.3-10,50,x*1.5,104),0,7));const b=spl([[10,-10],[-50,-6],[-120,26],[-130,44],[-60,34],[8,22]],1);sh(c,b,o.full?'#c22f2a':'#6a5a52',8);if(!o.full)[-40,-70,-98].forEach(x=>sh(c,line(x,-4-x*.13,x-4,34),0,6,'#e8dccb'));sh(c,ell(22,2,30,26),'#54463f',8);sh(c,line(66,16,128,72),0,8);sh(c,ell(58,6,24),'#54463f',8);sh(c,ell(66,-2,11),'#fff',5);sh(c,ell(68,0,5),INK,0)},
 rabbit(c,t){[-1,1].forEach(d=>{at(c,70+d*16,-90,1,d*.16+Math.sin(t*3)*.05,c=>{sh(c,ell(0,-60,20,70),'#f4efe6',8);sh(c,ell(0,-56,8,46),'#eab0ae',0)})});sh(c,ell(0,0,108,74),'#f4efe6',9);sh(c,ell(-104,10,26),'#fff',7);sh(c,ell(84,-50,58,52),'#f4efe6',8);sh(c,ell(104,-60,7),INK,0);sh(c,ell(138,-44,8),'#e58f8d',5);[-50,50].forEach(x=>sh(c,ell(x,70,36,16),'#f4efe6',7))},
 lemon(c,col='#ffd93a'){sh(c,spl([[-76,0],[-50,-40],[0,-52],[50,-40],[78,-2],[50,40],[0,52],[-50,40]],1),col,8);sh(c,ell(-20,-22,20,9,-.5),'#fff',0);sh(c,spl([[10,-52],[40,-88],[70,-70],[36,-52]],1),'#5f9a4a',6)},
 orange(c){sh(c,ell(0,0,56),'#f58f2a',8);sh(c,ell(-18,-22,16,9,-.5),'#ffd9a0',0);sh(c,spl([[4,-54],[30,-84],[56,-66],[26,-50]],1),'#5f9a4a',6)},
 ship(c,t){c.save();c.rotate(Math.sin(t*1.6)*.04);[-150,0,150].forEach((x,i)=>{sh(c,line(x,-20,x,-420+Math.abs(x)*.4),0,16);[0,1].forEach(j=>sh(c,c=>{const y=-370+j*160+Math.abs(x)*.4,w=62+j*14;c.moveTo(x-w,y);c.lineTo(x+w,y);c.quadraticCurveTo(x+w+26,y+70,x+w,y+132);c.lineTo(x-w,y+132);c.quadraticCurveTo(x-w+26,y+70,x-w,y)},'#f6eeda',7))});sh(c,line(230,-10,350,-90),0,16);sh(c,c=>{c.moveTo(-290,-60);c.lineTo(-220,-20);c.lineTo(250,-20);c.quadraticCurveTo(220,110,150,120);c.lineTo(-210,120);c.quadraticCurveTo(-270,60,-290,-60)},'#8a5a36',10);sh(c,line(-262,30,230,30),0,24,'#e2b43c');for(let i=0;i<7;i++)sh(c,rr(-216+i*62,18,26,26,3),INK,0);c.restore()},
 // больной в кровати: голова справа
 patient(c,t,o={}){at(c,640,1180,1,0,c=>man(c,{x:180,y:200,s:1.6,dir:-1,noLegs:1,rot:.12,e:'sad',body:'gown',col:'#eef0ea',...o},t));X.bed(c,560,1500,o.bed||'#3a4a6a',1.25)},
 bed(c,x,y,col='#b9342c',s=1){at(c,x,y,s,0,c=>{sh(c,rr(300,-420,46,430,12),'#6b4327',9);sh(c,rr(-400,-150,720,90,8),'#7a4e2d',9);sh(c,line(-380,-60,-380,10),0,30);sh(c,rr(150,-300,150,150,30),'#fffdf0',8);const f=spl([[-400,-120],[-400,-230],[-250,-255],[-60,-270],[90,-250],[180,-215],[190,-90],[-100,-80],[-390,-85]],1);sh(c,f,col,9);hatch(c,f,[-420,-280,640,220]);sh(c,spl([[90,-250],[180,-215],[190,-90],[130,-86],[118,-180]],1),'#fbf6e4',7);sh(c,line(-240,-250,-262,-100),0,5,shade(col,-.4));sh(c,line(-60,-262,-90,-100),0,5,shade(col,-.4))})},
 table(c,x,y,w=360,col='#8a5a36'){sh(c,line(x-w/2+26,y,x-w/2+26,y+230),0,26);sh(c,line(x+w/2-26,y,x+w/2-26,y+230),0,26);sh(c,line(x-w/2+26,y,x-w/2+26,y+226),0,13,col);sh(c,line(x+w/2-26,y,x+w/2-26,y+226),0,13,col);sh(c,rr(x-w/2,y-14,w,38,6),col,8)},
 rod(c,L=430,s=1){at(c,0,0,s,0,c=>{sh(c,poly(-L/2,0,-L/2+110,-17,L/2,-17,L/2,17,-L/2+110,17),metal(c,-17,17),7);sh(c,line(-L/2+120,-8,L/2-14,-8),0,4,'#fff')})},
 beaker(c,col='#8bc34a',lv=.6){const f=poly(-46,-80,46,-80,40,60,-40,60);c.save();c.beginPath();f(c);c.clip();c.fillStyle=col;c.fillRect(-60,60-140*lv,120,200);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(-60,60-140*lv,120,9);c.restore();sh(c,f,'rgba(220,240,250,.28)',7);sh(c,line(-28,-60,-25,30),0,6,'rgba(255,255,255,.8)')},
 bottle(c,col='#7a9f5a'){sh(c,c=>{c.moveTo(-14,-70);c.lineTo(-14,-34);c.quadraticCurveTo(-36,-20,-36,0);c.lineTo(-36,64);c.lineTo(36,64);c.lineTo(36,0);c.quadraticCurveTo(36,-20,14,-34);c.lineTo(14,-70);c.closePath()},col,7);sh(c,rr(-16,-90,32,24,5),'#8a5a36',6);sh(c,rr(-26,2,52,38,3),'#f8f0da',5)},
 mug(c,col='#e0a33a'){sh(c,c=>c.arc(36,0,24,-1.3,1.3),0,12);sh(c,rr(-38,-42,74,86,8),col,8);sh(c,spl([[-44,-40],[-30,-62],[-6,-56],[14,-66],[42,-44],[20,-32],[-20,-30]],1),'#fffdf0',6)},
 germ(c,t,col='#4fb58a',e='ok'){const w=Math.sin(t*6)*.06;c.save();c.rotate(w);for(let i=0;i<16;i++){const a=i/16*TAU,k=1+.06*Math.sin(t*9+i);sh(c,line(Math.cos(a)*50*k,Math.sin(a)*40*k,Math.cos(a)*72*k,Math.sin(a)*60*k),0,7,shade(col,-.45))}sh(c,ell(0,0,56,46),col,7);sh(c,ell(-18,-20,14,8,-.5),shade(col,.45),0);[-17,17].forEach(x=>{sh(c,ell(x,-4,13,14),'#fff',5);sh(c,ell(x+3,-2,5,6),INK,0)});sh(c,e=='bad'?c=>c.arc(0,30,12,Math.PI+.3,-.3):c=>c.arc(0,14,14,.2,Math.PI-.2),0,6);if(e=='evil'){sh(c,line(-32,-28,-8,-18),0,7);sh(c,line(32,-28,8,-18),0,7)}c.restore()},
 helico(c,t,col='#58b89a',f=1){for(let i=0;i<4;i++){c.beginPath();for(let k=0;k<=20;k++){const x=95+k*6.5,y=(i-1.5)*13+Math.sin(k*.55-t*14*f+i)*13*(k/14);k?c.lineTo(x,y):c.moveTo(x,y)}c.lineWidth=6;c.strokeStyle=shade(col,-.45);c.stroke()}const p=[];for(let k=0;k<=14;k++)p.push([-105+k*15,Math.sin(k*.75-t*3*f)*20]);sh(c,spl(p),0,62);sh(c,spl(p),0,48,col);sh(c,spl(p.map(q=>[q[0],q[1]-12])),0,8,shade(col,.45));const[hx,hy]=p[1];[-12,16].forEach(d=>{sh(c,ell(hx+d,hy-2,11),'#fff',5);sh(c,ell(hx+d-3,hy,4),INK,0)});sh(c,c=>c.arc(hx+2,hy+12,7,.1,3),0,5)},
 pump(c,x,y,s=1,handle=1,t=0,flow=0){at(c,x,y,s,0,c=>{c.fillStyle='rgba(0,0,0,.28)';c.beginPath();c.ellipse(0,0,150,24,0,0,TAU);c.fill();if(handle)at(c,52,-330,1,flow?Math.sin(t*5)*.18:0,c=>{sh(c,c=>{c.moveTo(0,0);c.quadraticCurveTo(100,-20,120,190)},0,28);sh(c,c=>{c.moveTo(0,0);c.quadraticCurveTo(100,-20,120,190)},0,14,'#58616b')});sh(c,rr(-90,-34,180,40,8),'#6f6b66',9);sh(c,poly(-50,-34,-42,-380,42,-380,50,-34),hg(c,-50,50,'#39424d','#7d8a97','#313944'),9);[-90,-210,-330].forEach(q=>sh(c,rr(-58,q,116,24,6),'#515b66',7));sh(c,c=>{c.moveTo(-56,-380);c.quadraticCurveTo(0,-480,56,-380);c.closePath()},'#515b66',9);sh(c,ell(0,-440,16),'#e2b43c',7);sh(c,c=>{c.moveTo(-40,-270);c.quadraticCurveTo(-130,-280,-136,-200);c.lineTo(-100,-200);c.quadraticCurveTo(-96,-232,-40,-228);c.closePath()},'#515b66',8);if(flow){c.fillStyle='rgba(150,205,235,.85)';c.fillRect(-133,-196,30,180);for(let i=0;i<4;i++){const q=(t*2+i/4)%1;sh(c,ell(-118+(i%2?1:-1)*q*50,-20-Math.sin(q*3.1)*30,7),'#bfe6fa',3)}}})},
 bucket(c){sh(c,poly(-62,-90,62,-90,46,0,-46,0),'#8a5a36',8);sh(c,line(-58,-62,58,-62),0,9,'#59626c');sh(c,line(-50,-24,50,-24),0,9,'#59626c');sh(c,ell(0,-90,62,13),'#9ed4ec',7)},
 barrel(c,x,y,s=1){at(c,x,y,s,0,c=>{const f=c=>{c.moveTo(-80,0);c.quadraticCurveTo(-116,-110,-80,-220);c.lineTo(80,-220);c.quadraticCurveTo(116,-110,80,0);c.closePath()};sh(c,f,'#9a6336',9);hatch(c,f,[-110,-220,110,220]);[-1,0,1].forEach(i=>sh(c,line(i*42,-218,i*56,-110,i*42,-2),0,5));[-180,-44].forEach(y=>{sh(c,line(-92,y,92,y),0,22);sh(c,line(-92,y,92,y),0,11,'#6f7a85')})})},
 book(c,s=1,draw){at(c,0,0,s,0,c=>{sh(c,c=>{c.moveTo(0,-190);c.quadraticCurveTo(-180,-240,-330,-200);c.lineTo(-330,190);c.quadraticCurveTo(-180,160,0,210);c.quadraticCurveTo(180,160,330,190);c.lineTo(330,-200);c.quadraticCurveTo(180,-240,0,-190)},'#8a4a26',10);sh(c,c=>{c.moveTo(0,-180);c.quadraticCurveTo(-170,-226,-305,-188);c.lineTo(-305,165);c.quadraticCurveTo(-170,135,0,185);c.quadraticCurveTo(170,135,305,165);c.lineTo(305,-188);c.quadraticCurveTo(170,-226,0,-180)},'#f8ecc4',7);sh(c,line(0,-180,0,185),0,6);for(let i=0;i<11;i++)sh(c,line(45,-140+i*26,i%4==3?180:265,-150+i*26),0,6,'rgba(70,45,30,.6)');if(draw)draw(c);else for(let i=0;i<11;i++)sh(c,line(-265,-150+i*26,-45,-140+i*26),0,6,'rgba(70,45,30,.6)')})},
 medal(c,s=1,t=0){at(c,0,0,s,0,c=>{sh(c,poly(-60,-300,0,-300,30,-120,-20,-120),'#2f5fb0',7);sh(c,poly(60,-300,0,-300,-30,-120,20,-120),'#e2b43c',7);sh(c,ell(0,0,130),gold(c,-130,130),10);sh(c,ell(0,0,104),0,6,'#8a5a12');sh(c,ell(6,-26,38,42),'#b57d1e',5,'#8a5a12');sh(c,spl([[-58,72],[-34,22],[40,22],[64,72]]),'#b57d1e',5,'#8a5a12');X.star(c,-70,-70,46*(1+.25*Math.sin(t*6)))})},
 star(c,x,y,r,col='#fff'){at(c,x,y,1,0,c=>{glow(c,0,0,r*1.5,'#ffffff',.6);c.beginPath();for(let i=0;i<8;i++){const a=i/8*TAU,k=i%2?r*.16:r;c.lineTo(Math.sin(a)*k,-Math.cos(a)*k)}c.closePath();c.fillStyle=col;c.fill()})},
 boom(c,x,y,p,s=1){const k=back(seg(p,0,.25)),a=1-seg(p,.6,1);if(a<=0)return;at(c,x,y,s*k,p*.3,c=>{c.globalAlpha*=a;[['#e0452b',330,1],['#ff9a2e',245,2],['#ffe680',150,3]].forEach(([f,r,q])=>{const g=rng(q);sh(c,c=>{for(let i=0;i<28;i++){const b=i/28*TAU,z=i%2?r*.62:r*(.85+g()*.3);c.lineTo(Math.cos(b)*z,Math.sin(b)*z)}c.closePath()},f,q==1?11:0)})})},
 smoke(c,x,y,p,s=1,col='#c9bfb2'){const r=rng(8);for(let i=0;i<11;i++){const a=r()*TAU,d=(60+r()*260)*ease(p);c.save();c.globalAlpha*=(1-p)*.9;sh(c,ell(x+Math.cos(a)*d*s,y+Math.sin(a)*d*s*.7-p*120*s,(50+r()*60)*s*(.5+p)),col,6);c.restore()}},
 lines(c,x,y,r0,r1,n=14,col='#fff',lw=9){for(let i=0;i<n;i++){const a=i/n*TAU;sh(c,line(x+Math.cos(a)*r0,y+Math.sin(a)*r0,x+Math.cos(a)*r1,y+Math.sin(a)*r1),0,lw,col)}},
 arrow(c,x0,y0,x1,y1,col='#ffd23f',p=1){const a=Math.atan2(y1-y0,x1-x0),L=Math.hypot(x1-x0,y1-y0)*p;if(L<30)return;at(c,x0,y0,1,a,c=>{const f=poly(0,-13,L-52,-13,L-52,-38,L,0,L-52,38,L-52,13,0,13);sh(c,f,col,9)})},
 txt(c,s,x,y,z=80,col='#fff',st='#0b1428',al='center'){c.font=`800 ${z}px Mont, MontL`;c.textAlign=al;c.lineJoin='round';if(st){c.strokeStyle=st;c.lineWidth=z*.2;c.strokeText(s,x,y)}c.fillStyle=col;c.fillText(s,x,y)},
 xmark(c,x,y,s=1,p=1){at(c,x,y,s*back(p),0,c=>{[[-80,-80,80,80],[80,-80,-80,80]].forEach(q=>sh(c,line(...q),0,54));[[-80,-80,80,80],[80,-80,-80,80]].forEach(q=>sh(c,line(...q),0,34,'#e33a2e'))})},
 think(c,x,y,s,f,flip=1){at(c,x,y,s,0,c=>{sh(c,ell(-flip*150,190,20),'#fffdf4',7);sh(c,ell(-flip*110,140,32),'#fffdf4',7);sh(c,spl([[-180,40],[-190,-60],[-110,-130],[0,-150],[120,-130],[195,-50],[180,50],[90,110],[-80,112]],1),'#fffdf4',9);f(c)})},
 micro(c,x,y,s=1){at(c,x,y,s,0,c=>{sh(c,rr(-90,-24,180,28,8),'#3a3f4a',8);sh(c,c=>c.arc(-10,-140,96,-.9,1.25),0,36);sh(c,c=>c.arc(-10,-140,96,-.9,1.25),0,20,'#58616f');sh(c,rr(-70,-92,120,18,4),'#3a3f4a',7);at(c,-16,-190,1,-.3,c=>{sh(c,rr(-24,-90,48,150,8),'#e2b43c',8);sh(c,rr(-18,-130,36,46,6),'#3a3f4a',7);sh(c,rr(-14,60,28,28,4),'#aab3bb',6)})})},
 coffin(c,x,y,s=1){at(c,x,y,s,0,c=>{sh(c,poly(-60,-420,60,-420,110,-300,64,0,-64,0,-110,-300),'#7a4c2a',10);sh(c,poly(-44,-396,44,-396,86,-296,48,-22,-48,-22,-86,-296),'#93603a',6);sh(c,line(0,-340,0,-180),0,18,'#e2b43c');sh(c,line(-40,-296,40,-296),0,18,'#e2b43c')})},
 mirror(c){sh(c,line(0,0,0,70),0,22);sh(c,ell(0,-74,70,84),'#c9973a',8);sh(c,ell(0,-74,54,68),'#cfe8f2',6);sh(c,line(-26,-60,6,-116),0,9,'#fff');sh(c,line(-6,-46,22,-92),0,6,'#fff')},
 scalpel(c){sh(c,rr(-10,0,20,80,6),'#8a949e',6);sh(c,c=>{c.moveTo(-10,0);c.quadraticCurveTo(-14,-46,10,-70);c.lineTo(10,0);c.closePath()},'#eef4f8',6)},
 syringe(c){sh(c,line(0,-60,0,-130),0,6,'#8a949e');sh(c,rr(-19,-62,38,100,6),'rgba(220,240,250,.95)',7);c.fillStyle='#8fd0e8';c.fillRect(-14,-20,28,52);sh(c,line(0,38,0,76),0,10);sh(c,line(-24,78,24,78),0,11)},
 gun(c){sh(c,rr(-40,-15,330,22,4),metal(c,-15,8),7);sh(c,c=>{c.moveTo(60,8);c.lineTo(-60,10);c.quadraticCurveTo(-130,20,-200,66);c.lineTo(-210,4);c.quadraticCurveTo(-130,-22,-40,-18);c.lineTo(60,-6);c.closePath()},'#8a5a36',8);sh(c,c=>c.arc(-34,20,20,0,Math.PI),0,7)},
 meat(c){sh(c,spl([[-60,10],[-46,-42],[10,-52],[58,-26],[54,26],[4,46],[-40,40]],1),'#b5473c',8);sh(c,spl([[-34,4],[-20,-26],[12,-32],[34,-10],[20,16],[-14,20]],1),'#d87a68',0);sh(c,ell(20,-10,13),'#f7e6cf',5)},
 pig(c,t){sh(c,ell(0,0,110,74),'#f3a9a6',9);[-60,-24,30,64].forEach(x=>sh(c,rr(x-13,52,26,46,8),'#e58f8d',7));sh(c,ell(104,-26,54,50),'#f3a9a6',8);sh(c,ell(140,-14,24,19),'#e58f8d',7);sh(c,ell(133,-14,4),INK,0);sh(c,ell(146,-14,4),INK,0);sh(c,ell(104,-40,6),INK,0);sh(c,poly(70,-60,64,-104,104,-74),'#e58f8d',7);sh(c,c=>{c.moveTo(-108,-10);c.bezierCurveTo(-160,-50,-150,20,-136,-24)},0,9)}
};

/* ---------- СХЕМЫ В РАЗРЕЗЕ ---------- */
// голова в профиль, лицом влево. Центр 0,0, радиус ~340
let HEAD;
function headArt(){const k=createCanvas(1100,1300),c=k.getContext('2d');c.translate(550,520);const r=rng(21);
 const skin=spl([[-30,-385],[-215,-335],[-330,-190],[-345,-60],[-352,20],[-412,95],[-352,130],[-362,175],[-340,205],[-350,245],[-300,320],[-170,345],[-110,390],[-120,640],[210,640],[205,390],[300,260],[368,60],[365,-140],[270,-300],[130,-372]],1);
 sh(c,skin,'#e9b48d',13);hatch(c,skin,[-420,-400,820,1050],'rgba(120,50,30,.12)',18);
 c.save();c.beginPath();skin(c);c.clip();c.fillStyle='#070e1d';c.globalCompositeOperation='destination-out';c.fillRect(-600,600,1200,200);c.restore();
 // череп
 const sk=spl([[-20,-352],[-200,-304],[-296,-172],[-306,-50],[-280,10],[-120,60],[60,90],[190,180],[300,110],[334,-10],[326,-150],[240,-280],[110,-340]],1);sh(c,sk,'#f1e2b8',9);for(let i=0;i<90;i++){const a=r()*TAU;sh(c,ell(Math.cos(a)*318+12,Math.sin(a)*300-95+20,3+r()*3),'rgba(150,110,60,.35)',0)}
 const inn=spl([[-20,-322],[-185,-278],[-266,-160],[-272,-50],[-200,0],[-60,30],[60,56],[190,136],[282,84],[304,-10],[296,-145],[220,-256],[100,-312]],1);sh(c,inn,'#3a2337',7);
 // мозг
 const br=spl([[-20,-306],[-175,-264],[-250,-155],[-252,-62],[-180,-30],[-60,-4],[70,6],[180,10],[270,-20],[284,-140],[210,-244],[95,-296]],1);
 c.save();c.beginPath();br(c);c.clip();c.fillStyle='#8f4a5c';c.fillRect(-400,-400,800,600);for(let i=0;i<64;i++){let x=-250+r()*540,y=-300+r()*310,a=r()*TAU;const p=[[x,y]];for(let j=0;j<5;j++){a+=(r()-.5)*2.4;x+=Math.cos(a)*32;y+=Math.sin(a)*26;p.push([x,y])}sh(c,spl(p),0,45,'#7d3a4e');sh(c,spl(p),0,32,'#e2a0a6');sh(c,spl(p.map(q=>[q[0]-3,q[1]-8])),0,7,'#f6c9c6')}c.restore();sh(c,br,0,9);
 // мозолистое тело, желудочек, мозжечок, ствол
 sh(c,spl([[-120,-70],[-90,-140],[10,-168],[120,-140],[160,-80],[125,-92],[90,-118],[0,-134],[-76,-108],[-90,-66]],1),'#f6ecd2',7);sh(c,spl([[-70,-70],[0,-116],[92,-100],[120,-62],[40,-30],[-40,-28]],1),'#6b3f58',6);
 sh(c,ell(205,52,82,64,-.25),'#8f5a72',8);for(let i=0;i<9;i++){const a=-.3+i/9*TAU;sh(c,line(180,56,205+Math.cos(a)*58,52+Math.sin(a)*42),0,7,'#f9eee0');sh(c,line(192+Math.cos(a)*28,54+Math.sin(a)*20,205+Math.cos(a+.35)*56,52+Math.sin(a+.35)*42),0,5,'#f9eee0')}
 sh(c,spl([[60,-46],[110,-40],[128,30],[112,120],[120,240],[122,620],[82,620],[76,240],[62,120],[34,50]],1),'#e0b061',8);
 // позвонки
 for(let i=0;i<7;i++){sh(c,rr(22,200+i*60,52,44,12),'#f3e6c4',7);sh(c,rr(134,206+i*60,60,30,14),'#f3e6c4',7)}
 // нос, глаз, зубы, язык, сосуды
 sh(c,spl([[-340,56],[-290,30],[-130,62],[-60,100],[-80,150],[-300,140],[-330,110]],1),'#57283a',8);[70,95,120].forEach(y=>sh(c,c=>{c.moveTo(-270,y);c.quadraticCurveTo(-190,y-24,-110,y+8)},0,12,'#a85a62'));
 sh(c,spl([[-250,-26],[-180,-16],[-120,20],[-190,18]],1),'#c0564f',6);sh(c,ell(-288,-12,46),'#fffdf4',8);sh(c,ell(-318,-12,15,26),'#3d6f9e',6);sh(c,ell(-326,-12,6,13),INK,0);
 sh(c,spl([[-318,160],[-70,165],[-20,200],[-30,250],[-300,262]],1),'#3f1c29',7);sh(c,spl([[-270,232],[-200,180],[-90,186],[-40,240],[-60,300],[-180,300]],1),'#c9545a',8);for(let i=0;i<6;i++){sh(c,rr(-322+i*30,152,28,34,8),'#fffdf4',5);sh(c,rr(-318+i*30,226,27,30,8),'#fffdf4',5)}
 sh(c,spl([[-20,640],[-24,420],[-10,280],[10,180]]),0,32);sh(c,spl([[-20,640],[-24,420],[-10,280],[10,180]]),0,20,'#c23b3b');sh(c,spl([[-64,640],[-66,430],[-40,300]]),0,30);sh(c,spl([[-64,640],[-66,430],[-40,300]]),0,18,'#3f68b0');
 c.save();c.globalCompositeOperation='destination-out';c.fillRect(-600,560,1200,300);c.restore();return k}
function head(c,x,y,s,o={}){HEAD=HEAD||headArt();at(c,x,y,s,0,c=>{c.drawImage(HEAD,0,0,1100,1060,-550,-520,1100,1060);if(o.f)o.f(c)})}

// желудок (контур), центр 0,0
const STOM=spl([[-60,-330],[-40,-210],[-10,-190],[60,-250],[170,-230],[235,-110],[215,60],[110,190],[-40,235],[-190,190],[-300,190],[-300,120],[-190,110],[-90,120],[-30,60],[-70,-60],[-120,-190],[-130,-330]],1);
function stomach(c,x,y,s,o={}){at(c,x,y,s,0,c=>{sh(c,STOM,'#e08e86',14);c.save();c.beginPath();STOM(c);c.clip();sh(c,STOM,0,64,'#c9655f');sh(c,STOM,0,40,'#eba79c');c.fillStyle=o.in||'#5a2130';c.save();c.scale(.76,.8);c.translate(18,-6);c.beginPath();STOM(c);c.fill();c.lineWidth=9;c.strokeStyle='#7d2f36';c.stroke();
 c.beginPath();STOM(c);c.clip();if(o.acid!==0){const t=o.t||0;c.beginPath();c.moveTo(-400,400);for(let i=-400;i<=400;i+=20)c.lineTo(i,(o.level??40)+Math.sin(i*.03+t*3)*9);c.lineTo(400,400);c.fillStyle=o.acid||'#c6cf4a';c.globalAlpha=.85;c.fill();c.globalAlpha=1;for(let i=0;i<9;i++){const q=(t*.5+i/9)%1;sh(c,ell(-120+i*36+Math.sin(t*2+i)*8,220-q*170,7+i%3*4),'rgba(245,250,170,.7)',3,'rgba(90,90,20,.6)')}}c.restore();if(o.f)o.f(c);c.restore();sh(c,STOM,0,14);if(o.g)o.g(c)})}

// торс спереди с органами, центр груди 0,0. o.show: lungs,heart,stomach,gut,app
let TOR={};
function torsoMap(c,x,y,s,o={}){const key=JSON.stringify([o.show,o.arm]);const t=o.t||0;at(c,x,y,s,0,c=>{
 if(!TOR[key]){const k=createCanvas(1700,1500),c=k.getContext('2d');c.translate(850,560);const S=o.show||['lungs','heart','stomach','gut'];
 const b=spl([[-60,-440],[-62,-340],[-150,-300],[-290,-262],[-330,-170],[-345,60],[-300,90],[-268,-60],[-262,120],[-240,330],[-262,560],[-250,760],[250,760],[262,560],[240,330],[262,120],[268,-60],[300,90],[345,60],[330,-170],[290,-262],[150,-300],[62,-340],[60,-440]],1);
 if(o.arm){const p=[[270,-220],[420,-120],[540,60],[640,240],[700,330]];sh(c,spl(p),0,122);sh(c,spl(p),0,98,'#eec09b');sh(c,ell(716,352,54),'#eec09b',12);for(let i=0;i<4;i++)sh(c,line(728+i*4,352+i*14-10,790-i*6,372+i*20),0,34),sh(c,line(728+i*4,352+i*14-10,790-i*6,372+i*20),0,18,'#eec09b')}
 sh(c,b,'#eec09b',14);hatch(c,b,[-360,-440,720,1200],'rgba(120,50,30,.1)',20);
 c.save();c.beginPath();c.rect(-180,-460,1100,640);c.clip();c.restore();
 const cav=spl([[-60,-270],[-200,-210],[-236,0],[-222,240],[-216,520],[-120,640],[120,640],[216,520],[222,240],[236,0],[200,-210],[60,-270]],1);sh(c,cav,'#4a1f2c',9);
 sh(c,rr(-26,-440,52,250,16),'#e8c3a4',8);for(let i=0;i<7;i++)sh(c,line(-20,-420+i*30,20,-420+i*30),0,6,'#b88468');
 if(S.includes('lungs'))[-1,1].forEach(d=>{const f=spl([[d*40,-200],[d*110,-236],[d*190,-120],[d*212,60],[d*190,130],[d*60,96],[d*44,0]],1);sh(c,f,'#dc8f93',9);[0,1,2].forEach(i=>sh(c,spl([[d*50,-130+i*50],[d*110,-120+i*60],[d*160,-80+i*70]]),0,7,'#b5626c'))});
 sh(c,spl([[-226,150],[0,112],[226,150]]),0,17,'#a8483c');
 if(S.includes('gut')){const col='#dd9a7a';const p=[[-150,560],[-160,330],[-130,300],[130,300],[160,330],[152,560],[40,610]];sh(c,spl(p),0,82);sh(c,spl(p),0,64,col);for(let i=0;i<12;i++){const a=i/12;sh(c,ell(-158+Math.max(0,a-.4)*0,540-i*20,30,3),0,4,'#a8604a')}
  const r=rng(5);for(let j=0;j<4;j++){const q=[];for(let i=0;i<7;i++)q.push([-92+i*31,372+j*52+(i%2?16:-12)]);sh(c,spl(q),0,58);sh(c,spl(q),0,42,'#f0b9a0');sh(c,spl(q.map(z=>[z[0],z[1]-9])),0,7,'#fbd9c6')}}
 if(S.includes('liver'))sh(c,spl([[-214,160],[-60,136],[60,170],[-30,250],[-190,290]],1),'#8a3a34',9);
 if(S.includes('app')){sh(c,ell(-155,552,54,48),'#dd9a7a',9)}
 TOR[key]=k}
 c.drawImage(TOR[key],-850,-560);const S=o.show||['heart','stomach'];
 if(S.includes('stomach'))stomach(c,58,226,.42,{t,acid:'#c6cf4a',level:60});
 if(S.includes('app')){const q=1+.05*Math.sin(t*7),a=o.burst||0,k=o.big||1;const f=spl([[-152,588],[-130,640],[-162,690]]);glow(c,-150,640,150*q,'#ff3a20',.75);sh(c,f,0,48*k*q);sh(c,f,0,33*k*q,a?'#8a2a2a':'#f0402e')}
 if(S.includes('heart'))heart(c,18,-10,.44,t,o.hf);if(o.f)o.f(c)})}
// сердце в разрезе
function heart(c,x,y,s,t,f){const b=Math.max(0,Math.sin(t*7.5))**4;at(c,x,y,[s*(1+.05*b),s*(1+.035*b)],0,c=>{
 [[[-90,-150],[-96,-330]],[[-90,120],[-110,300]]].forEach(p=>{sh(c,spl(p),0,86);sh(c,spl(p),0,64,'#4a6cb4')});sh(c,spl([[10,-120],[0,-260],[70,-330],[150,-270],[160,-200]]),0,88);sh(c,spl([[10,-120],[0,-260],[70,-330],[150,-270],[160,-200]]),0,66,'#c93a3a');
 const g=spl([[-60,-190],[-190,-130],[-220,20],[-120,170],[70,290],[200,170],[240,0],[190,-140],[60,-180]],1);sh(c,g,'#c9474a',13);hatch(c,g,[-230,-190,480,490]);
 sh(c,spl([[-80,-140],[-160,-90],[-170,-10],[-60,0],[-30,-90]],1),'#4c3a6e',8);sh(c,spl([[-150,30],[-50,28],[30,190],[60,240],[-60,170]],1),'#4c3a6e',8);sh(c,spl([[60,-130],[140,-110],[170,-40],[60,-20]],1),'#7d1f2a',8);sh(c,spl([[60,20],[170,10],[170,120],[100,210],[50,130]],1),'#7d1f2a',8);
 sh(c,line(-150,8,-100,34),0,9,'#f6e3c4');sh(c,line(-50,4,-88,34),0,9,'#f6e3c4');if(f)f(c)})}
// стенка желудка/кишки крупно: слизь + клетки
function wall(c,t,o={}){const y=1000;const g=c.createLinearGradient(0,-100,0,y);if(!o.noacid){g.addColorStop(0,'rgba(170,185,50,.15)');g.addColorStop(1,'rgba(200,210,70,.6)');c.fillStyle=g;c.fillRect(-150,-150,1400,y+150);for(let i=0;i<16;i++){const q=(t*.12+i*.137)%1;sh(c,ell((i*173)%1080,900-q*650,8+i%4*6),'rgba(240,248,150,.55)',4,'rgba(90,100,20,.6)')}}
 const w=[];for(let x=-160;x<=1260;x+=70)w.push([x,y-130+Math.sin(x*.012+t*1.5)*14]);sh(c,c=>{spl(w)(c);c.lineTo(1260,y+60);c.lineTo(-160,y+60);c.closePath()},o.mucus||'rgba(150,215,200,.62)',7,'rgba(30,70,70,.8)');
 for(let i=0;i<12;i++){const x=-150+i*118,f=rr(x,y+10+(i%2)*10,110,240,40);const h=o.hot?(.5+.5*Math.sin(t*5+i))*o.hot:0;sh(c,f,h>.5?'#e8493c':h>0?'#dd6a5c':'#eba79c',9);sh(c,ell(x+55,y+140,25,30),'#9a3f58',6);}
 sh(c,c=>c.rect(-160,y+230,1420,900),'#a8483c',9);for(let j=0;j<5;j++)sh(c,spl([[-160,y+290+j*70],[200,y+270+j*70],[600,y+310+j*70],[1240,y+280+j*70]]),0,8,'#7f2f2b')}
module.exports={createCanvas,INK,W,H,TAU,FY,cl,lerp,ease,back,seg,rng,shade,sh,poly,line,ell,rr,spl,at,glow,hatch,vg,hg,metal,gold,man,cloud,pine,drawBg,dust,X,head,stomach,torsoMap,heart,wall,STOM};
