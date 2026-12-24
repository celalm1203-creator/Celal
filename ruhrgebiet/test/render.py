import cv2,numpy as np,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1)
W,H=1920,1080;SW,SH=1344,768;K=W/SW;f4=np.float32
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def lin(a,b,x): return float(np.clip((x-a)/(b-a),0,1))
def eo(x,p=3): return 1-(1-x)**p
def mix(a,b,x): return a+(b-a)*x
rng=np.random.default_rng(1)
def fbm(h,w,o=5,s=4,seed=0):
    r=np.random.default_rng(seed);a=np.zeros((h,w),f4);g=1
    for i in range(o):
        n=r.random((s*2**i+1,s*2**i+1)).astype(f4);n[:,-1]=n[:,0];n[-1]=n[0];a+=g*cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC);g*=.55
    a-=a.min();return a/a.max()
FOG=fbm(768,1344,5,4,5)
def load(i):
    u=cv2.imread(f'u{i}.png');
    return {3:u,2:cv2.resize(u,(2688,1536),interpolation=cv2.INTER_AREA),1:cv2.resize(u,(2016,1152),interpolation=cv2.INTER_AREA)}
def depth(i,dil=3):
    d=np.load(f'd{i}.npy').astype(f4);d=cv2.dilate(d,np.ones((dil,dil),'u1'));return cv2.GaussianBlur(d,(0,0),1.5)
TX={i:load(i) for i in range(1,7)};D={i:depth(i) for i in range(1,7)}
hw,hh=W//2,H//2;gx,gy=np.meshgrid((np.arange(hw)*2+.5).astype(f4),(np.arange(hh)*2+.5).astype(f4))
FULL=np.meshgrid(np.arange(W,dtype=f4),np.arange(H,dtype=f4))
def warp(i,anchor,target,zoom,tz=0,tx=0,ty=0,extra=None,tex=None,border=cv2.BORDER_REFLECT,rot=0):
    """dolly/zoom through picture i; anchor (source px) lands on target (screen px). extra: emissive layer in source px"""
    target=[float(v) for v in target];zoom=float(zoom);tz=float(tz);rot=float(rot);tx=float(tx);ty=float(ty);ax,ay=anchor;d=D[i];wa=float(d[int(np.clip(ay,0,767)),int(np.clip(ax,0,1343))])
    z=zoom*K;px=(gx-target[0])/z;py=(gy-target[1])/z
    if rot: c,s=float(np.cos(rot)),float(np.sin(rot));px,py=c*px+s*py,-s*px+c*py
    x=px+ax;y=py+ay
    if tz or tx or ty:
        ka=1-tz*wa
        for _ in range(6):
            w=cv2.remap(d,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);k=(1-tz*w)/ka
            x=px*k+ax+tx*(w-wa);y=py*k+ay+ty*(w-wa)
    x=cv2.resize(x,(W,H));y=cv2.resize(y,(W,H))
    lv=1 if zoom<1.25 else 2 if zoom<1.8 else 3;T=tex if tex is not None else TX[i][lv];q=T.shape[1]/SW
    o=cv2.remap(T,x*q+q/2-.5,y*q+q/2-.5,cv2.INTER_LINEAR,borderMode=border).astype(f4)
    if extra is not None: o+=cv2.remap(extra.astype(f4),x,y,cv2.INTER_LINEAR)
    return o,x,y
# ---------- picture fixes / masks
def fixlamp():
    u=TX[3][3];m=np.zeros(u.shape[:2],'u1');g=cv2.cvtColor(u,cv2.COLOR_BGR2GRAY).astype(f4);hp=g-cv2.GaussianBlur(g,(0,0),22)
    for x0,x1,y0,y1 in((596,632,450,482),(752,840,450,484)): m[y0*3:y1*3,x0*3:x1*3]=(hp[y0*3:y1*3,x0*3:x1*3]>5)*255
    m=cv2.dilate(m,np.ones((13,13),'u1'));u=cv2.inpaint(u,m,9,cv2.INPAINT_TELEA);TX[3]={3:u,2:cv2.resize(u,(2688,1536),interpolation=cv2.INTER_AREA),1:cv2.resize(u,(2016,1152),interpolation=cv2.INTER_AREA)}
