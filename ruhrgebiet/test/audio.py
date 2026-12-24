import numpy as np,wave
from scipy.signal import butter,sosfilt,fftconvolve
F=48000;N=20*F;r=np.random.default_rng(3);dry=np.zeros((N+F*4,2));wet=np.zeros_like(dry)
def flt(x,k,f): return sosfilt(butter(2,f,k,fs=F,output='sos'),x)
def put(x,t,g=1,pan=0,w=.3):
    i=int(t*F);x=np.asarray(x)*g;n=min(len(x),len(dry)-i);s=np.stack([x[:n]*np.sqrt((1-pan)/2),x[:n]*np.sqrt((1+pan)/2)],1)*1.4
    dry[i:i+n]+=s*(1-w*.5);wet[i:i+n]+=s*w
T=lambda d:np.arange(int(d*F))/F
def thud(f=48,d=.6,k=1.): t=T(d);return np.sin(2*np.pi*(f*t+f*1.2*k*(1-np.exp(-t*30))/30*3))*np.exp(-t*7)*(1-np.exp(-t*600))
def boom(d=3.): 
    t=T(d);x=np.sin(2*np.pi*(34*t+60*(1-np.exp(-t*9))/9))*np.exp(-t*1.6)
    return x+flt(r.normal(size=len(t)),'low',700)*np.exp(-t*7)*.9+flt(r.normal(size=len(t)),'high',2500)*np.exp(-t*22)*.12
def metal(f0=190,d=2.5):
    t=T(d);return sum(np.sin(2*np.pi*f0*m*t+m)*np.exp(-t*(1.6+m*.55))/(1+m*.25) for m in (1,1.52,2.41,2.93,4.17,5.43,6.8))*(1-np.exp(-t*900))
def sweep(d,f,env):
    n=int(d*F);x=r.normal(size=n);o=np.zeros(n);b=1024;w=np.hanning(2*b)
    for i in range(0,n-2*b,b):
        c=f(i/n);S=np.fft.rfft(x[i:i+2*b]);q=np.fft.rfftfreq(2*b,1/F);o[i:i+2*b]+=np.fft.irfft(S*np.exp(-(np.log2((q+1)/c)/.8)**2))*w
    return o/np.abs(o).max()*env(np.arange(n)/n)
def pad(notes,t0,d,g,cut=900,a=1.,rl=1.2):
    t=T(d);e=np.clip(t/a,0,1)**1.5*np.clip((d-t)/rl,0,1)
    for ch in (-1,1):
        x=0
        for m in notes:
            f=440*2**((m-69)/12)
            for de in (-.12,.05,.13):
                x=x+2*((f*2**(de*(1+.2*ch)/12)*t+r.random())%1)-1
        put(flt(flt(x,'low',cut),'low',cut)*e,t0,g/len(notes),ch*.8,.6)
# city: room tone, drone, pump heartbeat
put(flt(r.normal(size=20*F),'low',260)*np.interp(T(20),[0,.8,18.8,20],[0,1,1,0]),0,.10)
pad([38,45,50],0,4.4,.20,420,1.2,.9); pad([62,65,69],1.2,3.0,.05,1500,1.5,.7)
for b in (.5,1.7,2.9): put(thud(50),b,.55);put(thud(43),b+.26,.38)
# plunge
put(sweep(2.5,lambda u:2600*(.05**u),lambda u:np.sin(np.pi*np.clip(u,0,1))**1.4),3.35,.75,0,.35)
t=T(2.2);put(np.sin(2*np.pi*(120*t-20*t**2))*np.sin(np.pi*t/2.2)**2,3.6,.35)
for b in (4.3,4.52,4.72,4.93,5.16): put(metal(r.uniform(300,460),.5),b,.07,r.uniform(-.8,.8),.7)
put(boom(),5.75,.85)
# tunnel
pad([38,44,50],5.7,3.1,.17,380,.6,.8)
for b,p,f in((6.25,-.7,1500),(6.8,.5,1900),(7.15,-.2,1250),(7.7,.7,1700),(8.1,-.5,1400)):
    t=T(.09);put(np.sin(2*np.pi*(f*t+f*3*t**2))*np.exp(-t*55),b,.32,p,1.6)
# lamp
put(sweep(1.0,lambda u:500+900*u,lambda u:np.clip(u*6,0,1)*(1-u)**2),8.25,.4)
put(sweep(1.75,lambda u:300*(14**u),lambda u:u**2.5),8.5,.5)
t=T(1.75);put(np.sin(2*np.pi*(70*t+45*t**2))*(t/1.75)**2,8.5,.22)
put(boom(2.5),10.2,.8);put(metal(150,2),10.2,.12,0,.6)
# train chuffs, 100 bpm pulse
b=10.35;st=.30
while b<12.35:
    t=T(.28);put(flt(r.normal(size=len(t)),'band',(250,1900))*np.exp(-t*13)*(1-np.exp(-t*150)),b,.62,.25*np.sin(b*9),.35);put(thud(62,.25),b,.30);b+=st;st=max(.17,st*.93)
pad([38,45,53,57],10.2,2.5,.20,1100,.15,.4)
# headframe 1890
put(boom(),12.4,.9);put(metal(110,3),12.4,.16,0,.7)
put(sweep(1.4,lambda u:1500*(.2**u),lambda u:(1-u)**1.5*np.clip(u*20,0,1)),12.35,.4)
pad([34,41,50,53,58],12.4,3.1,.24,1000,.1,.5)
b=12.6;st=.11
while b<15.1: put(metal(r.uniform(620,700),.18),b,.05,.2,.4);b+=st;st*=1.13
for b in(13.6,14.8): put(thud(50),b,.5)
# today
put(sweep(1.1,lambda u:400*(9**u),lambda u:np.sin(np.pi*u)**1.2),15.0,.4)
put(boom(),15.25,.6)
pad([41,48,53,57,60],15.2,2.6,.22,1700,.5,1.);pad([38,45,53,57,62],17.2,2.8,.20,1500,.7,1.7)
for b,m in((15.4,72),(16.0,69),(16.6,65),(17.2,69),(18.4,62)):
    t=T(2.4);f=440*2**((m-69)/12);put(sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.6+k))/k**1.6 for k in(1,2,3,4)),b,.17,.15,1.)
put(boom(2),16.35,.5);put(metal(140,2),16.35,.08,0,.6)
for b in(18.0,19.0): put(thud(50),b,.55);put(thud(43),b+.26,.38)
t=T(2.6);ir=r.normal(size=(len(t),2))*np.exp(-t*2.6)[:,None];ir=np.stack([flt(ir[:,c],'low',4200) for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
m=dry+.55*np.stack([fftconvolve(wet[:,c],ir[:,c])[:len(dry)] for c in(0,1)],1)
m=m[:N];m=np.stack([flt(m[:,c],'high',26) for c in(0,1)],1);m*=np.interp(np.arange(N)/F,[0,.15,19.2,20],[0,1,1,0])[:,None]
m=np.tanh(m/np.percentile(abs(m),99.7)*.8);m/=abs(m).max()/.9
w=wave.open('a.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((m*32767).astype('<i2').tobytes())
print([round(float(20*np.log10(np.sqrt((m[i*F:(i+1)*F]**2).mean())+1e-9)),1) for i in range(20)])
