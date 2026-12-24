import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
F=48000;D=40;N=D*F;r=np.random.default_rng(7);dry=np.zeros((N+F*8,2));wet=np.zeros_like(dry);T=lambda d:np.arange(int(d*F))/F
def flt(x,k,f,o=2): return sosfilt(butter(o,f,k,fs=F,output='sos'),x)
def put(x,t,g=1,pan=0,w=.4):
    i=int(t*F);n=min(len(x),len(dry)-i);s=np.stack([x[:n]*np.sqrt((1-pan)/2),x[:n]*np.sqrt((1+pan)/2)],1)*1.4*g;dry[i:i+n]+=s*(1-w*.6);wet[i:i+n]+=s*w
hz=lambda m:440*2**((m-69)/12)
def env(t,d,a,rl): return np.sin(np.pi/2*np.clip(t/a,0,1))**2*np.sin(np.pi/2*np.clip((d-t)/rl,0,1))**2
def strings(m,t0,d,g,cut=1100,a=2.2,rl=2.6,pan=0):         # ensemble of slightly detuned, vibrating bowed voices
    t=T(d);x=0
    for k in range(6):
        v=1+.0022*np.sin(2*np.pi*(4.6+.25*k)*t+r.random()*6)*np.clip(t/1.5,0,1);f=hz(m)*(1+r.normal()*.0017)*v;p=np.cumsum(f)/F+r.random();x=x+(2*(p%1)-1)*(1+.15*np.sin(2*np.pi*.17*t+k))
    x=flt(flt(x,'low',cut),'low',cut*1.6)+.03*flt(r.normal(size=len(t)),'band',(1500,4000));put(x/6*env(t,d,a,rl),t0,g,pan,.75)
def piano(m,t0,g,pan=0):
    d=6.;t=T(d);f=hz(m);x=0
    for k in range(1,9): x=x+np.sin(2*np.pi*f*k*np.sqrt(1+.0004*k*k)*t+k)*np.exp(-t*(.55+.33*k+f/900))/k**1.55*(1+.25*np.cos(2*np.pi*.6*k*t))
    x=x+flt(r.normal(size=len(t)),'band',(200,900))*np.exp(-t*45)*.25;put(x*(1-np.exp(-t*260))*np.clip((d-t)/.6,0,1),t0,g,pan,.9)
# harmony moves once per scene: Dm | Bb | Gm | Dm/A | A | Dm | Bb | F | Dm
for t0,d,ch in((0,8.6,(38,45,50,53)),(6.6,8,(34,46,50,53)),(13,7.2,(31,43,50,55,58)),(18.4,5.6,(33,45,50,57)),(22.4,5,(33,45,49,52,57)),(25.8,6,(38,45,53,57,62)),(30.2,4.8,(34,46,53,58,62)),(33.6,4.8,(41,48,53,57,65)),(36.6,3.9,(38,50,57,62,65))):
    for j,m in enumerate(ch): strings(m,t0,d,.20/len(ch)**.6*(1.25 if j==0 else 1),900 if t0<25 else 1300,pan=np.linspace(-.6,.6,len(ch))[j],rl=2.2 if t0<36 else 1.6)
# cello line
for m,t0,d in((57,2.6,3.4),(53,5.4,3.6),(50,8.4,4.2),(55,14.2,3.2),(53,16.8,2.8),(52,19.2,4),(57,25.8,3.),(62,28.2,3.4),(65,31,3.6),(64,33.8,2.2),(62,35.6,4)): strings(m,t0,d,.13,1500,.9,1.3,.12)
for m,t0 in((74,1.0),(69,2.9),(65,4.8),(70,7.6),(65,10.2),(67,14.6),(62,16.8),(69,20.2),(64,22.8),(74,26.4),(77,29.6),(74,31.4),(72,34.3),(69,35.2),(74,36.8)): piano(m,t0,.15,r.uniform(-.25,.25))
for m,t0 in((38,1.0),(34,7.6),(31,14.6),(38,26.4),(41,34.3)): piano(m,t0,.20)
# places, kept quiet: wind, the shaft, water, flame, steam, birds of a calm morning
t=T(D);nz=lambda k,f:flt(r.normal(size=N),k,f);ev=lambda *p:np.interp(t,p[::2],p[1::2]);lfo=1+.35*np.sin(2*np.pi*.13*t)+.2*np.sin(2*np.pi*.31*t+1)
put(nz('low',420)*lfo*ev(0,.6,6,1,9,.3,13,.2,30,.2,34,.7,40,.7),0,.055)
put(nz('low',95)*ev(6,0,10,1,13.5,.5,16,0),0,.5);put(nz('band',(180,700))*lfo*ev(6.8,0,10.2,1,13.4,0),0,.06)
for k in range(3): put(nz('band',(350+300*k,900+600*k))*(1+.6*np.sin(2*np.pi*(.4+.23*k)*t+k))*ev(14.4,0,18,1,21,.7,23.4,0),0,.034,(-.6,0,.6)[k],.6)
for b in np.r_[13.3,14.1,15.2,15.9,17.1,18.3,19.0,20.2]:
    q=T(.12);f=r.uniform(900,1700);put(np.sin(2*np.pi*(f*q+f*2.6*q**2))*np.exp(-q*42),b,.10,r.uniform(-.8,.8),2.2)
b=23.4
while b<28.2: q=T(1.3);put(flt(r.normal(size=len(q)),'band',(250,1500))*np.sin(np.pi*q/1.3)**2*np.exp(-q*1.5),b,.10*np.interp(b,[23.4,24.5,27,28.4],[.3,1,1,.2]),.2,.6);b+=1.27
for b in (1.,2.5,4.,5.5,38.2): q=T(.7);put(np.sin(2*np.pi*46*q)*np.exp(-q*6)*(1-np.exp(-q*90)),b,.15)
for b,g in((13.4,.20),(26.4,.16),(34.3,.17)): q=T(4);put(np.sin(2*np.pi*(36*q+3*(1-np.exp(-q*5))))*np.exp(-q*1.1)*(1-np.exp(-q*25)),b,g)
q=T(4.2);ir=r.normal(size=(len(q),2))*(np.exp(-q*1.5)*(1-np.exp(-q*40)))[:,None];ir=np.stack([flt(ir[:,c],'low',3600) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
m=dry+.75*np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1);m=np.stack([flt(m[:N,c],'high',28) for c in(0,1)],1);m*=np.interp(t,[0,.8,38.4,40],[0,1,1,0])[:,None]
e=np.sqrt(np.convolve(np.pad((m[::480]**2).mean(1),300,mode='edge'),np.hanning(601)/300,'valid'));e=np.interp(np.arange(N),np.arange(len(e))*480,e);m=m*((e/np.median(e)+.05)**-.65)[:,None]*np.interp(t,[0,.8,38.2,40],[.4,1,1,0])[:,None]
m=np.tanh(m/np.percentile(abs(m),99.9)*.75);m/=abs(m).max()/.88;w=wave.open('a2.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((m*32767).astype('<i2').tobytes())
print([round(float(20*np.log10(np.sqrt((m[i*F:(i+2)*F]**2).mean())+1e-9)),1) for i in range(0,D,2)])