fixlamp()
s1=cv2.imread('t1.jpg').astype(f4);warm=np.clip((s1[:,:,2]-s1[:,:,0]-70)/90,0,1);warm[:250]=0
cell=cv2.resize(rng.random((96,168)).astype(f4),(SW,SH),interpolation=cv2.INTER_NEAREST);cell2=cv2.resize(rng.random((96,168)).astype(f4),(SW,SH),interpolation=cv2.INTER_NEAREST)
def city_fx(t):
    e=s1*(warm*((np.sin(t*2.2*(.4+cell2)+cell*40)>.86)*-.75+.10*np.sin(t*9+cell*50)))[:,:,None]
    c=np.zeros((SH,SW,3),f4)
    for k in range(20):
        u=(k/20*3.1+t*(.055 if k%2 else -.045))%1;p=u**1.5
        x=mix(1338,985,p)+(-9 if k%2 else 9)*p**.7*1.6;y=mix(306,768,p);col=(150,205,255) if k%2 else (30,40,255)
        cv2.circle(c,(int(x*8),int(y*8)),int((.9+2.0*p)*8),col,-1,cv2.LINE_AA,3)
    e+=c*.8+cv2.GaussianBlur(c,(0,0),6)*1.6
    b=max(0,np.sin(t*3.3))**4;r=np.zeros((SH,SW),f4)
    for x,y in((1060,274),(1213,272),(672,186)): cv2.circle(r,(x,y),3,1,-1,cv2.LINE_AA)
    e+=(cv2.GaussianBlur(r,(0,0),7)*9+r)[:,:,None]*np.array([40,40,255],f4)*b*.7
    f=np.roll(FOG,int(t*26),1)*.6+np.roll(FOG[:,::-1],-int(t*17),1)*.4
    band=np.exp(-((np.arange(SH)-330)/62.)**2)[:,None].astype(f4);e+=(np.clip(f-.42,0,1)*band*95)[:,:,None]*np.array([1.15,.9,.72],f4);return e
def disc(i,hub,rc,rx,ry):
    """rotates a wheel in place while its lighting stays put"""
    u=TX[i][3];x0,x1,y0,y1=[int(v) for v in((rc[0]-rx-3)*3,(rc[0]+rx+3)*3,max(0,(rc[1]-ry-3)*3),(rc[1]+ry+3)*3)];f=2 if rx>200 else 1
    crop=u[y0:y1,x0:x1][::f,::f];h,w=crop.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=f4)*f/3+x0/3,np.arange(h,dtype=f4)*f/3+y0/3)
    rho=np.zeros_like(X)
    for _ in range(25):
        cx=hub[0]+(rc[0]-hub[0])*rho;cy=hub[1]+(rc[1]-hub[1])*rho;rho=np.minimum(np.hypot((X-cx)/rx,(Y-cy)/ry),1.3)
    th=np.arctan2((Y-cy)/ry,(X-cx)/rx);nr,nt=int(rx*3/f),int(rx*3/f*6)//4*4
    R,A=np.meshgrid((np.arange(nr)+.5)/nr,np.arange(nt)/nt*2*np.pi,indexing='ij')
    sx=hub[0]+(rc[0]-hub[0])*R+R*rx*np.cos(A);sy=hub[1]+(rc[1]-hub[1])*R+R*ry*np.sin(A)
    pol=cv2.remap(crop,((sx*3-x0)/f).astype(f4),((sy*3-y0)/f).astype(f4),cv2.INTER_LINEAR).astype(f4)+3
    L=pol.mean(2);p=np.concatenate([L]*3,1);p=cv2.GaussianBlur(p,(0,0),sigmaX=nt/9,sigmaY=nr/14)[:,nt:2*nt]
    al=np.clip((1-rho)*rx/2.2,0,1)[:,:,None]
    flat=(pol/p[:,:,None]);flat=np.concatenate([flat,flat[:,:2]],1);p2=np.concatenate([p,p[:,:2]],1)
    mr=(rho*nr-.5).astype(f4);mt=((th%(2*np.pi))/(2*np.pi)*nt).astype(f4);light=cv2.remap(p2,mt,mr,cv2.INTER_LINEAR)[:,:,None]
    def go(a,lv=3):
        q=((mt-a/(2*np.pi)*nt)%nt).astype(f4);o=(cv2.remap(flat,q,mr,cv2.INTER_LINEAR)*light-3).clip(0,255)
        o=(o*al+crop*(1-al)).astype('u1');T=TX[i][lv].copy();s={3:1,2:2/3,1:.5}[lv]
        a0,b0,a1,b1=round(x0*s),round(y0*s),round(x1*s),round(y1*s);T[b0:b1,a0:a1]=cv2.resize(o,(a1-a0,b1-b0),interpolation=cv2.INTER_AREA if lv<3 else cv2.INTER_LINEAR);return T
    return go
