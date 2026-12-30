"""blender -b --factory-startup -P make_film_audio.py : the film sound of TimeStreet from real recordings (freesound.org, all CC0)."""
import aud, numpy as np, glob, os
F='C:/ohq/unreal/Shahrat/ImportFiles/Freesound/'; O='C:/ohq/unreal/Shahrat/ImportFiles/Audio/'; R=44100
def load(i, ch=1):
    d=aud.Sound(glob.glob(F+'%d_*.mp3'%i)[0]).rechannel(ch).resample(R,False).data().astype(np.float64); return d[:,0] if ch==1 else d
def cut(x,a,b,fi=.005,fo=.05):
    y=x[int(a*R):int(b*R)].copy(); n=len(y); i=min(int(fi*R),n); o=min(int(fo*R),n); s=(slice(None),None) if y.ndim>1 else slice(None)
    y[:i]*=np.linspace(0,1,i)[s]; y[n-o:]*=(np.cos(np.linspace(0,np.pi,o))*.5+.5)[s]; return y
def filt(x,lo=0,hi=30000,soft=.35):
    if x.ndim>1: return np.stack([filt(x[:,c],lo,hi,soft) for c in range(x.shape[1])],1)
    n=len(x)+R//2; f=np.fft.rfftfreq(n,1/R)+1e-6; g=1/np.sqrt(1+(lo/f)**6)/np.sqrt(1+(f/hi)**6); return np.fft.irfft(np.fft.rfft(x,n)*g,n)[:len(x)]
def speed(x,k):
    n=int(len(x)/k); p=np.arange(n)*k; f=lambda c:np.interp(p,np.arange(len(x)),c); return f(x) if x.ndim==1 else np.stack([f(x[:,c]) for c in range(x.shape[1])],1)
def rms(x): return np.sqrt((x**2).mean()+1e-15)
def peak(x,p): return x*(p/(abs(x).max()+1e-12))
def level(x,db): # loudness by the louder half, soft limited
    m=x if x.ndim==1 else x.mean(1); w=R//5; e=np.array([rms(m[i:i+w]) for i in range(0,max(1,len(m)-w),w)]); t=e[e>=np.median(e)]; y=x*(10**(db/20)/(np.sqrt((t**2).mean())+1e-12)); a=abs(y); return np.where(a>.6,np.sign(y)*(.6+.35*np.tanh((a-.6)/.35)),y)
def mix(*parts): # (sound, start seconds, gain)
    n=max(int(s*R)+len(x) for x,s,g in parts); st=any(x.ndim>1 for x,s,g in parts); y=np.zeros((n,2) if st else n)
    for x,s,g in parts:
        i=int(s*R); y[i:i+len(x)]+=g*(x[:,None] if st and x.ndim==1 else x)
    return y
def loop(x,s): # end melts into the beginning
    n=int(s*R); t=np.linspace(0,np.pi/2,n); t=t[:,None] if x.ndim>1 else t; y=x[:-n].copy(); y[:n]=x[:n]*np.sin(t)+x[-n:]*np.cos(t); return y
def room(x,sec=2.6,wet=.3,hi=3500,seed=3):
    g=np.random.RandomState(seed); n=int(sec*R); out=[]
    X=x if x.ndim>1 else np.stack([x,x],1); L=len(X)+n
    for c in range(2):
        h=filt(g.randn(n)*np.exp(-6.2*np.arange(n)/n),120,hi); h/=np.sqrt((h**2).sum()); w=np.fft.irfft(np.fft.rfft(X[:,c],L)*np.fft.rfft(h,L),L); d=np.zeros(L); d[:len(X)]=X[:,c]; out.append(d*(1-wet*.4)+w*wet)
    return np.stack(out,1)
def onsets(x,gap,count,win=.004):
    w=int(win*R); e=np.array([rms(x[i:i+w]) for i in range(0,len(x)-w,w)]); r=[]
    e=e.copy(); e[:int(.05/win)]=0; e[-int(.5/win):]=0
    for _ in range(count):
        i=int(e.argmax()); r.append(i*win); g=int(gap/win); e[max(0,i-g):i+g]=0
    return r
def save(name,x):
    x=np.clip(x,-.98,.98).astype(np.float32); x=x[:,None] if x.ndim==1 else x
    s=aud.Sound.buffer(np.ascontiguousarray(x),R); s.write(O+name+'.wav',R,x.shape[1],aud.FORMAT_S16,aud.CONTAINER_WAV,aud.CODEC_PCM); print('OUT %s %.1fs ch%d rms %.0f pk %.2f'%(name,len(x)/R,x.shape[1],20*np.log10(rms(x)),abs(x).max()))
