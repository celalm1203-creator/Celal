import numpy as np,subprocess,wave
from scipy.signal import butter,sosfilt
F=48000;D=34.4;N=int(D*F);r=np.random.default_rng(5);t=np.arange(N)/F
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../a/z/CELAL1/S1.mp3','-ac','1','-ar',str(F),'-f','f32le','-'],capture_output=True).stdout,'f4')
V=np.zeros(N)
for a,b,o in((0,4.70,2.0),(4.70,10.64,3.5),(10.66,19.46,4.2),(19.46,24.22,4.4)):
    s=v[int(a*F):int(b*F)].copy();k=int(.03*F);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int((a+o)*F);V[i:i+len(s)]+=s
fl=lambda x,k,f:sosfilt(butter(2,f,k,fs=F,output='sos'),x);nz=lambda k,f:(lambda y:y/y.std())(fl(r.normal(size=N),k,f));ev=lambda *p:np.interp(t,p[::2],p[1::2]);lfo=lambda f,d,p=0:1+d*np.sin(2*np.pi*f*t+p)
def st(x,p=0): return np.stack([x*np.sqrt((1-p)/2),x*np.sqrt((1+p)/2)],1)*1.41
A=np.zeros((N,2))
for p in(-.6,.6):                                                # natural room of each place, very quiet, no music
    A+=st(nz('low',130)*lfo(.21,.3,p)*ev(0,0,.8,.9,4.2,.9,5,.12,11,.05,11.7,.9,14.6,.9,14.8,.1,16.2,.1,17.2,1.1,19,1.0,20,.12,33,.1),p)*.020      # tunnel air, the ground moving
    A+=st(nz('band',(300,1100))*lfo(.43,.5,p)*lfo(.9,.3,2*p)*ev(4.4,0,5.6,.8,7.6,1,8.8,0),p)*.013                                       # water rising
    A+=st(nz('band',(200,900))*lfo(.17,.4,p*3)*ev(8.4,0,9,.7,11,.6,11.4,0,14.7,0,15.2,.5,23,.45,23.7,0,26.6,0,27,.6,29,1,33,.8),p)*.009   # wind
    A+=st(nz('band',(700,5200))*ev(25.5,0,25.6,1,26.55,1,26.7,0),p)*.017                                                                 # jet
A+=st(nz('band',(400,2600))*(.5+.5*np.maximum(0,np.sin(2*np.pi*2.1*t))**3)*ev(23.72,0,23.8,1,25.5,1,25.6,0))*.012;A+=st(np.sin(2*np.pi*49*t)*lfo(4.2,.5)*ev(23.72,0,23.8,1,25.5,1,25.6,0))*.010  # pump
for b,p,f in((.9,-.5,1200),(2.0,.6,1600),(3.6,-.2,1350),(11.9,.5,1500),(12.8,-.6,1150),(13.9,.2,1700)):
    q=np.arange(int(.9*F))/F;d=sum(np.sin(2*np.pi*(f*x+f*2.4*x**2))*np.exp(-x*38)*(x>0)*g for g,x in((1,q),(.35,np.clip(q-.13,0,None)),(.18,np.clip(q-.29,0,None))));i=int(b*F);A[i:i+len(q)]+=st(d,p)*.035
A+=st(nz('low',90)*ev(10.6,0,11.2,1,11.9,0)*1.0+nz('band',(250,1500))*ev(7.9,0,8.7,.45,9.3,0)*.6+nz('band',(120,500))*ev(23.2,0,23.7,.5,24.1,0)*.5)*.030
e=np.sqrt(np.convolve(V**2,np.ones(9600)/9600,'same'));duck=1-.45*np.clip(e/.05,0,1);o=st(V)*.9+A*duck[:,None]*1.5;o*=np.interp(t,[0,.3,33.4,34.4],[0,1,1,0])[:,None]
print('amb',20*np.log10(np.sqrt((A*1.5)[int(6.8*F):int(8*F)].std()**2)),'max',abs(o).max());o/=max(1,abs(o).max()/.97);w=wave.open('snd3.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((o*32767).astype('<i2').tobytes())