W4=((679.5,403),(679,381.5),350,344);W5=((676.5,139),(676,143),96,92);W6=((672,146),(671.5,143),51,49)
spin4=disc(4,*W4);spin5=disc(5,*W5)
b6=TX[6][3][:,:,0].astype(f4);SKY=ss(70,105,b6);SKY[1500:]=0;SKY=cv2.resize(SKY,(2016,1152),interpolation=cv2.INTER_AREA)
SKY5=1-ss(.02,.07,np.load('d5.npy'));SKY5[560:]=0;SKY5=cv2.GaussianBlur(cv2.erode(SKY5.astype(f4),np.ones((2,2))),(0,0),.8)
# ---------- text
def text(items,ls=0):
    im=Image.new('L',(W,H),0);dr=ImageDraw.Draw(im)
    for s,font,size,x,y,sp in items:
        F=ImageFont.truetype(f'dl/{font}.ttf',size);w=sum(dr.textlength(c,font=F) for c in s)+sp*(len(s)-1);cx=x-w/2
        for c in s: dr.text((cx,y),c,font=F,fill=255,anchor='ls');cx+=dr.textlength(c,font=F)+sp
    return np.asarray(im).astype(f4)/255
TA=text([('WENN HIER JEMAND DIE PUMPEN ABSTELLT …','Bebas',92,960,150,5)])
TB=text([('… VERSINKEN TEILE DES RUHRGEBIETS.','Bebas',92,960,985,5)])
T18=text([('18','Bebas',300,560,318,0),('90','Bebas',300,1360,318,0)])
TR=text([('RUHR','Bebas',300,600,0+470,6)]);TG=text([('GEBIET','Bebas',300,1366,470,6)])
TS=text([('AUFSTIEG UND NIEDERGANG','Oswald',46,960,985,16)])
def lay(o,m,col,a=1,shadow=0):
    if a<=0: return o
    if shadow: o=o*(1-cv2.GaussianBlur(m,(0,0),18)[:,:,None]*shadow*a)
    m=(m*a)[:,:,None];return o*(1-m)+m*np.array(col,f4)
def wipe(m,p,soft=160): 
    x=FULL[0];return m*np.clip((p*(W+2*soft)-soft-x)/soft+1,0,1)
