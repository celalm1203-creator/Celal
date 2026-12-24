import cv2,numpy as np,sys,os,onnxruntime as ort,time
cv2.setNumThreads(1);W,H=1920,1080;f4=np.float32;Z='../g/z/';op=ort.SessionOptions();op.intra_op_num_threads=2
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def sr(im):                                                   # x4 super resolution for small archive scans
    s=ort.InferenceSession('../t/dl/sr.onnx',op);h,w=im.shape[:2];T,p=256,16;st=T-2*p;P=cv2.copyMakeBorder(im,p,p+T,p,p+T,cv2.BORDER_REFLECT);o=np.zeros((h*4+T*4,w*4+T*4,3),'u1')
    for y in range(0,h,st):
        for x in range(0,w,st):
            r=s.run(None,{s.get_inputs()[0].name:P[y:y+T,x:x+T,::-1].astype(f4).transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[:,:,::-1];o[y*4:(y+st)*4,x*4:(x+st)*4]=(r[p*4:-p*4,p*4:-p*4].clip(0,1)*255)
    return o[:h*4,:w*4]
def depth(im):
    s=ort.InferenceSession('../t/dl/depth.onnx',op);h,w=im.shape[:2];x=cv2.resize(im,(924,int(924*h/w)//14*14),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(f4)
    d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze();d=(d-d.min())/(d.max()-d.min());return cv2.GaussianBlur(cv2.dilate(cv2.resize(d,(960,540)),np.ones((3,3))),(0,0),1.5).astype(f4)
X,Y=np.meshgrid(np.arange(W,dtype=f4),np.arange(H,dtype=f4));VIG=(1-.45*ss(.5,1.3,np.hypot((X-960)/1150,(Y-540)/760)))[:,:,None]
def grade(o,mono=.6,gain=1.,tint=(.93,.99,1.05),con=1.12):    # one look for every source: restrained colour, warm light, deep shadow
    o=o.astype(f4)*gain;g=(o@np.array([.114,.587,.299],f4))[:,:,None];o=o*(1-mono)+g*mono*np.array(tint,f4)
    o=(o-110)*con+104;sh=np.clip(1-g/120,0,1);o+=sh*np.array([5,2,-2],f4);return o*VIG
def save(n,i,o):
    g=np.random.default_rng(i).normal(size=(540,960)).astype(f4);o=o+cv2.resize(g,(W,H))[:,:,None]*4.2;cv2.imwrite(f'v/{n}{i:03}.jpg',o.clip(0,255).astype('u1'),[1,95])
def par(im,d,c,z,tz,tx,ty=0):                                 # im is 16:9; true parallax from the depth map
    h,w=im.shape[:2];x0=(X-960)/z+960;y0=(Y-c)/z+c;x,y=x0,y0
    for _ in range(5): q=cv2.remap(d,x/2,y/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.5;x=x0+(-tz*(x0-960)*q)+tx*q;y=y0-tz*(y0-c)*q+ty*q
    return cv2.remap(im,x*w/W,y*h/H,cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def crop(im,x0,y0,w): return im[int(y0):int(y0+w*9/16),int(x0):int(x0+w)]
def vid(f,t0,n,fps,fx):
    c=cv2.VideoCapture(Z+f);r=c.get(5);c.set(1,int(t0*r));j=int(t0*r)-1;im=None
    for i in range(n):
        while j<int((t0+i/30)*r): ok,q=c.read();j+=1;im=q if ok else im
        fx(i,im)
def A():
    def fx(i,im): u=i/90;w=1920/(1.34+.05*u);save('a',i,grade(cv2.resize(crop(im,(1920-w)*.36,(1080-w*9/16)*.9,w),(W,H),interpolation=cv2.INTER_CUBIC),1,1.05,(.92,.985,1.04)))
    vid('S1_01.mp4',12,90,30,fx)
def B():                                                      # Krupp works, 1908 photograph, with the water coming up
    u=sr(cv2.imread(Z+'S4_01.jpg'));h,w=u.shape[:2];im=cv2.resize(u[0:int(w*9/16)],(2880,1620),interpolation=cv2.INTER_AREA);d=depth(im);rng=np.random.default_rng(4)
    n=[cv2.resize(rng.random((90,24)).astype(f4),(700,900),interpolation=cv2.INTER_CUBIC) for _ in(0,1)]
    for i in range(105):
        t=i/30;o=par(im,d,560,1.03+.035*t/3.5,.05*t/3.5,14*t/3.5).astype(f4);lv=1120-430*float(ss(-.1,2.35,t));yy=Y-lv;u_=np.clip(yy,1,None)
        px=((X-960)*2.2/(1+u_/160)+t*30);py=2600/(1+u_/70);r=cv2.remap(n[0],(px%698).astype(f4),((py+t*60)%898).astype(f4),1)+cv2.remap(n[1],((px*1.6-t*40)%698).astype(f4),((py*1.7-t*45)%898).astype(f4),1)-1
        a=np.clip(u_/110,.05,1);rf=cv2.remap(cv2.GaussianBlur(o,(0,0),1.4),(X+r*14*a).astype(f4),(lv-yy*1.0+r*34*a).astype(f4),1,borderMode=cv2.BORDER_REFLECT)
        fr=(.74-.32*np.clip(yy/400,0,1))[:,:,None];wa=rf*fr+np.array([14,11,8],f4);m=ss(-1.5,1.5,yy+r*3)[:,:,None];o=o*(1-m)+wa*m+(np.exp(-(yy/2.2)**2)*38)[:,:,None]
        save('b',i,grade(o,1,.98,(.88,.97,1.05)))
def C():
    im=cv2.imread(Z+'S1_03.jpg');h,w=im.shape[:2];cw=2220;im=cv2.resize(crop(im,1500,h-cw*9/16,cw),(2220,1249));d=depth(im)
    for i in range(110): u=i/110;save('c',i,grade(par(im,d,560,1.05+.03*u,.05*u,mix(-26,26,u)),.8,.95))
mix=lambda a,b,u:a+(b-a)*u
def EE():
    def fx(i,im): u=i/70;w=1920/(1.03+.05*u);save('e',i,grade(cv2.resize(crop(im,(1920-w)*.3,(1080-w*9/16)*.5,w),(W,H),interpolation=cv2.INTER_CUBIC),.88,1.25))
    vid('S1_04.mp4',0,70,30,fx)
def FF():
    im=cv2.imread(Z+'S1_05.jpg');im=im[180:180+1080];im=cv2.resize(im,(2880,1620),interpolation=cv2.INTER_CUBIC);d=depth(im)
    for i in range(190): u=i/190;save('f',i,grade(par(im,d,600,1.03+.06*u,.04*u,10*u),.55,.95))
def G():                                                      # Kronenberg colony, still plate
    u=sr(cv2.imread(Z+'S5_05.jpg'));h,w=u.shape[:2];save('g',0,grade(cv2.resize(u[h-int(w*9/16):],(W,H),interpolation=cv2.INTER_AREA),1,.9,(.88,.97,1.05)))
if __name__=='__main__': [dict(A=A,B=B,C=C,E=EE,F=FF,G=G)[k]() for k in sys.argv[1:]]
