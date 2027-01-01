#!/usr/bin/env python3
"""Make every sound effect in ../voice/sfx.mp3: soft wooden and marimba sounds, silly noises and Sssid's own lines.
Same needs as voice.py, plus scipy. Run it, then run voice.py index."""
import json,os,subprocess,numpy as np
from scipy.signal import iirpeak,lfilter,butter,resample
import voice as v
SR=v.SR;R=np.random.default_rng(7);T=lambda d:np.arange(int(d*SR))/SR
def norm(a,p):return a/np.abs(a).max()*p
def fade(a,i=.002,o=.02):n,m=max(1,int(i*SR)),int(o*SR);a=a.copy();a[:n]*=np.linspace(0,1,n);a[-m:]*=np.linspace(1,0,m);return a
def bar(f,d=.7):  # a marimba bar: a warm main note and a quick woody knock
    t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*7)+.28*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*26)+.1*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*60)
def tune(ns,gap,d=.8,hold=1.3):
    a=np.zeros(int((gap*len(ns)+hold)*SR))
    for i,n in enumerate(ns):
        for k in (n if isinstance(n,tuple) else (n,)):
            b=bar(440*2**((k-69)/12),d if i<len(ns)-1 else hold);s=int(i*gap*SR);a[s:s+len(b)]+=b[:len(a)-s]
    return a
def low(a,f,o=2):return lfilter(*butter(o,f/(SR/2)),a)
def band(a,lo,hi):return lfilter(*butter(2,[lo/(SR/2),hi/(SR/2)],'band'),a)
def sweep(fs,d):t=T(d);f=np.interp(t,np.linspace(0,d,len(fs)),fs);return np.sin(2*np.pi*np.cumsum(f)/SR)
def fart(d,fs,wet=.3,flap=0):
    """Lips flapping: uneven puffs of air through a few soft resonances."""
    n=int(d*SR);t=T(d);f=np.interp(t,np.linspace(0,d,len(fs)),fs);j=low(R.standard_normal(n),14);f=f*(1+.16*j/np.abs(j).max())
    ph=np.cumsum(f)/SR;fr=ph%1;cyc=ph.astype(int);amp=R.uniform(.62,1,cyc.max()+2)[cyc]
    puff=np.where(fr<.42,np.sin(np.pi*fr/.42)**1.6,0)*amp;src=puff-.32*amp+puff*R.standard_normal(n)*wet
    out=low(src,900)*.6
    for c,q,g in((190,3,.9),(430,4,.8),(840,5,.42),(1500,5,.16)):out+=lfilter(*iirpeak(c/(SR/2),q),src)*g
    env=np.minimum(1,t/.018)*np.clip((d-t)/.07,0,1)**.6
    if flap:env=env*np.where(t>d*(1-flap),.35+.65*(np.sin(2*np.pi*np.interp(t,[0,d],[15,9])*t)>-.1),1);env=low(env,90)
    return np.tanh(out*env*1.6)
def sneeze():
    t=T(.42);return band(R.standard_normal(len(t)),900,5200)*np.minimum(1,t/.01)*np.exp(-t*9)+.5*low(R.standard_normal(len(t)),500)*np.exp(-t*16)
def burp(d,fs,gurgle=.35):
    """Air bubbling up through a throat: uneven slow pulses through the open-mouth sounds of "uuurp"."""
    n=int(d*SR);t=T(d);f=np.interp(t,np.linspace(0,d,len(fs)),fs);j=low(R.standard_normal(n),22);f=f*(1+.3*j/np.abs(j).max());ph=np.cumsum(f)/SR;fr=ph%1;cyc=ph.astype(int);amp=R.uniform(.35,1,cyc.max()+2)[cyc]
    src=np.exp(-fr*7)*amp+np.where(fr<.3,R.standard_normal(n)*gurgle*amp,0);out=np.zeros(n);k=int(n*.72)
    for (a,b),q,g in(((330,560),5,1.0),((760,980),6,.75),((2300,2100),8,.22),((150,120),3,.7)):
        x=lfilter(*iirpeak(a/(SR/2),q),src);y=lfilter(*iirpeak(b/(SR/2),q),src);w=np.clip(t/(d*.45),0,1);out+=(x*(1-w)+y*w)*g
    env=np.minimum(1,t/.03)*np.clip((d-t)/.12,0,1)**.7;pop=np.zeros(n);pop[k:]=np.exp(-np.arange(n-k)/SR*60);return np.tanh((out-out.mean())*env*2.6)
def hiss():t=T(1.1);return band(R.standard_normal(len(t)),3000,8200)*np.sin(np.pi*t/1.1)**1.5*(.65+.35*np.sin(2*np.pi*5.5*t))
def buzz():t=T(2.0);f=165+22*np.sin(2*np.pi*1.4*t)+9*np.sin(2*np.pi*5.3*t);ph=np.cumsum(f)/SR;return low(2*(ph%1)-1,2600)*np.sin(np.pi*t/2.0)**.6*(.55+.45*np.sin(2*np.pi*.67*t+1))
def gulp():t=T(.3);return np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.09,.16,.3],[420,150,190,520]))/SR)*np.exp(-t*8)*np.minimum(1,t/.008)
def thud():t=T(.35);return np.sin(2*np.pi*np.cumsum(95*np.exp(-t*9)+42)/SR)*np.exp(-t*12)+.35*low(R.standard_normal(len(t)),420)*np.exp(-t*26)
def sid(s,speed=1.0,up=None,voice=None):
    up=v.SID_UP if up is None else up;voice=v.SID if voice is None else voice
    a,_=v.K.create(s,voice=voice,speed=speed/up*1.08,lang='en-gb');return v.tidy(resample(a,int(len(a)/up)).astype(np.float32))
