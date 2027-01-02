/* Sssid's Big Dig, in the spirit of the old digging arcade games: tunnel through the ground to the letters of the word, in order,
   while moles follow down the tunnels. He digs towards the finger. A toot makes moles dizzy, and a rock with nothing under it falls on them.
   Being caught is a tickle and a trip back to the top: the letters stay, nothing is lost, and nothing here is a spelling mistake. */
const SOIL=[["#dcae66","#a97c3e","#46300f"],["#a9713f","#7d4c27","#2f1a0e"],["#d08548","#97502a","#401d0c"],["#7f93ad","#4f627e","#17222f"],["#80708f","#524663","#1c1528"],["#8d6bb0","#5b4180","#20133a"],["#8c4334","#57231f","#200b0b"],["#4f6aa3","#2f416f","#0d1530"]];
/* a mole in a miner's hat. p: 0 and 1 running, 2 dizzy, 3 giggling */
const molePic=p=>drawn('dig'+p,96,84,g=>{const el=(x,y,a,b,f,r=0)=>{g.fillStyle=f;g.beginPath();g.ellipse(x,y,a,b,r,0,7);g.fill()},rg=(x,y,r,a,b)=>{const q=g.createRadialGradient(x-r*.3,y-r*.45,r*.1,x,y,r);q.addColorStop(0,a);q.addColorStop(1,b);return q},k=p===1?5:p===3?-3:-5;
 el(30-k,72,11,6,'#f39aa6',.2);el(62+k,72,11,6,'#f39aa6',-.2);
 el(44,48,34,27,rg(44,48,36,'#8b7fa6','#473c62'));el(48,59,23,14,rg(48,58,24,'#c9bede','#9386b4'));
 const cy=p===2?40:56;el(70,cy+k,11,8,'#ffb3bd',.4);for(let j=0;j<3;j++)el(79-j*1.5,cy+k-5+j*5,5,2,'#fff3e2',-.3+j*.3);
 g.fillStyle='#ffc928';g.beginPath();g.arc(50,28,21,Math.PI,0);g.fill();g.fillStyle='#e09a10';g.beginPath();g.roundRect(24,26,54,7,3.5);g.fill();el(58,15,8,8,'#fff');el(58,15,5.5,5.5,'#ffef9a');
 if(p===2){g.strokeStyle='#1b1024';g.lineWidth=3;g.lineCap='round';for(const x of[52,69]){g.beginPath();g.moveTo(x-4,36);g.lineTo(x+4,44);g.moveTo(x+4,36);g.lineTo(x-4,44);g.stroke()}}
 else if(p===3){g.strokeStyle='#1b1024';g.lineWidth=3;g.lineCap='round';for(const x of[52,69]){g.beginPath();g.arc(x,42,5,Math.PI*1.1,Math.PI*1.9);g.stroke()}}
 else for(const x of[52,69]){el(x,40,7,7.5,'#fff');el(x+2.5,41,3.5,4,'#1b1024');el(x+3.5,39.5,1.2,1.2,'#fff')}
 el(82,50,9,7.5,rg(82,50,10,'#ffc0cb','#ef5d7c'));g.fillStyle='#7c2140';g.beginPath();g.arc(67,57,p===3?8:5,0,Math.PI);g.fill();g.fillStyle='#fff';g.fillRect(64,57,6,5);g.strokeStyle='#7c2140';g.lineWidth=1;g.strokeRect(66.5,57,.5,5)});
