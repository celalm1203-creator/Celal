import sys;_v=sys.argv;sys.argv=['x','none'];import intro as Q;from intro import *;sys.argv=_v
DUR=34.4
tri=lambda v,p:np.abs((v%(2*p))-p)
C=lambda *v:np.array(v[::-1],f4)
def word(lines,size,x=960,y=540,font='AX',tr=0,al='m',lead=1.02,w=W,h=H,fit=None):   # coverage mask of a set of capitals
    if fit:
        d=ImageDraw.Draw(Image.new('L',(8,8)));F=ImageFont.truetype(font+'.ttf',200);size=int(200*fit/max(d.textlength(l,font=F) for l in lines))
    A=Image.new('L',(w,h),0);d=ImageDraw.Draw(A);F=ImageFont.truetype(font+'.ttf',size)
    for k,l in enumerate(lines):
        n=d.textlength(l,font=F)+tr*(len(l)-1);cx=x-(n/2 if al=='m' else 0);yy=y+(k-(len(lines)-1)/2)*size*lead*.86+size*.35
        for c in l: d.text((cx,yy),c,font=F,fill=255,anchor='ls');cx+=d.textlength(c,font=F)+tr
    return np.asarray(A).astype(f4)/255
WD={};_f=ImageFont.truetype('AX.ttf',200);WR_=_f.getlength('RUHR')/_f.getlength('GEBIET')
def wd(k,f): return WD.setdefault(k,None) if WD.get(k) is not None else WD.__setitem__(k,f()) or WD[k]
def quad(m,p): h,w=m.shape;return cv2.warpPerspective(m,cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(p)),(W*2,H*2),flags=cv2.INTER_AREA if 0 else 1)
def lum(o,s): g=o.mean(2) if s<=1 else cv2.resize(cv2.GaussianBlur(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H)).mean(2);return g
def glow(m,s): return cv2.resize(cv2.GaussianBlur(cv2.resize(m,(480,270),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H))
def ripple(t,amp=1.): return cv2.remap(NZ[0],tri((X*.35+t*22),698).astype(f4),tri((Y*.9+t*60),898).astype(f4),1)+cv2.remap(NZ[1],tri((X*.6-t*30),698).astype(f4),tri((Y*1.5-t*45),898).astype(f4),1)-1
# ---------- 1  the word stands in the tunnel, only the miner's lamp makes it visible, and he passes in front of it
def miner3(t):
    o=MI.at(2+t*21.);p=2+t*21.;n=min(int(p/2)*2,102);u=(p-n)/2;d=np.load(f'dm/{n:03}.npy').astype(f4)*(1-u)+np.load(f'dm/{n+2:03}.npy').astype(f4)*float(u)
    s=cv2.resize(d,(240,135),interpolation=cv2.INTER_AREA);bg=cv2.morphologyEx(cv2.copyMakeBorder(s,40,40,40,40,cv2.BORDER_REPLICATE),cv2.MORPH_OPEN,np.ones((47,47),'u1'))[40:-40,40:-40];k=ss(.035,.085,d-cv2.resize(cv2.GaussianBlur(bg,(0,0),2),(960,540)));k=cv2.resize(cv2.GaussianBlur(k,(0,0),1.2),(W,H))
    z=1.10+.035*t/4.6;cx,cy=mix(800,905,sm(0,4.6,t)),mix(560,540,t/4.6);o=scale(o,z,cx,cy);k=scale(k,z,cx,cy).clip(0,1);lx,ly=(np.interp(p,[2,40,96],[530,735,945])-cx)*z+960,(np.interp(p,[2,40,96],[505,425,335])-cy)*z+540
    e=sm(-.2,2.6,t);o=grade(o,1.14,.82,mix(.10,1.12,e),cool=2)
    m=wd('ut',lambda:word(['UNTER TAGE'],0,960,600,fit=1690));zz=1.0+.045*t/4.6;m=cv2.warpAffine(m,np.float32([[zz,0,960*(1-zz)],[0,zz,600*(1-zz)]]),(W,H))*(1-k)
    R=np.hypot(X-lx,(Y-ly)*1.15);L=(np.exp(-(R/mix(210,760,sm(.8,3.6,t)))**1.5)*1.05)*sm(.7,2.2,t);tx=.96+.0042*(lum(o,1)-lum(o,24)).clip(-60,60)
    a=m*L*.96;sh=np.roll(m,(9,7),(0,1))*(1-k)*L*.5;o=o*(1-sh[:,:,None])*(1-a[:,:,None])+(tx*a)[:,:,None]*C(255,238,212)
    f=sm(3.75,4.85,t)                                          # the lamp turns to the lens and becomes the sky
    if f>0: r=np.hypot(X-lx,Y-ly);b=np.exp(-r/(30+1500*f**2.2))*f*215;st=np.exp(-np.abs(Y-ly)/(2+26*f))*np.exp(-np.abs(X-lx)/(260+1900*f))*170*min(1,f*1.7);o=o+(b+st)[:,:,None]*C(1,1.02,1.06)
    return o
# ---------- 2  the name of the region stands behind the tower and goes under
def zol3(t,lvx=None):
    x,y,q=par('zol',1.03+.05*t/4.4,960,560,tz=.05*t/4.4,ty=-10*t/4.4);o=tex('zol',x,y,q)
    if 'zs' not in I: b=cv2.resize(I['zol'],(W,H),interpolation=cv2.INTER_AREA).astype(f4);I['zs']=(ss(112,150,b.min(2))*(1-ss(.02,.07,cv2.resize(D['zol'],(W,H))))*(np.mgrid[0:H,0:W][0]<800)).astype(f4)
    sky=cv2.remap(I['zs'],x,y,1);m=wd('rg',lambda:np.maximum(word(['GEBIET'],0,1535,400,fit=705),word(['RUHR'],0,425,400,fit=705*WR_)));dy=mix(-26,0,sm(.2,2.2,t))+235*sm(2.3,5.4,t)**1.0;a=sm(.25,1.6,t);m=cv2.warpAffine(m,np.float32([[1,0,0],[0,1,dy]]),(W,H))*sky*a
    o=o*(1-.94*m[:,:,None])+m[:,:,None]*C(120,34,24)*(.86+.0016*(lum(o,1)-150))[:,:,None]*.94
    lv=(1105-330*sm(-.9,4.6,t)) if lvx is None else lvx;yy=Y-lv;u=np.clip(yy,1,None);px=(X-960)*2.2/(1+u/160)+t*22;py=2600/(1+u/70)
    r=cv2.remap(NZ[0],tri(px,698).astype(f4),tri((py+t*48),898).astype(f4),1)+cv2.remap(NZ[1],tri((px*1.6-t*30),698).astype(f4),tri((py*1.7-t*37),898).astype(f4),1)-1
    av=np.clip(u/110,.05,1);rf=cv2.remap(cv2.GaussianBlur(o,(0,0),1.6),(X+r*13*av).astype(f4),(lv-yy+r*36*av).astype(f4),1,borderMode=cv2.BORDER_REFLECT);fr=(.70-.26*np.clip(yy/400,0,1))[:,:,None]
    wa=rf*fr*C(.92,1.,1.04)+C(8,14,16);k=ss(-1.5,1.5,yy+r*3)[:,:,None];o=o*(1-k)+wa*k+(np.exp(-(yy/2.4)**2)*30)[:,:,None];return grade(o,1.16,.95,.90,cool=4)
# ---------- 3  letters as large as districts lie on the land
def dor3(t):
    x,y,q=par('dor',1.05+.05*t/3,960,600,tz=.05*t/3,tx=14*t/3);o=grade(tex('dor',x,y,q),1.12,1.05,1.08)
    M=wd('mm',lambda:quad(np.vstack([word(['MILLIONEN'],0,960,150,fit=1880,h=300),word(['MENSCHEN'],0,960,150,fit=1880,h=300)]),[(1180,1185),(2690,1185),(3560,2075),(300,2075)]))
    m=cv2.remap(M,x*2,y*2,1);rv=ss(0,.22,sm(.75,2.0,t)*1.25-(x-200)/1700*1.0);a=m*rv;g=lum(o,1);bl=lum(o,30);tx=np.clip(.50+.0065*(g-bl),.16,1.25)
    return o*(1-.80*a[:,:,None])+(a*tx*.92)[:,:,None]*C(255,214,150)+(glow(a,26)*22)[:,:,None]*C(1,.8,.5)
# ---------- 4  one word at the end of the tunnel, two on its walls, the camera flies past them
def tun3(t):                                                     # t 0..4 ; Labyrinth .3, Schaechte 1.75, Stollen 2.45
    e=t/4.;zz=1.05+.19*e;x,y,q=par('tun',zz,960,471,tz=.26*e,sx=960,sy=500);n=np.sin(t*5.1)*np.sin(t*2.3)*.05;o=grade(tex('tun',x,y,q),1.08,.95,1.25*(1+n))
    WL=wd('wl',lambda:quad(word(['SCHÄCHTE'],0,960,190,fit=1860,h=380),[(500,625),(1420,834),(1420,1030),(500,1190)]));WR=wd('wr',lambda:quad(word(['STOLLEN'],0,960,190,fit=1860,h=380),[(2420,834),(3340,625),(3340,1190),(2420,1030)]))
    g=lum(o,1);b=lum(o,34)
    for S_,t0,s in((WL,1.25,1),(WR,2.0,-1)):
        a=sm(t0,t0+1.0,t)
        if a>0: w=(x-250 if s>0 else x-1210)/460;m=cv2.remap(S_,x*2,y*2,1)*ss(0,.3,a*1.4-w);tx=np.clip(.42+.0075*b+.0095*(g-b),.12,1.35);o=o*(1-.9*m[:,:,None])+(m*tx*.95)[:,:,None]*C(238,222,190);o+=(glow(m,22)*13)[:,:,None]*C(1,.86,.6)
    u=(t-.05)/2.0;a=sm(.1,.8,t)*(1-sm(1.35,2.05,t))
    if a>0: M=wd('lb',lambda:word(['LABYRINTH'],0,1920,540,fit=3300,w=3840,h=1080));k=.17*np.exp(1.55*max(u,0)**1.5);m=cv2.warpAffine(M,np.float32([[k,0,960-1920*k],[0,k,512-540*k]]),(W,H),flags=cv2.INTER_AREA)*a;m=cv2.GaussianBlur(m,(0,0),.4+7*sm(1.2,2.05,t));o=o*(1-.95*m[:,:,None])+m[:,:,None]*C(255,236,200)*.95+(glow(m,30)*46)[:,:,None]*C(1,.78,.45)
    return o
# ---------- 5  the number is cut into the earth; it appears because the ground goes down
def _paint():
    h,w=Q.EA.shape[:2];A=Image.new('L',(w,h),0);d=ImageDraw.Draw(A);x0,x1=74,404
    f=lambda s,wd_,y: (lambda F:d.text(((x0+x1)/2,y),s,font=F,fill=255,anchor='mt'))(ImageFont.truetype('AX.ttf',int(100*wd_/ImageFont.truetype('AX.ttf',100).getlength(s))))
    f('25',300,22);f('METER',300,258);m=cv2.GaussianBlur(np.asarray(A).astype(f4)/255,(0,0),.6)[:,:,None];g=Q.EA.mean(2,keepdims=True);Q.EA=Q.EA*(1-.93*m)+m*C(246,232,206)*(.74+.0036*(g-55))*.93
_paint()
_t=ImageDraw.ImageDraw.text
def aer3(t):
    k=Q.sm;Q.sm=lambda a,b,v:0. if (a,b)==(3.3,4.3) else k(a,b,v)   # no separate measuring line any more
    try: return aerial(t)
    finally: Q.sm=k
aerial.__globals__['sm']=lambda a,b,v:0. if (a,b)==(3.3,4.3) else (lambda x:x**3*(x*(6*x-15)+10))(float(np.clip((v-a)/(b-a),0,1)))
# ---------- 6  today / tomorrow / for ever
def jet3(t):
    b=jet(t);m=wd('hj',lambda:word(['HEUTE'],0,1255,300,fit=1180));x,y,q=par('jet',1.04+.04*t/2.2,1000,560);sp=ss(95,190,lum(b,1)*.6+lum(b,10)*.4)*ss(590,720,x)*ss(330,470,y);pipe=(1-ss(596,612,x))*ss(300,330,y);a=m*sm(-.1,.35,t)*(1-.46*sp)*(1-pipe)
    return b*(1-.95*a[:,:,None])+a[:,:,None]*C(250,246,236)*.95
def sky3(t):
    x,y,q=par('sky',1.04+.05*t/3,960,600,tz=.03*t/3,tx=8*t/3);r=tex('sky',x,y,q);o=grade(r,1.06,.92,1.);m=wd('mo',lambda:word(['MORGEN'],0,960,205,fit=1500));k=ss(70,120,r[:,:,2])*ss(700,640,y);a=m*k*sm(-.1,.4,t);dy=1.;return o*(1-.95*a[:,:,None])+a[:,:,None]*C(255,236,206)*.95
def fog3(t):
    x,y,q=par('fog',1.05+.05*t/6,1300,500,tz=.05*t/6);r=tex('fog',x,y,q);g=lum(r,1);bk=ss(150,176,g)*ss(1010,930,y+ss(0,1,0)*0)
    s=int(t*34);b=wd('fn',lambda:cv2.GaussianBlur(cv2.resize(NZ[0],(W*2,H*2),interpolation=cv2.INTER_CUBIC),(0,0),60));f=b[300:300+H,s:s+W];f=(f-.25).clip(0,.5)*2
    m1=wd('fi',lambda:word(['FÜR','IMMER'],236,690,372,lead=1.0));a=sm(.15,1.3,t)*(1-sm(2.3,3.5,t));dr=1+.03*t;mm=cv2.warpAffine(m1,np.float32([[dr,0,960*(1-dr)],[0,dr,470*(1-dr)]]),(W,H))
    a=mm*bk*np.clip(a*(1.15-.75*f*(1-sm(.4,1.4,t)*.6)),0,1)*.86;o=r*(1-a[:,:,None])+a[:,:,None]*C(74,70,84)
    k=.08+.34*f*(.5+.5*ss(300,1000,Y));o=o*(1-k[:,:,None])+C(200,204,214)*k[:,:,None];o=grade(o,1.06,.9,.90,cool=3)
    u=sm(3.1,4.6,t)
    if u>0:
        T_=wd('tt',lambda:word(['DAS'],84,140,196,al='l',tr=2)+word(['RUHR','GEBIET'],172,132,404,al='l',lead=1.02));S2=wd('t2',lambda:word(['Aufstieg und Niedergang'],42,142,636,font='AM',al='l',tr=1));R=wd('rl',lambda:0)
        m=T_*ss(0,.25,u*1.35-(X-130)/1000*1.0)*(1-.0*bk);v=sm(3.9,5.2,t);m=np.maximum(m,S2*v);o=o*(1-m[:,:,None])+m[:,:,None]*C(120,34,24)
        o[582:587,142:142+int(560*u)]=C(120,34,24)
    return o
def pump3(t): return pump(t)
# ---------- transitions grow out of the picture itself
def tr_water(a,b,u,t):                                           # the water keeps rising until it covers the lens; the next place appears beneath it
    lv=mix(775,-90,u**1.25);r=ripple(t);k=ss(-2,2,Y-lv+r*16)*sm(0,.34,u);d=np.exp(-np.clip(Y-lv,0,None)/260)*(1-u)**.6;am=62*(1-u)**1.2;w=cv2.remap(b.astype(f4),(X+r*am).astype(f4),(Y+r*am*.8).astype(f4),1,borderMode=cv2.BORDER_REFLECT);tint=.62*(1-u)**1.1
    w=w*(1-tint)+C(10,40,48)*tint+(np.clip(r-.22,0,1)*150*(1-u))[:,:,None];o=a*(1-k[:,:,None])+w*k[:,:,None];return o+(np.exp(-((Y-lv+r*16)/5)**2)*110*sm(0,.25,u))[:,:,None]
_big=None
def tr_down(a,b,u,t):                                            # through the ground: city, earth, coal, mine
    global _big
    if _big is None: e=cv2.resize(Q.EARTH0,(W,2300),interpolation=cv2.INTER_CUBIC);_big=np.vstack([e,e[::-1][:200]])
    HT=H+2100;e=u*u*u*(u*(6*u-15)+10);y0=e*HT;v=30*u*u*(u-1)**2*HT/(27.)*.42;ys=np.arange(H)+y0;o=np.zeros((H,W,3),f4);i=np.clip((ys-H).astype(int),0,2299);ea=_big[i]*(1.05-.35*(ys/HT))[:,None,None]
    fa=ss(H-90,H+30,ys)[:,None,None];fb=ss(HT-120,HT+60,ys)[:,None,None];A=a[np.clip(ys.astype(int),0,H-1)];B=b[np.clip((ys-HT).astype(int),0,H-1)];o=A*(1-fa)+ea*fa*(1-fb)+B*fb;n=int(v)|1;return cv2.blur(o,(1,n)) if n>2 else o
def arch(cx,cy,s): 
    dx=np.abs(X-cx)/(s*.80);dy=(Y-cy)/s;return np.where(dy<0,np.hypot(dx,dy),np.maximum(dx,dy*1.02))
def tr_exit(a,b,u,t):                                            # out of the tunnel into daylight
    z=1+2.6*u**2.2;a=cv2.warpAffine(a,np.float32([[z,0,960*(1-z)],[0,z,505*(1-z)]]),(W,H),borderMode=cv2.BORDER_REFLECT)*(1-.4*u);s=150*z+2100*u**3.2;d=arch(960,505,s);k=ss(1.02,.97,d)[:,:,None]*sm(0,.35,u);zb=mix(.42,1,sm(0,1,u));bb=cv2.warpAffine(b.astype(f4),np.float32([[zb,0,960*(1-zb)],[0,zb,505*(1-zb)]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    w=(1-u)**1.5;bb=bb*(1-.72*w)+C(255,250,236)*.72*w;o=a*(1-k)+bb*k;h=np.exp(-np.clip(d-1,0,None)*5.5)*(d>1)*sm(0,.3,u)*(1-u)**.5;return o+(h*120)[:,:,None]*C(1,.95,.82)
def tr_dive(a,b,u,t):                                            # into the shaft
    e=u**2.4;z=1+7*e;q=(1050,690);a=cv2.warpAffine(a,np.float32([[z,0,q[0]*(1-z)],[0,z,q[1]*(1-z)]]),(W,H));k=sm(.35,.72,u);o=a*(1-k);v=sm(.62,1,u);zb=1.25-.25*sm(.5,1,u);bb=cv2.warpAffine(b.astype(f4),np.float32([[zb,0,960*(1-zb)],[0,zb,540*(1-zb)]]),(W,H));return o+bb*v
def tr_spray(a,b,u,t):                                           # water across the lens
    r=glow(ripple(t*2).astype(f4),20)*2.6;p=u*1.6-.3;d=(X/W)+r*.28-p*1.0;k=ss(.10,-.10,d);f=np.exp(-(d/.13)**2);return a*(1-k[:,:,None])+b*k[:,:,None]+(f*(120+260*np.clip(r,0,1)))[:,:,None]*C(.92,.98,1)*np.sin(np.pi*np.clip(u,0,1))**.5
def tr_fog(a,b,u,t):
    r=ripple(t*.3);r=glow(r.astype(f4),70)*3.2;k=ss(0,.55,u*1.7-.35-(1-X/W)*.35+r*.35);f=np.sin(np.pi*np.clip(k,0,1))*.55;o=a*(1-k[:,:,None])+b*k[:,:,None];return o*(1-f[:,:,None])+C(206,206,214)*f[:,:,None]
def tr_flash(a,b,u,t): k=sm(.35,1,u);w=(1-abs(2*u-1))*0;return a*(1-k)+(b+110*(1-u)**1.6)*k
def tr_soft(a,b,u,t): u=sm(0,1,u);return a*(1-u)+b*u
# the strata used for the way down
def _earth0():
    h,w=720,960;r=np.random.default_rng(21);n=lambda a,b:cv2.resize(r.random((a,b)).astype(f4),(w,h),interpolation=cv2.INTER_CUBIC);y=np.arange(h,dtype=f4)[:,None];q=y+(n(3,5)-.5)*70+(n(20,40)-.5)*14;b=np.zeros((h,w,3),f4);cols=[(66,90,116),(74,108,136),(24,24,26),(60,84,104),(50,72,92),(20,20,22),(56,74,86),(42,56,66),(18,18,20),(38,48,56),(30,38,44)];th=[70,96,16,88,80,22,84,90,28,90,200];t=-40
    for c,k in zip(cols,th): b[(q>=t)&(q<t+k)]=c;t+=k
    return cv2.GaussianBlur(b,(0,0),1)*(.55+.45*n(60,90)+.45*n(200,300))[:,:,None]
Q.EARTH0=_earth0()
SEQ=[(0,miner3,None,0),(4.45,zol3,tr_flash,.62),(8.05,dor3,tr_water,1.0),(10.75,tun3,tr_down,1.0),(14.55,aer3,tr_exit,.95),(23.45,pump3,tr_dive,.8),(25.45,jet3,tr_spray,.42),(26.45,sky3,tr_spray,.42),(27.35,fog3,tr_fog,1.0)]
OFF={'aer3':-.2,'tun3':-.35,'dor3':0}
def frame(i):
    t=i/FPS;k=max(j for j in range(len(SEQ)) if SEQ[j][0]<=t);s,f,tr,dl=SEQ[k];g=lambda j:SEQ[j][1](max(0,t-SEQ[j][0]+OFF.get(SEQ[j][1].__name__,0)));o=g(k)
    if tr and t<s+dl: o=tr(np.clip(g(k-1),0,255).astype(f4),np.clip(o,0,255).astype(f4),(t-s)/dl,t)
    o=o*VIG+cv2.resize(np.random.default_rng(i).normal(size=(540,960)).astype(f4),(W,H))[:,:,None]*2.4;o*=sm(-.3,.9,t)*(1-sm(DUR-.9,DUR-.05,t));return o.clip(0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='s':
        for v in sys.argv[2:]: cv2.imwrite(f's_{float(v):05.2f}.jpg',cv2.resize(frame(round(float(v)*30)),(960,540),interpolation=cv2.INTER_AREA))
    else:
        a,b,out=int(sys.argv[2]),min(int(sys.argv[3]),int(DUR*30)),sys.argv[4];p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