t=T(.09);tick=low(R.standard_normal(len(t)),2600)*np.exp(-t*170)*.8+np.sin(2*np.pi*720*t)*np.exp(-t*75)
b=T(.3);t4=T(.55)
S=dict(tick=norm(tick,.3),pop=norm(sweep([420,760],.08)*np.exp(-T(.08)*24),.3),pluck=norm(bar(523.25,.45),.42),
yes=norm(tune([72,76,79,84],.085),.5),no=norm(low(sweep([330,215,190],.3)*np.exp(-b*7),900),.36),
win=norm(tune([67,72,76,79,76,79,(72,76,79,84)],.12),.55),gold=norm(tune([79,84,88,91,(84,88,96)],.075),.45),
toot1=norm(fart(.5,[120,98,104,150]),.62),toot2=norm(fart(.34,[210,175,260],.2),.55),toot3=norm(fart(.75,[92,78,84,70,62],.4,.45),.65),toot4=norm(fart(.62,[150,105,120,95,230],.3),.6),
big1=norm(fart(1.25,[70,96,82,104,76,64,58],.45,.4),.75),big2=norm(fart(1.1,[135,92,86,110,80,170],.4,.2),.75),
sneeze=norm(sneeze(),.5),thud=norm(thud(),.7),boing=norm(sweep([180,420,300,390,320,360,335],.55)*np.exp(-t4*5),.4),
wobble=norm(sweep([520,380,470,330,420,280,370,240,310,200],1.0)*np.exp(-T(1.0)*1.4),.3),slide=norm(sweep([330,560,1050],.5)*np.minimum(1,(.5-T(.5))/.1),.28))
S.update(burp1=norm(burp(.85,[62,78,70,88,74,60]),.72),burp2=norm(burp(.5,[80,98,84]),.68),burp3=norm(burp(1.35,[54,70,60,82,66,76,58,50],.45),.75),hiss=norm(hiss(),.16),buzz=norm(buzz(),.16),gulp=norm(gulp(),.42))
def rattle():
    t=T(1.0);return band(R.standard_normal(len(t)),2600,8800)*(.5+.5*np.sign(np.sin(2*np.pi*23*t)))*np.minimum(1,t/.05)*np.clip((1.0-t)/.25,0,1)
def splash():
    t=T(1.1);a=band(R.standard_normal(len(t)),700,6000)*np.minimum(1,t/.04)*np.clip((1.1-t)/.35,0,1)*(.7+.3*np.sin(2*np.pi*11*t))
    for i in range(9):s=int(R.uniform(.05,.95)*SR);b=sweep([500+90*i,1100+120*i],.07)*np.exp(-T(.07)*30)*1.6;m=min(len(b),len(a)-s);a[s:s+m]+=b[:m]
    return a
def roar():
    t=T(1.25);a=burp(1.25,[92,120,104,112,96,84,70],.8);w=low(R.standard_normal(len(t)),1500)*np.minimum(1,t/.15)*np.clip((1.25-t)/.45,0,1);return a/np.abs(a).max()+1.1*w/np.abs(w).max()
S.update(rattle=norm(rattle(),.26),splash=norm(splash(),.32),roar=norm(roar(),.6),boo=norm(sweep([330,520,470,300,210],.8)*(1+.25*np.sin(2*np.pi*7*T(.8)))*np.sin(np.pi*T(.8)/.8)**.7,.36),
beep=norm(np.tanh(3*sweep([660,660],.14))*np.minimum(1,(.14-T(.14))/.03),.17),twinkle=norm(tune([88,95,91,100,96,103],.09,.5,.9),.3))
v.setup()
for k,s in dict(excuse='Excuse me!',whoops='Whoopsie!',pardon='Pardon me!',notme="That wasn't me!",achoo='Ah, choo!',silly='Hee hee hee!').items():S['s_'+k]=sid(s)
# what each snake in the marketplace says: words, voice, pitch
OWN=dict(rattles=("Shake, shake, shake!",'bm_fable',1.18),splash=("Splish, splash!",'bf_isabella',1.3),dusty=("You can't see me!",'bm_lewis',1.12),coco=("Bow to the queen!",'bf_alice',.96),
boo=("Boo! Did I scare you?",'bm_daniel',1.3),bolts=("Hello. I am a robot.",'bm_george',1.12),cosmo=("Up, up and away!",'bf_lily',1.25),blaze=("Oops! Hot breath!",'bm_lewis',.95))
for k,(s,vo,up) in OWN.items():S['s_'+k]=sid(s,1.0,up,vo)
x=[np.zeros(int(.2*SR))];idx={}
for k,a in S.items():
    if not k.startswith('s_'):a=fade(a)
    idx[k]=[round(sum(map(len,x))/SR,4),round(len(a)/SR,3)];x+=[a,np.zeros(int(.2*SR))]
x=np.concatenate(x).astype(np.float32);idx['on']=round(int(np.argmax(np.abs(x)>.03))/SR,4)
os.makedirs(v.OUT,exist_ok=True);subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','80k',v.OUT+'/sfx.mp3'],input=x.tobytes(),check=True)
json.dump(idx,open(v.TTS+'/out/sfx.json','w'));print(len(x)/SR,idx)
if __name__=='__main__':
    for k in('s_excuse','s_whoops','s_pardon','s_notme','s_achoo',*('s_'+k for k in OWN)):print(k,v.listen(S[k]))
