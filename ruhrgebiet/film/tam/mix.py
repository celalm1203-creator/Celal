import sys;sys.argv=['x','none'];from film import SH,OFF,PT,END,T0,tm
import numpy as np,subprocess,wave;from scipy.signal import butter,sosfilt
F=48000;N=int(END*F);r=np.random.default_rng(5);t=np.arange(N)/F
fl=lambda x,k,f:sosfilt(butter(2,f,k,fs=F,output='sos'),x).astype('f4')
V=np.zeros(N,'f4');A=np.zeros((N,2),'f4');lev=[]
for i in range(1,14):
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'../a/z/CELAL1/S{i}.mp3','-ac','1','-ar',str(F),'-f','f32le','-'],capture_output=True).stdout,'f4').copy();lev.append(np.sqrt((v[np.abs(v)>.02]**2).mean()));v*=lev[0]/lev[-1]
    if i==1: v=v[int(24.27*F):]
    k=int(.02*F);v[:k]*=np.linspace(0,1,k);v[-k:]*=np.linspace(1,0,k);o=int((OFF[i]+(24.27 if i==1 else 0))*F);V[o:o+len(v)]+=v
def env(n,a=.6,b=.8): e=np.ones(n,'f4');x,y=min(int(a*F),n//2),min(int(b*F),n//2);e[:x]=np.sin(np.linspace(0,np.pi/2,x))**2;e[-y:]=np.cos(np.linspace(0,np.pi/2,y))**2;return e
def add(st,d,mk,g):
    i=int(st*F);n=min(int(d*F),N-i)
    for c in(0,1): x=mk(n,c);A[i:i+n,c]+=(x/(x.std()+1e-9)*env(n)*g).astype('f4')
q=lambda n:np.arange(n)/F
nz=lambda n,k,f:fl(r.normal(size=n),k,f)
wind=lambda n,c:nz(n,'low',420)*(1+.35*np.sin(2*np.pi*.13*q(n)+c))
def train(n,c): u=q(n);ph=(u*3.3)%1;return nz(n,'band',(180,1700))*np.exp(-ph*5)*np.clip(ph/.10,0,1)**2*(1+.3*(np.floor(u*3.3)%4==0))+.35*nz(n,'low',110)
forge=lambda n,c:nz(n,'low',320)*(1+.22*np.sin(2*np.pi*.37*q(n)+c)+.12*np.sin(2*np.pi*1.1*q(n)+2*c))   # soft breath of the fire, no crackle
water=lambda n,c:nz(n,'band',(350,3800))*(1+.25*np.sin(2*np.pi*.5*q(n)+c))
flood=lambda n,c:nz(n,'low',750)*(1+.2*np.sin(2*np.pi*.7*q(n)+c))
def machine(n,c): u=q(n);return nz(n,'band',(120,900))*(.5+.5*np.maximum(0,np.sin(2*np.pi*1.15*u))**2)+.02*np.sin(2*np.pi*50*u)
def props(n,c): u=q(n);return (sum(np.sin(2*np.pi*f*u+c)*.5 for f in(78,81.5,156,163))+1.2*nz(n,'low',240))*np.linspace(.25,1.5,n)
hall=lambda n,c:nz(n,'band',(90,380))
KIND={('S',1,'Das ist der Preis'):0}
W={'Wie wurde':(wind,.010),'Und warum':(machine,.010),'Um achtzehnhundert':(wind,.011),'Nach Kohle':(wind,.008),'Dann kommt':(machine,.012),'Sie pumpt':(machine,.009),'Und Europa':(train,.012),'Aber woher':(train,.008),'und fahren':(hall,.008),'Essen,':(wind,.007),'Er hinterlässt':(forge,.010),'Seine Witwe':(forge,.007),'Jahrelang':(forge,.012),'Und wenn bei':(train,.017),'Und unter Tage':(hall,.010),'Hitze.':(hall,.010),'Ein einziger':(forge,.008),'Die deutsche Regierung':(wind,.007),'Aber wer bezahlt':(machine,.010),'Zehn Jahre':(wind,.010),'Die Hochöfen':(forge,.015),'Für Panzer':(hall,.011),'Doch als der Krieg':(hall,.009),'Viele hungern':(wind,.012),'In der Nacht':(props,.016),'Sie werfen':(props,.010),'Die Mauer bricht':(flood,.020),'rast durch':(flood,.022),'Unter ihnen':(wind,.008),'Zwei Jahre später':(wind,.009),'Wie viele':(hall,.007),'Deutschland friert':(wind,.012),'Also müssen':(wind,.011),'Bergkamen,':(wind,.008),'Und trotzdem':(hall,.008),'Der Himmel':(wind,.009),'Niemand ahnt':(wind,.009),'Neunzehnhundertachtundfünfzig':(wind,.007),'Kohle aus':(water,.007),'Dann trifft':(forge,.012),'Hundertsechzig':(wind,.009),'Doch das Werk':(forge,.008),'Nach der Jahrtausendwende':(wind,.008),'Und was macht':(wind,.010),'Es lässt':(water,.007),'Bottrop,':(wind,.009),'fährt ein':(machine,.013),'Aber das ist':(wind,.009),'Und tief unter':(wind,.008),'arbeitet noch':(machine,.012),'Sie fördert Wasser':(water,.012),'Die Zechen sind':(wind,.010)}
seen=set()
for st,f,x,tr,p,c,d in SH:
    if c in W and (p,c) not in seen: seen.add((p,c));add(st,d,*W[c])
def pulse(at,g,f=46,d=1.2): u=q(int(d*F));x=np.sin(2*np.pi*(f*u+3*(1-np.exp(-u*18))))*np.exp(-u*5)*(1-np.exp(-u*160));i=int(at*F);n=min(len(x),N-i);A[i:i+n]+=(x[:n]*g)[:,None].astype('f4')
k=tm(9,'eine Explosion');u=q(int(5*F));b=(np.sin(2*np.pi*(30*u+12*(1-np.exp(-u*6))))*np.exp(-u*.9)*.5+nz(len(u),'low',160)*np.exp(-u*1.1)*2.6)*(1-np.exp(-u*60));i=int(k*F);A[i:i+len(b)]+=(b*.34)[:,None].astype('f4')
kf=tm(13,'Für immer');b=kf-8.4*0-4.
for j in range(9):
    a=tm(13,'Aber die Pumpen')-.4+j*1.05
    if a<END-1: g=.085*(1 if a<kf+2 else max(0,1-(a-kf-2)/5));pulse(a,g);pulse(a+.27,g*.65,40)
_k=np.sqrt(np.convolve((A**2).max(1)[::48],np.ones(5)/5,'same'));qk=slice(int((tm(9,'eine Explosion')-.2)*F),int((tm(9,'eine Explosion')+5)*F));_a=np.abs(A).max(1);_m=np.ones(N,bool);_m[qk]=False;_m[int((tm(13,'Aber die Pumpen')-1)*F):]=False;print('ortam en yuksek tepe dB',round(float(20*np.log10(_a[_m].max())),1),'saniye',round(float(np.argmax(_a*_m)/F),1))
e=np.sqrt(np.convolve(np.pad(V,(0,0))[::48]**2,np.ones(200)/200,'same'));e=np.interp(t,np.arange(len(e))*48/F,e).astype('f4');o=np.stack([V*.9]*2,1)+A*(1.25-.5*np.clip(e/.05,0,1))[:,None]
s=subprocess.run(['ffmpeg','-v','error','-i','../x/snd3.wav','-f','f32le','-ac','2','-ar',str(F),'-'],capture_output=True).stdout;s=np.frombuffer(s,'f4').reshape(-1,2);o[:len(s)]+=s[:N];o*=np.interp(t,[0,END-1.,END],[1,1,0])[:,None].astype('f4');print('lev',np.round(lev,3),'peak',abs(o).max(),'end',END);o/=max(1,abs(o).max()/.96)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((o*32767).astype('<i2').tobytes())
