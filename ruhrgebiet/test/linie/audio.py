import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
F=48000;D=42;N=D*F;r=np.random.default_rng(7);dry=np.zeros((N+F*8,2));wet=np.zeros_like(dry);T=lambda d:np.arange(int(d*F))/F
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

for t0,d,ch in((0,9.2,(38,45,50,57)),(7,8,(34,46,53,58)),(12.8,9.2,(41,48,53,60)),(20.6,8.6,(31,43,50,58,62)),(27.4,6,(33,45,52,57)),(31.6,7,(38,45,53,57,62)),(36.8,5.2,(38,50,57,62,65))):
    for j,m in enumerate(ch): strings(m,t0,d,.15/len(ch)**.6*(1.2 if j==0 else 1),850,pan=np.linspace(-.6,.6,len(ch))[j],rl=2.2)
for m,t0 in((74,.9),(69,2.6),(65,4.3),(70,7.4),(65,9.1),(62,10.8),(77,13.0),(72,14.8),(69,16.6),(72,18.4),(70,20.9),(67,22.7),(74,25.4),(70,27.1),(69,28.9),(64,30.6),(74,32.2),(69,34.4),(65,36.6),(74,38.2),(69,39.6)): piano(m,t0,.19,r.uniform(-.2,.2))
for m,t0 in((38,.9),(34,7.4),(41,13.0),(31,20.9),(33,28.9),(38,32.2),(38,38.2)): piano(m,t0,.22)
t=T(D)
q=T(4.2);ir=r.normal(size=(len(q),2))*(np.exp(-q*1.5)*(1-np.exp(-q*40)))[:,None];ir=np.stack([flt(ir[:,c],'low',3600) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
m=dry+.75*np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1);m=np.stack([flt(m[:N,c],'high',28) for c in(0,1)],1);m*=np.interp(t,[0,.8,40.6,42],[0,1,1,0])[:,None]
e=np.sqrt(np.convolve(np.pad((m[::480]**2).mean(1),300,mode='edge'),np.hanning(601)/300,'valid'));e=np.interp(np.arange(N),np.arange(len(e))*480,e);m=m*((e/np.median(e)+.05)**-.65)[:,None]*np.interp(t,[0,.8,40.4,42],[.4,1,1,0])[:,None]
m=np.tanh(m/np.percentile(abs(m),99.9)*.75);m/=abs(m).max()/.88;w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((m*32767).astype('<i2').tobytes())
print([round(float(20*np.log10(np.sqrt((m[i*F:(i+2)*F]**2).mean())+1e-9)),1) for i in range(0,D,2)])