# ---------- earth between city and mine
SHT=3300
def earth():
    h,w=SHT,W;y=np.arange(h,dtype=f4)[:,None];n=cv2.resize(fbm(1024,512,6,4,9),(w,h),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(fbm(512,1024,4,3,11),(w,h),interpolation=cv2.INTER_CUBIC)
    rock=TX[2][3][300:1800,0:1000];rock=np.hstack([rock[:,300:],rock[::-1]]);rock=cv2.resize(rock,(w,1440));rk=np.vstack([rock,rock[::-1],rock])[:h].astype(f4).mean(2)
    rk=rk-cv2.GaussianBlur(rk,(0,0),70)
    q=y+(n2-.5)*420+(n-.5)*60;b=np.zeros((h,w,3),f4);cols=[(26,38,52),(34,54,78),(28,40,52),(44,58,72),(24,30,38),(38,46,54),(20,24,30),(32,36,42)]
    idx=(q/230).astype(int)
    for i in range(-3,20): b[idx==i]=cols[i%8]
    b=cv2.GaussianBlur(b,(0,0),3)*(.95+1.25*n[:,:,None])+rk[:,:,None]*1.0
    for c,t in((700,46),(1310,70),(1850,38),(2380,90),(2880,60)):
        s=np.clip(1-np.abs(q-c)/t,0,1);s=ss(0,.35,s)[:,:,None];gl=np.clip(rk*3.2-38,0,170)[:,:,None]*np.array([1.05,1,.95],f4);b=b*(1-s)+(5+gl)*s
    for c,sd in((980,1),(1600,2),(2130,3),(2660,4)):            # old galleries with lamps
        r=np.random.default_rng(sd);ht=92;top=c+(np.sin(np.arange(w)/170+sd)*5+n[c]*14).astype(f4);m=((y>top)&(y<top+ht)).astype(f4)
        g=np.zeros((h,w),f4)
        for x in range(int(r.integers(40,200)),w,290): cv2.circle(g,(x,c+26),4,1,-1,cv2.LINE_AA)
        gl=cv2.GaussianBlur(g[c-300:c+400],(0,0),46)*230+cv2.GaussianBlur(g[c-300:c+400],(0,0),14)*24;G=np.zeros((h,w),f4);G[c-300:c+400]=gl
        inside=np.array([8,10,12],f4)+(G*np.clip(.6+rk/60,.2,1.4)+g*3)[:,:,None]*np.array([60,140,225],f4)
        for x in range(30,w,145): inside[c-10:c+ht+14,x:x+11]*=.22
        b=b*(1-m[:,:,None])+inside*m[:,:,None];b+=(G*(1-m))[:,:,None]*np.array([16,40,66],f4)
    x=np.arange(w,dtype=f4)[None];dx=np.abs(x-960);sh=ss(172,164,dx);inn=np.array([9,8,7],f4)*(1+dx/50)[:,:,None]                # shaft under the tower
    brick=(((y//17+(x//44))%2)*9+34+n*26)[:,:,None]*np.array([.62,.8,1.05],f4);lin_=ss(200,194,dx)
    b=b*(1-lin_[:,:,None])+brick*lin_[:,:,None];b=b*(1-sh[:,:,None])+inn*sh[:,:,None]
    for gxp in(-120,120): b[:,960+gxp-5:960+gxp+5]=(62,66,72)
    for gxp in(-14,14): b[:,960+gxp-2:960+gxp+2]=(120,125,130)
    for yy in range(0,h,150): b[yy:yy+12,796:1124]=(40,43,48)
    b*=(1-.35*ss(500,960,dx))[:,:,None];return b.clip(0,255)
EARTH=earth()
# ---------- scenes
def city(t):
    p=t/5.;return warp(1,(672,330),(960,mix(500,470,p)),mix(1.06,1.2,p),tz=.42*p,ty=mix(26,-10,p),extra=city_fx(t))[0]
def scr(t):   # scroll position through the ground, 0..1
    x=lin(3.55,5.95,t);return x**3.2/(x**3.2+(1-x)**2.6)
TOT=H-150+SHT-150+0
drops=[(6.0,560),(6.35,1240),(6.75,820),(7.1,1100),(7.45,640),(5.9,1330)]
def tunnel(t):
    x=lin(5.2,9.2,t);z=1.03+.12*x+1.6*lin(7.5,9.2,t)**2.4;tz=.80*(x**1.25)
    fl=1+.10*np.sin(t*23)*np.sin(t*7.7)+(-.45 if 6.62<t<6.68 or 6.74<t<6.78 else 0)
    o=warp(2,(672,350),(960,mix(505,540,x)),z,tz=tz)[0]*1.18;r=np.hypot(FULL[0]-960,FULL[1]-520)
    o*=(fl*mix(1.25,.95,x)-ss(500,1250,r)*.35)[:,:,None]
    for a,xx in drops:
        k=(t-a)/.55
        if 0<k<1: y=-60+1200*k*k;cv2.line(o,(int(xx),int(y)),(int(xx),int(y+30+90*k)),(190,185,175),2,cv2.LINE_AA)
    return o
def lampimg(t):
    a=lin(7.75,9.35,t);s=.02*(1.24/.02)**eo(a,1.7);s*=1+.08*lin(9.3,10.3,t);k=lin(9.85,10.32,t);s*=9**(k**2.2)
    tgx=960+mix(0,36,eo(a))*s/1.24*(1-k);tgy=mix(540,598,a)
    n=.5*np.sin(t*31)+.3*np.sin(t*47+1)+.4*np.sin(t*13)
    yy,xx=np.mgrid[0:SH,0:SW].astype(f4);g=np.exp(-(((xx-708)/90)**2+((yy-480)/85)**2))*(26+14*n)+np.exp(-(((xx-708)/330)**2+((yy-450)/280)**2))*(10+6*n)
    e=g[:,:,None]*np.array([.12,.55,1.],f4)
    o,x,y=warp(3,(708,488),(tgx,tgy),s,tz=0,extra=e,border=cv2.BORDER_CONSTANT)
    m=ss(1.,.45,np.hypot((x-705)/470,(y-400)/400));o=np.maximum(o-14*(1-ss(.6,1.2,s)),0);o*=(mix(m,1,ss(.75,1.2,s)))[:,:,None]*(1+.05*n)
    fl=1+1.3*k**3;return o*fl,s,k
def ang(t):   # shared wheel angle
    u=lambda q:np.interp(q,AT,AA);return u(t)
AT=np.arange(9.8,20.1,.01);om=np.interp(AT,[9.8,10.3,12.4,13.2,15.05,15.2,21],[1.5,2.2,5.6,4.2,.35,0,0]);AA=np.cumsum(om)*.01
def steam(t,amt,col,yb=760,sp=60):
    f=np.roll(FOG,(int(-t*sp*.8),int(t*sp)),(0,1))*np.roll(FOG[:,::-1],(int(-t*sp*1.3),int(-t*sp*.5)),(0,1));m=np.clip(f*2.4-.42,0,1)*ss(330,yb,np.arange(SH,dtype=f4))[:,None]
    return (m*amt)[:,:,None]*np.array(col,f4)
def wheel(t):
    p=lin(10.2,12.4,t);z=mix(1.42,1.02,eo(p,2.2));k=lin(12.3,14.5,t);z*=(96/350.)**0
    return warp(4,(679,390),(960+np.sin(t*40)*1.2,mix(540,535,p)+np.sin(t*53)*1.6),z,tz=.0,tex=spin4(ang(t),1 if z<1.25 else 2),extra=steam(t,150,(.62,.80,.95)),rot=np.sin(t*2)*.006)[0],z
Z5=350/96.*1.02
def z5(t): p=lin(12.3,15.0,t);e=eo(p,2.7);return Z5*(1.0/Z5)**e
def smoke(t):
    o=np.zeros((SH,SW),f4);f=.25+1.5*np.roll(FOG,(int(-t*70),int(t*22)),(0,1))*np.roll(FOG[::-1],(int(-t*45),int(t*40)),(0,1))*1.6
    for x0,y0,sz,sd in((295,152,1.15,0),(909,230,.8,7),(433,354,.55,3)):
        for k in range(44):
            a=(t*.16+k/44+sd*.13)%1;x=x0+(a**1.35*260+np.sin(a*9+k*.4)*10*a)*sz;y=y0-(a**.8)*230*sz;g=(5+58*a)*sz
            yy=slice(int(max(0,y-3*g)),int(max(1,y+3*g)));xs=slice(int(max(0,x-3*g)),int(x+3*g));Y,X=np.mgrid[yy,xs];o[yy,xs]+=.30*(1-a)**1.2*min(1,a*20)*np.exp(-((X-x)**2+(Y-y)**2)/(2*g*g))
    return ((1-np.exp(-o*f*f*1.7))*.5).astype(f4)
def old(t):
    z=z5(t);p=lin(12.3,15.6,t);e=eo(p,2.4);tgt=(960,mix(545,205,eo(lin(12.3,15.0,t),2.7)))
    T=spin5(ang(t),1 if z<1.25 else 2 if z<1.8 else 3)
    o,x,y=warp(5,(676,142),tgt,z,tz=mix(.10,.02,e),tex=T)
    s=cv2.remap(smoke(t),x,y,cv2.INTER_LINEAR)*cv2.remap(SKY5,x,y,cv2.INTER_LINEAR)
    o=o*(1-s[:,:,None])+s[:,:,None]*np.array([62,84,98],f4)
    a=lin(13.35,13.9,t)
    if a>0:
        sm=cv2.remap(SKY5,x,y,cv2.INTER_LINEAR);dy=(1-eo(a))*110;m=cv2.warpAffine(T18,np.float32([[1,0,0],[0,1,dy]]),(W,H));o=lay(o,m*sm,(26,38,52),.88*a)
    o=o*(1.04+.05*np.sin(t*19)*np.sin(t*5));return o
def z6(t): p=lin(15.1,20,t);return mix(1.0*96/51.,1.0,eo(p,3.2))
def new(t):
    z=z6(t);e=eo(lin(15.1,20,t),3.2);o,x,y=warp(6,(671.5,143),(960,mix(205,206,e)),z,tz=mix(-.12,.10,e))
    q=1.5;sm=cv2.remap(SKY,x*q,y*q,cv2.INTER_LINEAR)
    g=np.exp(-(((x-640)/420)**2+((y-560)/260)**2));o+=(g*26*(1+.15*np.sin(t*1.3)))[:,:,None]*np.array([.35,.7,1.],f4)
    o=(o-128)*1.08+126
    for m0,t0 in((TR,16.35),(TG,16.65)):
        a=lin(t0,t0+.75,t)
        if a>0: m=cv2.warpAffine(m0,np.float32([[1,0,0],[0,1,(1-eo(a,4))*330]]),(W,H));o=lay(o,m*sm,(22,26,34),.95*min(1,a*3))
    a=lin(17.3,18.0,t)
    if a>0: o=lay(o,wipe(TS,a),(214,232,240),1,.55)
    return o
def base(t):
    if t<3.55: return city(t)
    if t<5.95:
        s=scr(t)*TOT;o=np.zeros((H,W,3),f4);sh=max(1,(scr(t+.004)-scr(t-.004))/.008*TOT/30*.11)
        y0=int(round(s));ys=np.arange(H)+y0;fade=ss(H-190,H-10,ys.astype(f4))[:,None,None]
        if y0<H: c=city(t);c=np.vstack([c,np.repeat(c[-1:],H,0)])[y0:y0+H];o+=c*(1-fade)
        ei=ys-(H-190);E=EARTH[np.clip(ei,0,SHT-1)];f2=ss(TOT-190,TOT+60,ys.astype(f4))[:,None,None];o+=E*fade*(1-f2)
        if y0+H>TOT-190: tn=tunnel(t);j=np.clip(ys-TOT,0,H-1);o+=tn[j]*f2
        if sh>1.5: o=cv2.blur(o,(1,int(sh)*2+1))
        return o
    if t<7.75: return tunnel(t)
    if t<9.35 or t<9.9:
        l,s,k=lampimg(t);
        if s>1.2: return l
        tn=tunnel(t)*(1-ss(.35,1.15,s));return np.maximum(tn,l)
    if t<10.55:
        l,s,k=lampimg(min(t,10.32));r=lin(10.08,10.52,t)
        if r<=0: return l
        w,z=wheel(t);R=1250*r**1.7;d=np.hypot(FULL[0]-960,FULL[1]-540)+18*np.sin(np.arctan2(FULL[1]-540,FULL[0]-960)*7+t*9)
        m=ss(R,R-70,d)[:,:,None];o=l*(1-m)+w*m;o+=np.exp(-((d-R)/46)**2)[:,:,None]*np.array([70,170,330],f4)*(1-r);return o+np.array([60,110,150],f4)*(1-r)*m
    if t<12.3: return wheel(t)[0]
    if t<12.6:
        a=ss(12.3,12.6,t);w,z=wheel(12.3);T=spin4(ang(t),1);w=warp(4,(679,390),(960,545),z*z5(t)/Z5,tex=T,extra=steam(t,150,(.62,.80,.95)))[0];return w*(1-a)+old(t)*a
    if t<15.12: return old(t)
    r=lin(15.12,16.15,t)
    if r>=1: return new(t)
    n=new(t);o=old(t);d=np.hypot(FULL[0]-960,FULL[1]-205)+(cv2.resize(FOG,(W,H))-.5)*330;R=-150+1750*r**1.5
    m=ss(R,R-8,d)[:,:,None];c=ss(R+95,R,d)[:,:,None];o=o*(1-.85*c);e=np.exp(-((d-R)/9)**2)+.45*np.exp(-((d-R)/38)**2);return o*(1-m)+n*m+e[:,:,None]*np.array([40,135,330],f4)
# ---------- finishing
SP=[(rng.random(),rng.random(),rng.uniform(.4,1.6),rng.random()*6) for _ in range(70)]
def dust(t,amt,col):
    d=np.zeros((hh,hw),f4)
    for x,y,s,p in SP:
        X=((x+.012*s*t+.01*np.sin(t*.7+p))%1)*hw;Y=((y-.03*s*t)%1)*hh;cv2.circle(d,(int(X*8),int(Y*8)),int(s*1.1*8),float(.35+.3*np.sin(t*2+p)),-1,cv2.LINE_AA,3)
    return cv2.resize(cv2.GaussianBlur(d,(0,0),1.3),(W,H))[:,:,None]*np.array(col,f4)/255*amt
rr=np.hypot((FULL[0]-960)/1150,(FULL[1]-540)/760);VIG=(1-.42*ss(.45,1.25,rr))[:,:,None]
def nsub(t):
    if 9.9<t<10.6 or 10.6<=t<12.3: return 5
    if 12.3<=t<13.6: return 5
    if 13.6<=t<14.4: return 2
    return 1
def frame(i,fps=30):
    t=i/fps;n=nsub(t);o=sum(base(min(t+j/n*.55/fps,19.99)) for j in range(n))/n
    a=ss(.45,.5,t)*0+lin(.5,1.4,t);b=1-lin(3.5,3.85,t)
    if t<3.9: o=lay(o,wipe(TA,a),(235,242,245),b,.55)
    if 3.75<t<6.1:                                             # depth gauge
        k=min(lin(3.75,4,t),1-lin(5.8,6.1,t));v=int(round(1200*lin(.03,.97,scr(t))/10)*10);o=lay(o,text([((f'−{v:,} M' if v else '0 M').replace(',','.'),'Bebas',150,1560,600,2)]),(238,244,246),k,.5)
    if 6.15<t<8.3: o=lay(o,wipe(TB,lin(6.15,6.95,t)),(235,242,245),1-lin(7.9,8.25,t),.6)
    if t<3.6: o+=dust(t,60,(160,190,230))
    elif 5.9<t<10.1: o+=dust(t,130,(120,170,220))
    elif t>15.6: o+=dust(t,90,(150,215,255))
    sep=1. if 10.4<t<15.12 else 0
    if sep:                                                    # old film: flicker, scratches, specks
        r=np.random.default_rng(i//2);o*=1+.05*(r.random()-.5)
        for _ in range(2): x=int(r.random()*W);o[:,x:x+1]+=26*r.random()
        for _ in range(5): cv2.circle(o,(int(r.random()*W),int(r.random()*H)),int(r.integers(1,4)),(170,190,200) if r.random()<.5 else (25,30,35),-1,cv2.LINE_AA)
    hi=np.clip(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA)-165,0,200);o+=cv2.resize(cv2.GaussianBlur(hi,(0,0),9),(W,H))*.5
    for h0 in(12.4,15.25): 
        if 0<=t-h0<.3: o+=70*(1-(t-h0)/.3)**2
    ex=np.clip(o.max(2,keepdims=True)-235,0,400);o+=ex*np.array([.34,.30,.12],f4);o*=VIG;g=np.random.default_rng(i).normal(size=(hh,hw)).astype(f4);o+=(cv2.resize(g,(W,H))*(6.5 if sep else 3.2))[:,:,None]
    o*=lin(-.12,.3,t)*(1-lin(19.45,19.95,t));return o.clip(0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='s':
        import time
        for x in sys.argv[2:]: q=time.time();cv2.imwrite(f's_{float(x):05.2f}.jpg',cv2.resize(frame(round(float(x)*30)),(960,540),interpolation=cv2.INTER_AREA));print(x,round(time.time()-q,2),flush=True)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','15','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','1',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