quiet=lambda s:np.zeros(int(s*R))
# --- the score: one theme
theme=cut(load(536638,2),0,38.6,.02,2.5)
save('SW_MusicSad',level(mix((room(theme,3.2,.35),0,1),(quiet(3),41.5,0)),-19))
ghost=filt(room(speed(theme,.72),5,.75,1800),50,2400); save('SW_MusicDream',level(loop(ghost,4),-20))
d=cut(load(462723,2),0,31.4,.02,2); g=cut(load(447498,2),0,20.8,.02,1.5); lv=lambda x:level(x,-20)
save('SW_MusicMorning',mix((room(lv(d),2,.2),0,1),(room(lv(g),2,.2),32.5,1),(quiet(3),55,0)))
r=cut(load(523825,2),0,40,.02,2.5); save('SW_MusicClean',mix((room(level(r,-19),2.2,.22),0,1),(quiet(2),42,0)))
pn=load(755823,2); print('OUT piano len %.1f'%(len(pn)/R)); pn=cut(pn,0,len(pn)/R-.05,.5,3); save('SW_MusicMemory',mix((room(level(theme,-20),3,.3),0,1),(room(level(pn,-20),2.6,.22),37.5,1),(quiet(3),37.5+len(pn)/R+2.6,0)))
# --- places
amb=load(844313); save('SW_AmbStreet',level(loop(filt(cut(amb,1,66,.01,.01),70),5),-27))
b=load(117661,2)[:62*R]; k=load(752675,2)[:60*R]; n=min(len(b),len(k)); save('SW_AmbMemory',.3*np.tanh(1/.3*loop(level(filt(b[:n],120),-30)+level(filt(k[:n],200,1800),-40),5)))
save('SW_AmbHouse',level(loop(filt(cut(load(761024),2,25,.01,.01),40),3),-36))
# --- body
st=filt(load(244310),70); on=sorted(onsets(st,.35,14)); seg=[cut(st,t-.02,t+.30,.008,.14) for t in on]; seg.sort(key=lambda s:rms(s[len(s)//2:])/rms(s)); 
for i in range(6): save('SW_Step%d'%(i+1),.55*np.tanh(seg[i]*(.042/rms(seg[i]))/.55))
cl=filt(load(641383),150,9000); C=onsets(cl,.5,3)
cloth=[cut(cl,max(0,t-.15),t+.4,.05,.2) for t in C]
for i in range(3): save('SW_Cloth%d'%(i+1),peak(cloth[i],.4))
br=load(717167); bed=load(570599); bo=onsets(bed,2,2); foot=[filt(s,60,900) for s in seg[:2]]
save('SW_Wake',mix((peak(cut(br,0,1.75,.03,.3),.35),.15,1),(peak(filt(cut(bed,max(0,bo[0]-.4),bo[0]+1.4,.1,.5),60,5000),.3),1.6,1),(peak(cloth[0],.3),1.7,1),(peak(cloth[1],.3),2.7,1),(peak(filt(cut(bed,max(0,bo[1]-.3),bo[1]+1,.1,.4),60,5000),.22),2.8,1),(peak(foot[0],.35),3.35,1),(peak(foot[1],.3),3.95,1),(peak(cut(br,1.75,3.3,.03,.4),.14),4.0,1)))
hb=filt(load(787636),25,160); a=np.correlate(filt(abs(hb),0,8)[::200]-abs(hb).mean(),filt(abs(hb),0,8)[::200]-abs(hb).mean(),'full'); a=a[len(a)//2:]; lo=int(.45*R/200); P=(lo+int(a[lo:int(1.4*R/200)].argmax()))*200; k=max(1,int((len(hb)-R*.3)//P)); print('OUT heart period %.2f x%d'%(P/R,k)); save('SW_Heartbeat',peak(loop(hb[:k*P+int(.12*R)],.12),.8))
# --- the crash
hood=filt(load(329516),40,6000); hood=hood[int((onsets(hood,.3,1)[0]-.01)*R):]; crash=load(592388); body=load(673424); bt=onsets(body,.3,1)[0]; sub=load(263892)
save('SW_Impact',peak(room(mix((peak(hood[:3*R],1),0,1),(peak(cut(body,bt-.02,bt+.5),1),.01,.8),(peak(cut(sub,0,3,.002,1),1),0,.7),(peak(filt(cut(crash,0,2.6,.01,1),80,3500),1),.05,.22)),1.8,.18),.95))
save('SW_BodyFall',peak(filt(cut(body,bt-.03,bt+.55,.01,.2),50,3500),.5))
rg=load(738245)[:7*R]; t=np.arange(len(rg))/R; save('SW_Ringing',peak(rg*np.minimum(t/.25,1)*np.exp(-t/2.1)*np.clip((7-t)/1.5,0,1),.12))
save('SW_TireScreech',peak(cut(load(71738),5.7,8.9,.04,.9),.55))
h=load(871628); ho=onsets(h,.3,1)[0]; w=int(.004*R); e=np.array([rms(h[i:i+w]) for i in range(0,len(h)-w,w)]); on=np.where(e>.4*e.max())[0]; s0,s1=on[0]*w,on[-1]*w; body_=h[s0+int(.05*R):s1-int(.04*R)]; long=body_
while len(long)<1.25*R:
    n=int(.03*R); f=np.linspace(0,1,n); best=max(range(0,int(.012*R)),key=lambda q:float((long[-n:]*body_[q:q+n]).sum())); q=body_[best:]; long=np.concatenate([long[:-n],long[-n:]*(1-f)+q[:n]*f,q[n:]])
save('SW_CarHorn',peak(room(mix((cut(h,s0/R-.01,s1/R+.05),0,1),(cut(long,0,1.2,.02,.08),.42,1)),1.4,.15).mean(1),.5))
save('SW_CarEngine',level(loop(filt(cut(load(141457),.5,9.8,.01,.01),45,5000),1.5),-21))
# --- things
dr=load(256214); save('SW_DoorOpen',peak(cut(dr,.28,1.35,.03,.4),.4)); save('SW_DoorClose',peak(cut(dr,2.3,4.2,.08,.6),.5))
ck=filt(load(369870),300); T=sorted(onsets(ck,.8,6)); save('SW_ClockTick',peak(cut(ck,T[1]-.01,T[1]+.16,.003,.1),.4)); save('SW_ClockTock',peak(speed(cut(ck,T[2]-.01,T[2]+.16,.003,.1),.88),.36))
save('SW_BalloonPop',peak(cut(load(415125),0,.5,.001,.2),.6)); rub=filt(load(235535),250,6000); save('SW_Grab',peak(mix((peak(rub,1),0,.6),(peak(cloth[2],1),.05,.7)),.3))
ph=load(442730); save('SW_PhoneDrop',peak(cut(ph,onsets(ph,.3,1)[0]-.03,onsets(ph,.3,1)[0]+.55,.005,.2),.5))
sw=load(413851); so=sorted(onsets(sw,.6,6)); ts=[cut(sw,q-.01,q+.12,.003,.07) for q in so]
save('SW_ButtonBeep',peak(ts[0],.5)); save('SW_LightChange',peak(filt(ts[1],60,2500),.35)); save('SW_UiClick',peak(filt(ts[2],80,3000),.3)); save('SW_UiHover',peak(filt(ts[3],80,1500),.12)); save('SW_TalkChoice',peak(filt(ts[4],80,2500),.25)); save('SW_TalkOpen',peak(cloth[0],.25)); save('SW_UiOpen',peak(filt(cloth[1],100,4000),.22))
# --- time and tension, made from the same guitar
one=filt(load(536638,2),60); q=onsets(one.mean(1)[:12*R],.6,1)[0]; note=room(cut(one,q-.02,q+2,.005,1.2),3.5,.5)
save('SW_Rewind',peak(cut(cut(note,0,1.5,.001,.9)[::-1],0,1.5,.5,.12),.4)); save('SW_Hint',peak(cut(note,0,2.5,.005,1.5),.16)); save('SW_Fail',peak(filt(speed(note,.5),40,1500),.5))
save('SW_StingTwist',peak(np.concatenate([cut(sub,0,3.2,.002,.3)[::-1],cut(sub,0,3.2,.01,1.5)*.5]),.7)); save('SW_Whoosh',peak(filt(cut(sub,.1,2,.4,1.2),30,400),.35))
# --- they laugh
save('SW_KidLaugh1',level(cut(load(434108),.3,6.4,.05,.5),-20)); save('SW_DadLaugh',level(cut(load(720133),0,3.25,.02,.4),-21))