/* the toot in this game: a bright cloud that shows up against dark soil */
const stinkPic=()=>drawn('mstink',96,96,g=>{const B=[[48,50,28],[26,54,17],[70,54,17],[36,32,17],[60,31,16],[47,72,16]];for(const[f,o,a]of[['#4f8a14',4,.9],['#a9e03c',0,.95],['#d8ff86',-9,.8]]){g.globalAlpha=a;g.fillStyle=f;for(const[x,y,r]of B){g.beginPath();g.arc(x-(o<0?3:0),y-(o<0?4:0),r+o,0,7);g.fill()}}});
let BD=null;
V.dig=i=>{const k=seen(LEVELS[i].world),fits=hunts,list=choose(i,4,fits);ahead(list);world(k);
 show(bar('<span id="cnt"></span>','home',HEAR,1)+`<div class="game slith oneline digg"><canvas id="cv" tabindex="0" aria-label="Letters under the ground. Dig with a finger, or steer with the arrow keys. Space makes a toot."></canvas><div class="in"><div class="hd"><div id="sb"></div><div class="slots" id="slots" role="status"></div></div></div><p class="tell pillow" id="tip" role="status"></p><button class="gasb" id="gb" data-do="gas" aria-label="Toot at the moles"><canvas width="112" height="112"></canvas></button></div>`);
 const START='Dig to each letter. Watch out for moles!',cv=$('cv'),area=cv.parentElement,g=cv.getContext('2d'),d=Math.min(2,devicePixelRatio||1),calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
 $('gb').firstChild.getContext('2d').drawImage(stinkPic(),0,0,112,112);
 let tall=0;$('slots').innerHTML='<span></span>';for(const q of list){$('sb').innerHTML=sentBox(q);tall=Math.max(tall,$('sb').offsetHeight)}$('sb').style.minHeight=tall+'px';$('tip').textContent=START;
 const box=area.getBoundingClientRect(),w=box.width,h=Math.max(260,innerHeight-box.top-scrollY),top=$('slots').getBoundingClientRect().bottom-box.top+4,low=h-Math.max(68,$('tip').offsetHeight+16);area.style.height=h+'px';cv.width=w*d;cv.height=h*d;cv.style.width=w+'px';cv.style.height=h+'px';
 const x=()=>list[G.n],W=WORLDS[k],skin=SKINS[S.skin]||SKINS.coral,look=SS.ready?SS.top(S.skin,fitOf(S)):headImg(),[hi,lo,dark]=SOIL[k%SOIL.length],yr=year(),C=10,cols=Math.ceil(w/C)+1,rows=Math.ceil(h/C)+1;
 const layer=()=>{const c=document.createElement('canvas');c.width=w*d;c.height=h*d;const q=c.getContext('2d');q.scale(d,d);return[c,q]},[soil,sg]=layer(),[shade,hg]=layer();
 const G={n:0,need:0,miss:0,bad:0,errs:0,clean:0,t:0,res:Array(list.length).fill(''),T:[],gems:[],rocks:[],moles:[],gas:[],bits:[],say:[],body:[],to:null,busy:false,cool:0,shake:0,caught:0,w,h,low};BD=G;let U=[],R=24,H=42,open,far,floor=0,idle=0,seek=0,out=0,last=null;
 const tip=t=>$('tip').innerHTML=t,say=(t,a,b,life=1,big)=>G.say.push({t,x:a,y:b,a:life,big}),slots=()=>{let a=0;$('slots').innerHTML=U.map((u,j)=>{const at=a;a+=u.length;return`<span class="${j<G.need?'ok'+(u.length<2?joined(x(),at):''):needsBox(x(),G.bad||G.miss>1)?(u.length<2?boxOf(x(),at):unitBox(x(),at,u.length)):''} ${u.length>1?'w':''}">${j<G.need?esc(u):u.length>1?'&nbsp;'.repeat(u.length*2):''}</span>`}).join('')};
 const burst=(a,b,c,n=12)=>{if(calm)n=4;for(let j=0;j<n;j++){const q=Math.random()*7,v=50+Math.random()*170;G.bits.push({x:a,y:b,vx:Math.cos(q)*v,vy:Math.sin(q)*v-60,c,a:1,r:2+Math.random()*4})}};
 /* the ground, freshly laid: bands of soil with stones, roots and old bones */
 const lay=()=>{for(const q of[sg,hg]){q.globalCompositeOperation='source-over';q.clearRect(0,0,w,h)}const top2=floor+H*.36,f=sg.createLinearGradient(0,top2,0,h);f.addColorStop(0,hi);f.addColorStop(1,lo);sg.fillStyle=f;const edge=q=>{q.beginPath();q.moveTo(0,h);q.lineTo(0,top2);for(let a=0;a<=w+20;a+=20)q.lineTo(a,top2+Math.sin(a*.05)*2);q.lineTo(w,h);q.fill()};edge(sg);hg.fillStyle='#000';edge(hg);
  sg.globalCompositeOperation='source-atop';for(let b=1;b<5;b++){const y=top2+(h-top2)*b/5;sg.fillStyle=b%2?'rgb(0 0 0/.07)':'rgb(255 255 255/.05)';sg.beginPath();sg.moveTo(0,y);for(let a=0;a<=w+30;a+=30)sg.lineTo(a,y+Math.sin(a*.018+b*2)*11);sg.lineTo(w+30,y+(h-top2)/5);sg.lineTo(0,y+(h-top2)/5);sg.fill()}
  for(let j=0;j<w*(h-top2)/2300;j++){const a=Math.random()*w,b=top2+14+Math.random()*(h-top2),r=1.5+Math.random()*4.5;sg.fillStyle=Math.random()<.5?'rgb(255 255 255/.16)':'rgb(0 0 0/.16)';sg.beginPath();sg.ellipse(a,b,r*1.3,r,Math.random()*3,0,7);sg.fill()}
  sg.strokeStyle=sg.fillStyle='rgb(255 250 235/.3)';sg.lineCap='round';for(let j=0;j<Math.max(2,w/220);j++){const a=30+Math.random()*(w-60),b=top2+40+Math.random()*(h-top2-60),q=Math.random()*3;sg.save();sg.translate(a,b);sg.rotate(q);sg.lineWidth=5;sg.beginPath();sg.moveTo(-10,0);sg.lineTo(10,0);sg.stroke();for(const[p,o]of[[-12,-4],[-12,4],[12,-4],[12,4]]){sg.beginPath();sg.arc(p,o,4.5,0,7);sg.fill()}sg.restore()}
  sg.fillStyle=W.leaf||'#5cb544';sg.fillRect(0,0,w,top2+7);sg.fillStyle='rgb(255 255 255/.25)';sg.fillRect(0,0,w,top2+2);sg.globalCompositeOperation='source-over';
  for(const q of[sg,hg])q.globalCompositeOperation='destination-out';open=new Uint8Array(cols*rows);far=new Int32Array(cols*rows).fill(1e6);const r0=Math.round(floor/C);for(let c=0;c<cols;c++)open[r0*cols+c]=1};
 const cut=(a,b,r=H*.52)=>{for(const q of[sg,hg]){q.beginPath();q.arc(a,b,r,0,7);q.fill()}const c0=Math.round(a/C),r0=Math.round(b/C);for(let y=-1;y<2;y++)for(let c=-1;c<2;c++)if((!y||!c)&&c0+c>=0&&c0+c<cols&&r0+y>=0&&r0+y<rows)open[(r0+y)*cols+c0+c]=1};
 const isOpen=(a,b)=>!!open[Math.round(b/C)*cols+Math.round(a/C)];
 /* how far every open place is from him, along the tunnels: moles walk downhill on this */
 const scent=()=>{far.fill(1e6);const s=Math.round(G.y/C)*cols+Math.round(G.x/C),q=[s];far[s]=0;for(let j=0;j<q.length;j++){const c=q[j],a=c%cols;for(const o of[1,-1,cols,-cols]){const e=c+o;if(e<0||e>=open.length||(o===1&&a===cols-1)||(o===-1&&!a))continue;if(open[e]&&far[e]>far[c]+1){far[e]=far[c]+1;q.push(e)}}}};
 const home=()=>{G.x=w*.3;G.y=floor;G.a=0;G.to=null;G.body=Array.from({length:60},(_,j)=>[G.x-j*4,G.y])};
 const most=()=>Math.min(3,(yr>3?2:1)+(G.n>1?1:0)),pace=()=>Math.max(150,H*4.3,w*.26),nest=j=>j%2?-H*.6:w+H*.6;
 const word=()=>{U=unitsOf(x());Object.assign(G,{need:0,miss:0,bad:0,busy:false,gas:[],bits:[],say:[],caught:0,cool:0});out=0;idle=0;last=null;
  const D=LEVELS[i].d,size=Math.min(3,1+(yr>2||D>12?1:0)+(yr>3?1:0)),wrong=wrongUnits(x(),size+1);let rocks=2+(w>600?1:0),gems=4,N=U.length+wrong.length+rocks+gems;const room=()=>Math.sqrt((w-16)*(low-top-50)/N)*.3;
  while(room()<22&&(rocks>1||wrong.length>1||gems)){if(gems>2)gems--;else if(wrong.length>1)wrong.pop();else if(rocks>1)rocks--;else gems--;N--}
  R=Math.max(17,Math.min(33,room()));H=Math.max(34,Math.min(54,R*1.65));floor=Math.round((top+H*.55)/C)*C;const P=shuf(scatter(N,R+10,floor+H*.5+R+12,w-R-10-(h<500?80:0),low-R,R));
  /* nothing may sit under the toot button in the bottom corner */
  const cx=w-86-R,cy=h-86-R,near=(q,o)=>Math.min(...P.filter(z=>z!==o).map(z=>Math.hypot(z[0]-q[0],z[1]-q[1])));
  for(const p of P)if(p[0]>cx&&p[1]>cy){const [q]=[[p[0],cy],[cx,p[1]],[cx,cy]].sort((m,n)=>near(n,p)-near(m,p));p[0]=q[0];p[1]=q[1]}
  /* rocks go in the upper half, so there is somewhere to fall */
  const up=[...P].sort((a,b)=>a[1]-b[1]).slice(0,Math.ceil(P.length*.6));G.rocks=shuf(up).slice(0,rocks).map(p=>{P.splice(P.indexOf(p),1);return{x:p[0],y:p[1],r:R*.92,s:0,rock:1}});
  G.T=[...U,...wrong].map((u,j)=>({u,x:P[j][0],y:P[j][1],r:R}));G.gems=P.slice(G.T.length).map((p,j)=>({x:p[0],y:p[1],c:GEMS[j%5]}));lay();home();
  G.moles=Array.from({length:most()},(_,j)=>({j,wait:(yr>3?4:7)+j*9,x:nest(j),y:floor,f:j%2?1:-1,dz:0,p:Math.random()*6}));scent();
  $('cnt').innerHTML=dots(G.res,G.n);$('sb').innerHTML=sentBox(x());slots();tip(START);hear(x());clock(26+U.length*6,()=>G.busy)};
 const win=()=>{G.busy=true;G.to=null;beat();met(x().w);if(!G.bad)G.clean++;G.res[G.n]=G.bad?'b':'a';$('cnt').innerHTML=dots(G.res,G.n);SFX.yes();for(const m of G.moles)if(m.wait<=0)m.dz=99;if(G.gems.every(s=>s.got)&&G.gems.length){S.gem++;save();confetti();tip('<b>All the gems!</b> One extra coin.')}else tip(any(['You dug it!','Super digging!','What a tunnel!','The moles are cross!']));
  later(()=>{const ms=popWord(x().w);moment(()=>{$('flash').innerHTML='';if(++G.n<list.length)word();else finish(i,'dig',G.errs,G.clean,2)},ms||900)},900)};
 /* he bumps along the edge of whatever is in the way. A letter counts as tried only when the finger is on it */
 const bump=t=>{if(last===t)return;last=t;t.hit=1;SFX.boing();if(t.rock)return tip('A rock! Dig under it and it falls.');if(++G.miss===3){G.errs++;G.bad=1;slots()}tip(`<b>${esc(t.u)}</b> is not next.`)};
 const move=s=>{const q=G.to,m=Math.hypot(q[0]-G.x,q[1]-G.y);if(m<3)return false;s=Math.min(s,m);let dx=(q[0]-G.x)/m,dy=(q[1]-G.y)/m;
  for(const t of[...G.T,...G.rocks]){if(t.got||t.s===2)continue;const r=t.r+H*.3,a=G.x+dx*s-t.x,b=G.y+dy*s-t.y,e=Math.hypot(a,b);if(!t.rock&&t.u===U[G.need]){if(e<r+3){take(t);return !G.busy}continue}
   if(e<r){if(Math.hypot(q[0]-t.x,q[1]-t.y)<t.r+6){bump(t);G.to=null;return false}
    /* go round the shorter way, and keep to that side */
    const nx=(G.x-t.x)/(Math.hypot(G.x-t.x,G.y-t.y)||1),ny=(G.y-t.y)/(Math.hypot(G.x-t.x,G.y-t.y)||1);if(G.by!==t){G.by=t;t.side=dx*-ny+dy*nx>=0?1:-1;const ex=t.x-ny*t.side*(r+2),ey=t.y+nx*t.side*(r+2);if(ex<H*.4||ex>w-H*.4||ey>h-H*.4||ey<floor)t.side*=-1}dx=-ny*t.side+nx*.25;dy=nx*t.side+ny*.25}}
  const l=Math.hypot(dx,dy)||1,X=Math.max(H*.4,Math.min(w-H*.4,G.x+dx/l*s)),Y=Math.max(floor,Math.min(h-H*.45,G.y+dy/l*s)),gone=Math.hypot(X-G.x,Y-G.y);if(gone<.2)return false;const ang=Math.atan2(Y-G.y,X-G.x);let turn=ang-G.a;turn=Math.atan2(Math.sin(turn),Math.cos(turn));G.a+=turn*Math.min(1,s*.09);G.x=X;G.y=Y;
  const f=G.body[0];if(Math.hypot(X-f[0],Y-f[1])>3.5){G.body.unshift([X,Y]);G.body.length=Math.min(G.body.length,150)}cut(X,Y);return true};
 const take=t=>{t.got=1;G.need++;G.miss=0;last=null;cut(t.x,t.y,R*1.05);SFX.eat(G.need);burst(t.x,t.y,'#ffe14a',14);slots();G.cool=Math.min(G.cool,.1);if(G.need===U.length)win();else tip(G.need===U.length-1?'One more letter!':'Yes! What comes next?')};
 const gas=()=>{if(G.busy||G.cool>0)return;G.cool=yr>3?7:5;SFX.toot(1);const b=G.body[Math.min(G.body.length-1,8)];G.gas.push({x:b[0],y:b[1],a:3,r:H*1.5})};
 const caught=m=>{G.caught++;G.busy=true;G.to=null;out=.01;G.shake=1;SFX.boing();later(()=>SFX.line(any(['silly','excuse'])),250);say(any(['TICKLE!','GOTCHA!','BOOP!']),G.x,G.y-H,1.2,1);burst(G.x,G.y,'#ffb3bd',16);for(const q of G.moles)if(q.wait<=0)q.grin=1.6;
  later(()=>{home();out=0;G.busy=false;scent();G.moles.forEach((q,j)=>Object.assign(q,{wait:5+j*6,x:nest(q.j),y:floor,dz:0,grin:0}));tip('Back to the top! You keep your letters.')},1500)};
 const step=dt=>{G.t+=dt;G.cool=Math.max(0,G.cool-dt);G.shake*=.9;if(out)out+=dt;
  if(!G.busy){const v=pace()*(isOpen(G.x,G.y)?1:.85)*dt;if(G.key)G.to=[G.x+G.key[0]*60,G.y+G.key[1]*60];if(G.to){idle=0;G.by&&Math.hypot(G.x-G.by.x,G.y-G.by.y)>G.by.r+H*.3+9&&(G.by=null);let left=v;while(left>0&&G.to&&!G.busy){if(!move(Math.min(3,left)))break;left-=3}
     /* wedged between two things: try the other way round */
     G.st=(G.st||0)+dt;if(G.st>.7){const p=G.pp;if(p&&G.to&&Math.hypot(p[0]-G.x,p[1]-G.y)<H*.3&&G.by)G.by.side*=-1;G.pp=[G.x,G.y];G.st=0}}else idle+=dt;
   for(const s of G.gems)if(!s.got&&Math.hypot(s.x-G.x,s.y-G.y)<H*.62){s.got=1;SFX.gold();burst(s.x,s.y,s.c,10)}}
  if((seek-=dt)<0&&!G.busy){seek=.2;scent()}
  for(const c of G.gas)c.a-=dt;G.gas=G.gas.filter(c=>c.a>0);
  for(const r of G.rocks){const b=r.y+r.r,under=()=>b+8<h&&(isOpen(r.x,b+7)||isOpen(r.x,Math.min(h-9,b+H*.6)));if(!r.s&&under()){r.s=1;r.t=.8}
   if(r.s===1){if(!under()){r.s=0;continue}const mine=Math.abs(G.x-r.x)<r.r+H*.45&&G.y>r.y&&G.y<r.y+H*4;if(!mine&&(r.t-=dt)<0){r.s=2;r.v=60;SFX.slide()}}
   else if(r.s===2){r.v+=900*dt;const o=Math.min(9,r.v*dt);r.y+=o;for(const m of G.moles)if(m.wait<=0&&!m.flat&&Math.hypot(m.x-r.x,m.y-r.y)<r.r+H*.45){m.flat=1.6;m.dz=0;SFX.thud();burst(m.x,m.y,'#c9bede',14);say('SQUISH!',m.x,m.y-H*.8,1.1,1)}const e=r.y+r.r;if(e+8>h||!(isOpen(r.x,e-10)||isOpen(r.x,e+7))){r.s=0;SFX.thud();burst(r.x,r.y+r.r,hi,8)}}}
  for(const m of G.moles){m.p+=dt;if(m.grin>0)m.grin-=dt;if(m.wait>0){if(!G.busy&&(m.wait-=dt)<=0){m.x=nest(m.j);m.y=floor;SFX.pop()}continue}
   if(m.flat){if((m.flat-=dt)<=0){m.flat=0;m.wait=8;}continue}if(m.dz>0){m.dz-=dt;continue}if(G.busy)continue;
   for(const c of G.gas)if(Math.hypot(c.x-m.x,c.y-m.y)<c.r){m.dz=4.5;SFX.wobble();say(any(['PEE-YEW!','STINKY!','POO-EY!']),m.x,m.y-H*.7,1.1)}if(m.dz>0)continue;
   const v=pace()*Math.min(.62,.36+yr*.03+G.n*.025)*dt,cc=Math.max(0,Math.min(cols-1,Math.round(m.x/C))),rr=Math.round(m.y/C),here=rr*cols+cc;let to=null,b=far[here];if(m.x<0||m.x>w)to=[Math.max(4,Math.min(w-4,m.x)),floor];else for(let y=-1;y<2;y++)for(let c=-1;c<2;c++){const a=cc+c,e=(rr+y)*cols+a;if(a>=0&&a<cols&&rr+y>=0&&rr+y<rows&&open[e]&&far[e]<b){b=far[e];to=[a*C,(rr+y)*C]}}
   if(!to&&b<3)to=[G.x,G.y];if(to){const q=Math.hypot(to[0]-m.x,to[1]-m.y)||1,s=Math.min(v,q);if(Math.abs(to[0]-m.x)>2)m.f=to[0]>m.x?1:-1;m.x+=(to[0]-m.x)/q*s;m.y+=(to[1]-m.y)/q*s}
   if(!G.free&&Math.hypot(m.x-G.x,m.y-G.y)<H*.62){caught(m);break}}
  G.bits=G.bits.filter(b=>{b.a-=dt*1.6;b.vy+=420*dt;b.x+=b.vx*dt;b.y+=b.vy*dt;return b.a>0})};
 const back=g.createLinearGradient(0,0,0,top+30);back.addColorStop(0,'#5cbcf2');back.addColorStop(1,'#d6f3ff');
 const draw=dt=>{const t=G.t;g.setTransform(d,0,0,d,0,0);g.fillStyle=back;g.fillRect(0,0,w,floor+H);g.fillStyle='rgb(255 255 255/.75)';for(let j=0;j<3;j++){const a=((j*.4+.1)*w+(calm?0:t*6))%(w+120)-60,b=top*(.25+j*.27);for(const[o,p,r]of[[-22,4,13],[0,-2,19],[22,4,14]]){g.beginPath();g.arc(a+o,b+p,r,0,7);g.fill()}}
  g.save();if(G.shake>.05&&!calm)g.translate(Math.sin(t*55)*5*G.shake,0);g.fillStyle=dark;g.fillRect(-9,floor+H*.36+3,w+18,h);g.globalAlpha=.45;g.drawImage(shade,0,6,w,h);g.globalAlpha=1;g.drawImage(soil,0,0,w,h);
  for(const s of G.gems)if(!s.got){const z=R*1.15,im=gemPic(s.c);g.drawImage(im,s.x-z/2,s.y-z/2+(calm?0:Math.sin(t*3+s.x)*1.5),z,z)}
  const P=[[G.x,G.y],...G.body],L=Math.min(P.length,Math.round((H*2.1+G.need*H*.42)/3.5));if(!out&&L>2){g.lineCap=g.lineJoin='round';const path=(a,b)=>{g.beginPath();g.moveTo(...P[a]);for(let j=a+1;j<b-1;j++)g.quadraticCurveTo(P[j][0],P[j][1],(P[j][0]+P[j+1][0])/2,(P[j][1]+P[j+1][1])/2);g.lineTo(...P[b-1])},st=(c,z)=>{g.strokeStyle=c;g.lineWidth=z;g.stroke()},ink=toony(),c1=Math.round(L*.62),c2=Math.round(L*.84);
   for(const[c,o]of[[ink?'#2b1a2c':'rgb(0 0 0/.4)',ink?5:3],[skin[0],0]]){path(0,L);st(c,H*.2+o);path(0,c2);st(c,H*.36+o);path(0,c1);st(c,H*.48+o)}path(0,c1);g.setLineDash([H*.2,H*.3]);g.lineCap='butt';st(skin[1],H*.48);g.setLineDash([]);g.lineCap='round';st('rgb(255 255 255/.28)',H*.12)}
  for(const r of G.rocks){const X=r.x+(r.s===1&&!calm?Math.sin(t*38)*2.5:0),hit=r.hit>0?(r.hit-=dt*2.4,Math.sin(r.hit*22)*3):0,im=pic('r'+k),z=r.r*1.5;if(im.naturalWidth)g.drawImage(im,X+hit-z,r.y-z,z*2,z*2);else{g.fillStyle='#7a7f8c';g.beginPath();g.arc(X,r.y,r.r,0,7);g.fill()}}
  for(const q of G.T){if(q.got)continue;const X=q.x+(q.hit>0?(q.hit-=dt*2.4,calm?0:Math.sin(q.hit*22)*4*q.hit):0),glow=G.miss>1&&q.u===U[G.need];if(glow){g.fillStyle='rgb(255 220 80/.45)';g.beginPath();g.arc(X,q.y,R*(1.25+(calm?0:Math.sin(t*5)*.1)),0,7);g.fill()}g.fillStyle='rgb(0 0 0/.35)';g.beginPath();g.arc(X,q.y+3,R,0,7);g.fill();g.fillStyle=glow?'#ffd23f':'#fffdf4';g.beginPath();g.arc(X,q.y,R,0,7);g.fill();if(toony()){g.strokeStyle='#2b1a2c';g.lineWidth=2.5;g.stroke()}
   g.fillStyle='#1b1f2a';let z=R*1.42;g.font=`700 ${z}px Andika,sans-serif`;const m=g.measureText(q.u).width;if(m>R*1.6){z*=R*1.6/m;g.font=`700 ${z}px Andika,sans-serif`}g.textAlign='center';g.textBaseline='middle';g.fillText(q.u,X,q.y+z*.04)}
  for(const c of G.gas){g.globalAlpha=Math.min(1,c.a);const z=c.r*2*(calm?1:1+Math.sin(t*6)*.05);g.drawImage(stinkPic(),c.x-z/2,c.y-z/2,z,z);g.globalAlpha=1}
  for(const m of G.moles){if(m.wait>0){if(m.wait<2.2&&!G.busy&&!calm){const a=m.j%2?10:w-10;g.fillStyle=lo;for(let j=0;j<3;j++){g.beginPath();g.arc(a+Math.sin(t*20+j*2)*8,floor+H*.3-Math.abs(Math.sin(t*9+j))*12,4,0,7);g.fill()}}continue}const p=m.grin>0?3:m.dz>0||m.flat?2:Math.sin(m.p*13)>0?0:1,z=H*1.28;g.save();g.translate(m.x,m.y+(m.flat?H*.34:p<2&&!calm?-Math.abs(Math.sin(m.p*13))*3:0));g.scale(m.f*(m.flat?1.35:1),m.flat?.3:1);if(m.dz>0&&!calm)g.rotate(Math.sin(m.p*5)*.18);g.drawImage(molePic(p),-z*.57,-z*.5,z*1.14,z);g.restore();if(m.dz>0&&!m.flat)for(let j=0;j<3;j++){const a=t*4+j*2.1;g.fillStyle='#ffe14a';g.beginPath();g.arc(m.x+Math.cos(a)*H*.5,m.y-H*.62+Math.sin(a)*5,3.5,0,7);g.fill()}}
  if(!G.busy&&!G.to&&idle>.6){const z=calm?.5:(t*.9)%1;g.strokeStyle=`rgb(255 255 255/${.9*(1-z)})`;g.lineWidth=4;g.beginPath();g.arc(G.x,G.y,H*(.6+z*.6),0,7);g.stroke()}
  g.save();g.translate(G.x,G.y-(out?Math.sin(Math.min(1,out/1.3)*Math.PI)*H*1.2:0));g.rotate(G.a+(out&&!calm?out*9:0));if(SS.ready||look.naturalWidth)g.drawImage(look,-H*.72,-H*.72,H*1.44,H*1.44);g.restore();
  for(const b of G.bits){g.globalAlpha=b.a;g.fillStyle=b.c;g.beginPath();g.arc(b.x,b.y,b.r,0,7);g.fill()}g.globalAlpha=1;
  g.textAlign='center';g.textBaseline='middle';g.lineJoin='round';G.say=G.say.filter(q=>{q.a-=dt;if(q.a<=0)return false;const z=q.big?Math.min(44,w*.092):Math.min(28,w*.066);g.font=`800 ${z}px Grandstander,Andika,sans-serif`;const half=g.measureText(q.t).width/2+8,a=Math.max(half,Math.min(w-half,q.x)),b=Math.max(floor-H*.2,q.y);g.globalAlpha=Math.min(1,q.a*3);g.lineWidth=z*.24;g.strokeStyle='#1b1f2a';g.strokeText(q.t,a,b);g.fillStyle='#ffe14a';g.fillText(q.t,a,b);return true});g.globalAlpha=1;g.restore();
  const b=$('gb');if(b){const on=G.cool<=0;b.classList.toggle('on',on);b.style.setProperty('--c',on?1:1-G.cool/(yr>3?7:5))}};
 /* a tap sends him there, and he follows a finger that stays down */
 let down1=null;const at=e=>{const r=cv.getBoundingClientRect();return[e.clientX-r.left,Math.max(floor,e.clientY-r.top)]},aim=p=>{G.to=p;last&&Math.hypot(p[0]-last.x,p[1]-last.y)>last.r+10&&(last=null)};
 cv.onpointerdown=e=>{e.preventDefault();cv.setPointerCapture?.(e.pointerId);down1=e.pointerId;last=null;if(!G.busy)aim(at(e))};cv.onpointermove=e=>{if(down1===e.pointerId&&!G.busy)aim(at(e))};cv.onpointerup=cv.onpointercancel=e=>{if(down1===e.pointerId)down1=null};
 const held=new Set,kd=e=>{if(e.key===' '&&e.type==='keydown'){e.preventDefault();if(!e.repeat)gas()}if(!DIR[e.key])return;const was=G.key;held[e.type==='keydown'?'add':'delete'](e.key);G.key=held.size?[...held].reduce((a,q)=>[a[0]+DIR[q][0],a[1]+DIR[q][1]],[0,0]):null;if(G.key&&!G.key[0]&&!G.key[1])G.key=null;if(was&&!G.key)G.to=null};for(const n of['keydown','keyup'])document.addEventListener(n,kd,true);stops.push(()=>{for(const n of['keydown','keyup'])document.removeEventListener(n,kd,true)});
 keyFn=q=>{if(q==='Enter')gas()};act={hear:()=>hear(x()),gas};Object.assign(G,{step,aim,puff:gas,want:()=>G.T.find(t=>!t.got&&t.u===U[G.need]),word:()=>x().w,floorY:()=>floor,H:()=>H,R:()=>R});
 let then=0,raf;const fr=t=>{raf=requestAnimationFrame(fr);const dt=Math.min(.033,(t-then)/1000||0);then=t;step(dt);draw(dt)};word();raf=requestAnimationFrame(fr);stops.push(()=>{cancelAnimationFrame(raf);BD=null})};
