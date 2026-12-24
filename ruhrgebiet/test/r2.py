import sys;_a=sys.argv;sys.argv=['x','none'];from render import *;import render as R1;sys.argv=_a
DUR=40.;FPS=30
def sm(a,b,t): x=np.clip((t-a)/(b-a),0,1);return float(x**3*(x*(6*x-15)+10))
def lnr(a,b,t): return float((t-a)/(b-a))
Yn,Xn=FULL[1],FULL[0]
# ---------- living type: every letter comes out of blur and light on its own
class Type:
    def __init__(s,txt,font,size,x,y,ls=0,stag=.045,dur=1.5,align='c'):
        F=ImageFont.truetype(f'dl/{font}.ttf',size);s.g=[];pos=[F.getlength(txt[:i])+ls*i for i in range(len(txt))];w=F.getlength(txt)+ls*(len(txt)-1)
        x0=x-w/2 if align=='c' else x;p=60;s.cx=x;s.cy=y-size*.3;s.stag=stag;s.dur=dur;s.x0=x0;s.w=w
        for c,q in zip(txt,pos):
            if c==' ': continue
            W0=int(F.getlength(c))+2*p+20;H0=int(size*1.5)+2*p;im=Image.new('L',(W0,H0),0);ImageDraw.Draw(im).text((p,p+size),c,font=F,fill=255,anchor='ls')
            s.g.append((np.asarray(im).astype(f4)/255,x0+q-p,y-size-p,(q)/max(w,1)))
    def draw(s,t,t0,t1=99,out=1.6,grow=.035,span=6):
        """returns coverage mask; letters focus in one by one and later blur away the same way"""
        M=np.zeros((H,W),f4)
        if t<t0 or t>t1+out+len(s.g)*s.stag*.5: return M
        sc=1+grow*((t-t0)/span-.5)
        for k,(m,x,y,q) in enumerate(s.g):
            a=sm(t0+k*s.stag,t0+k*s.stag+s.dur,t);b=1-sm(t1+k*s.stag*.5,t1+k*s.stag*.5+out,t);v=a*b
            if v<=.003: continue
            bl=(1-a)*15+(1-b)*13;g=cv2.GaussianBlur(m,(0,0),bl) if bl>.35 else m
            X=(x-s.cx)*sc+s.cx;Y=(y-s.cy)*sc+s.cy+(1-a)*12-(1-b)*10;ix,iy=int(np.floor(X)),int(np.floor(Y));h,w=g.shape
            g=cv2.warpAffine(g,np.float32([[sc,0,X-ix],[0,sc,Y-iy]]),(int(w*sc)+3,int(h*sc)+3))
            y0,x0=max(iy,0),max(ix,0);y1,x1=min(iy+g.shape[0],H),min(ix+g.shape[1],W)
            if y1>y0 and x1>x0: M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],g[y0-iy:y1-iy,x0-ix:x1-ix]*v)
        return M
def ink(o,m,t,t0,col=(206,226,238),glow=.5,sheen=4.5,dark=.35,gcol=(120,170,215)):
    """soft shadow, halo, warm face with a slow light travelling over it"""
    if m.max()<=.004: return o
    s=cv2.resize(m,(480,270),interpolation=cv2.INTER_AREA);h1=cv2.resize(cv2.GaussianBlur(s,(0,0),13),(W,H));h2=cv2.resize(cv2.GaussianBlur(s,(0,0),3.2),(W,H))
    o=o*(1-dark*np.clip(h1*2.4,0,1))[:,:,None];o=o+(h1*1.0+h2*.55)[:,:,None]*np.array(gcol,f4)*glow
    x=(Xn+.35*Yn-(-500+2900*(t-t0-.6)/sheen))/170;l=np.exp(-x*x);face=(.80+.10*np.sin(Yn/38))[:,:,None]*np.array(col,f4)+l[:,:,None]*np.array([50,62,70],f4)
    return o*(1-m[:,:,None])+face*m[:,:,None]+(l*h2)[:,:,None]*np.array([70,120,160],f4)*.8
A=Type('Wenn hier jemand die Pumpen abstellt,','EBG',88,960,172,2)
B=Type('versinken Teile des Ruhrgebiets im Wasser.','EBG',84,960,768,2)
Y1=Type('18','Cin',250,540,330,4,.35,2.4);Y2=Type('90','Cin',250,1385,330,4,.35,2.4)
T1=Type('RUHR','Cin',196,556,430,6,.22,2.2);T2=Type('GEBIET','Cin',196,1398,430,6,.22,2.2)
S2=Type('Aufstieg und Niedergang','EBG',66,960,985,7,.05,1.6)
SKY=SKY*(1-ss(610,740,np.arange(SKY.shape[0],dtype=f4)))[:,None]
# ---------- wheels: spokes turn in front of a background that stays still
def wheel_rig(i,hub,rc,rx,ry,rim,hubr,win,res,sky=False):
    u=TX[i][3];x0,y0=int((rc[0]-rx-6)*3),int(max(0,(rc[1]-ry-6)*3));x1,y1=int((rc[0]+rx+6)*3),int((rc[1]+ry+6)*3);f=res
    crop=u[y0:y1,x0:x1][::f,::f].copy();h,w=crop.shape[:2];X,Y=np.meshgrid(np.arange(w,dtype=f4)*f/3+x0/3,np.arange(h,dtype=f4)*f/3+y0/3);rho=np.zeros_like(X)
    for _ in range(25): cx=hub[0]+(rc[0]-hub[0])*rho;cy=hub[1]+(rc[1]-hub[1])*rho;rho=np.minimum(np.hypot((X-cx)/rx,(Y-cy)/ry),1.4)
    th=np.arctan2((Y-cy)/ry,(X-cx)/rx)%(2*np.pi);nr=int(rx*3/f);nt=nr*6
    R,An=np.meshgrid((np.arange(nr)+.5)/nr,np.arange(nt)/nt*2*np.pi,indexing='ij');sx=(hub[0]+(rc[0]-hub[0])*R+R*rx*np.cos(An)).astype(f4);sy=(hub[1]+(rc[1]-hub[1])*R+R*ry*np.sin(An)).astype(f4)
    col=cv2.remap(crop,(sx*3-x0)/f,(sy*3-y0)/f,cv2.INTER_LINEAR).astype(f4);dp=cv2.remap(np.load(f'd{i}.npy').astype(f4),sx,sy,cv2.INTER_LINEAR)
    m=np.zeros((nr,nt),f4)
    for r in range(nr):                                     # spokes = what sticks out of the depth map along the circle
        k=max(3,int(win/(2*np.pi*max((r+.5)/nr*rx,1))*nt));k=min(k,nt//5);row=np.concatenate([dp[r]]*3)[None];op=cv2.morphologyEx(row,cv2.MORPH_OPEN,np.ones((1,k),'u1'));m[r]=(row-op)[0,nt:2*nt]
    m=ss(.018,.05,m);rr_=R.astype(f4);m=np.maximum(m,np.maximum(ss(rim-.012,rim+.004,rr_),ss(hubr+.012,hubr-.004,rr_)));m=cv2.GaussianBlur(m,(0,0),1.1)
    L=col.mean(2)+3;wt=m+.02;c3=lambda a:np.concatenate([a]*3,1);bl=lambda a:cv2.GaussianBlur(c3(a),(0,0),sigmaX=nt/11,sigmaY=nr/16)[:,nt:2*nt];light=bl(L*wt)/bl(wt)
    flat=(col+3)/light[:,:,None]
    if sky:                                                 # twelve clean, even spokes
        k=12;off=((An+np.pi/k)%(2*np.pi/k)-np.pi/k)*R*rx;hwid=6.9-1.5*R;band=(R>hubr-.01)&(R<rim+.004);sp=ss(hwid+.55,hwid-.55,np.abs(off)).astype(f4)
        q=(R>.80)&(R<.90);tone=np.median(col[q],0);c=tone*(.80+.16*np.clip(-off/hwid,-1,1)-.20*ss(.6,1,np.abs(off)/hwid))[:,:,None]*(1+.05*(np.random.default_rng(2).random((nr,1,1))-.5))
        jn=(ss(rim-.05,rim,R)*.25+ss(hubr+.07,hubr,R)*.3)[:,:,None];c=c*(1-jn);flat=np.where(band[:,:,None],c/light[:,:,None],flat).astype(f4);m=np.where(band,sp,m).astype(f4)
    wrap=lambda a:np.concatenate([a,a[:,:2]],1);flat,m,light=wrap(flat),wrap(m),wrap(light)
    mr=(rho*nr-.5).astype(f4);mt=(th/(2*np.pi)*nt).astype(f4);al=np.clip((1-rho)*rx/2.,0,1)
    m0=cv2.remap(m,mt,mr,cv2.INTER_LINEAR)*(rho<1);hole=((cv2.dilate(m0,np.ones((9,9)))>.12)&(rho<rim+.02)).astype('u1')
    q=.5;small=cv2.inpaint(cv2.resize(crop,None,fx=q,fy=q,interpolation=cv2.INTER_AREA),cv2.resize(hole,(int(round(w*q)),int(round(h*q))),interpolation=cv2.INTER_NEAREST),7,cv2.INPAINT_TELEA);fill=cv2.GaussianBlur(cv2.resize(small,(w,h)),(0,0),2)
    if sky:
        k=(rho>.2)&(rho<.68)&(crop.mean(2)>150);c0=TX[i][3][330:420,1440:1560].reshape(-1,3).mean(0);fill=np.zeros_like(crop,dtype=f4)+c0;hole=((rho<rim+.02)*1).astype('u1');fill=fill*(1-.16*ss(.35,.75,rho))[:,:,None]
    hs=cv2.GaussianBlur(hole.astype(f4),(0,0),2)[:,:,None];bg=crop*(1-hs)+fill*hs;lt=cv2.remap(light,mt,mr,cv2.INTER_LINEAR)[:,:,None]
    def go(a,lv):
        q=((mt-a/(2*np.pi)*nt)%nt).astype(f4);c=(cv2.remap(flat,q,mr,cv2.INTER_LINEAR)*lt-3).clip(0,255);mm=(cv2.remap(m,q,mr,cv2.INTER_LINEAR)*al)[:,:,None]
        sh=cv2.GaussianBlur(np.roll(mm[:,:,0],(8//f*2,6//f*2),(0,1)),(0,0),7/f)[:,:,None]*(al[:,:,None]);b=bg*(1-.4*sh)
        o=(c*mm+(b*al[:,:,None]+crop*(1-al[:,:,None]))*(1-mm)).astype('u1');T=TX[i][lv].copy();s={3:1,2:2/3,1:.5}[lv];a0,b0,a1,b1=round(x0*s),round(y0*s),round(x1*s),round(y1*s)
        T[b0:b1,a0:a1]=cv2.resize(o,(a1-a0,b1-b0),interpolation=cv2.INTER_AREA);return T
    return go
G4=wheel_rig(4,*W4,.855,.205,34,2);G5=wheel_rig(5,*W5,.745,.19,27,1,True)
AT2=np.arange(20,41,.01);AA2=np.cumsum(np.interp(AT2,[20,29,32.6,33.5],[.62,.62,.12,.1]))*.01
def an(t): return float(np.interp(t,AT2,AA2))
def smoke(t):
    o=np.zeros((SH,SW),f4)
    for x0,y0,sz,sd in((295,153,1.05,0),(909,231,.7,7),(433,355,.5,3)):
        for k in range(70):
            a=(t*.13+k/70+sd*.13)%1;q=np.random.default_rng(k*7+sd);u,v,w_=q.random(3);x=x0+(a**1.25*230+(u-.5)*70*a+np.sin(a*8+w_*6)*9*a)*sz;y=y0-(a**.9*(150+70*v))*sz;g=(3.5+(14+30*w_)*a)*sz
            yy=slice(int(max(0,y-3*g)),int(max(1,y+3*g)));xs=slice(int(max(0,x-3*g)),int(x+3*g));Y,X=np.mgrid[yy,xs];o[yy,xs]+=(.42*(1-a)**1.5*min(1,a*25)*(.5+u))*np.exp(-((X-x)**2+(Y-y)**2)/(2*g*g))
    return ((1-np.exp(-o))*.62).astype(f4)
# ---------- scenes (every camera keeps drifting through the dissolves)
def s_city(t):
    p=t/13.;o,x,y=warp(1,(672,330),(960,mix(486,470,p)),mix(1.05,1.19,p),tz=.40*p,ty=mix(24,-8,p),extra=city_fx(t*.55))
    m=A.draw(t,1.0,99);
    if t<9 and m.max()>0:
        d=cv2.remap(D[1],x,y,cv2.INTER_LINEAR);m=m*(1-ss(.10,.17,d));f=cv2.resize(np.roll(FOG,int(t*14),1),(W,H));m=m*(1-.42*ss(.45,.75,f));o=ink(o,m,t,1.0,glow=.42)
    return o
NE=2420;TOT2=H-150+NE-150
def gauge(o,t,s):
    k=sm(7.6,8.8,t)*(1-sm(12.7,13.8,t))
    if k<=0: return o
    v=1200*np.clip((s-.04)/.93,0,1);L=np.zeros((H,W),f4);cv2.line(L,(1410,330),(1410,750),.55,1,cv2.LINE_AA)
    for j in range(-12,13):
        q=j*42-(v*1.1)%42;yy=540+q
        if 330<yy<750: n=round((v*1.1+q)/42);cv2.line(L,(1410,int(yy*16)//16),(1410+(34 if n%5==0 else 16),int(yy*16)//16),.8,1,cv2.LINE_AA)
    L*=np.clip(1-np.abs(Yn-540)/215,0,1)**.6;im=Image.new('L',(W,H),0);dr=ImageDraw.Draw(im);F=GF;tx=f'{int(round(v/5)*5):,}'.replace(',','.');x=1470
    for c in tx: a=48 if c!='.' else 20;dr.text((x+a/2,572),c,font=F,fill=255,anchor='ms');x+=a
    dr.text((x+20,572),'Meter',font=GF2,fill=215,anchor='ls');return ink(o,np.maximum(L,np.asarray(im).astype(f4)/255)*k,t,7,glow=.35,dark=.5)
GF=ImageFont.truetype('dl/EBG.ttf',104);GF2=ImageFont.truetype('dl/EBG.ttf',56)
def pos(t): return (.5*sm(6.6,13.6,t)+.5*(3*(q:=np.clip((t-6.6)/7.,0,1))**2-2*q**3))
WV=[cv2.resize(fbm(256,64,5,4,40+k),(700,900),interpolation=cv2.INTER_CUBIC) for k in(0,1)]
HOR=532
DH=None
def s_tunnel(t):
    p=lnr(11.5,24,t);z=mix(1.04,1.22,p)+.5*sm(18.8,24,t);tz=.60*np.clip(p,0,1.2)
    n=np.sin(t*5.1)*np.sin(t*2.3)*.5+np.sin(t*13)*.12;o,x,y=warp(2,(672,350),(960,mix(510,525,p)),z,tz=tz);o*=1.2*(1+.07*n)
    r=np.hypot(Xn-960,Yn-500);o*=(1-.42*ss(420,1200,r))[:,:,None];ls=0
    if t>18.2: l,ls=s_lamp(t);o=np.maximum(o*(1-.9*ss(.25,1.1,ls)),l)
    wt=sm(14.6,20.,t)                                         # the water rises: true height below the lens, taken from the depth map
    if wt>0 and ls<.95:
        d=cv2.remap(D[2],x,y,cv2.INTER_LINEAR)+.05;yy=(Yn-HOR);hgt=yy/d;lev=mix(1050,330,wt)
        u=(Yn-HOR).clip(4)
        px=((Xn-960)/u*160+t*9);py=9000/u
        rp=cv2.remap(WV[0],((px*.9)%698).astype(f4),((py*5+t*24)%898).astype(f4),cv2.INTER_LINEAR)+cv2.remap(WV[1],((px*1.4-t*22)%698).astype(f4),((py*8-t*17)%898).astype(f4),cv2.INTER_LINEAR)-1.0
        m=ss(lev-26,lev+26,hgt+rp*40)*ss(6,40,yy)*(1-ss(.22,.95,ls));amp=np.clip(u/300,0,1.4)
        ry=(HOR-yy*.93+rp*70*amp);rx=(Xn+rp*26*amp);src=cv2.GaussianBlur(o.clip(0,400),(0,0),1.6);ref=cv2.remap(src,rx.astype(f4),ry.astype(f4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        fr=(.92-.30*np.clip(yy/540,0,1))[:,:,None];wa=o*.10+ref*fr*np.array([1.06,.98,.90],f4)+np.array([9,7,4],f4)+(np.clip(rp-.30,0,1)*60*np.exp(-((Xn-960)/330)**2))[:,:,None]*np.array([.8,.95,1.],f4)
        edge=np.exp(-((hgt+rp*40-lev)/16)**2)*ss(20,90,yy);o=o*(1-m[:,:,None])+wa*m[:,:,None]+(edge*20*min(1,wt*8)*(1-ss(.22,.95,ls)))[:,:,None]*np.array([1,.95,.85],f4)
    tm=B.draw(t,14.6,18.9)
    if tm.max()>0:
        o=ink(o,tm,t,14.6,glow=.40,dark=.6);ws=812;yy=Yn-ws;rr2=np.sin(Yn*.16+t*2.6)*3+np.sin(Yn*.37-t*3.7+Xn*.01)*2.
        rf=cv2.remap(tm,(Xn+rr2*np.clip(yy/40,0,2.2)).astype(f4),(ws-yy*1.05+rr2*.6).astype(f4),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)*(yy>0)*np.clip(1-yy/150,0,1);rf=cv2.GaussianBlur(rf,(0,0),1.3)*.42*sm(15.4,17.4,t)
        o=o*(1-rf[:,:,None])+rf[:,:,None]*np.array([190,196,190],f4)
    return o
def s_lamp(t):
    a=sm(18.2,22.4,t);q=lnr(18.2,26,t);s=.015*(1.22/.015)**(a**.85)*(1+.10*max(0,q-.3))
    n=.5*np.sin(t*9.1)+.3*np.sin(t*14.7+1)+.35*np.sin(t*4.3);yy,xx=np.mgrid[0:SH,0:SW].astype(f4)
    g=np.exp(-(((xx-708)/90)**2+((yy-480)/85)**2))*(24+11*n)+np.exp(-(((xx-708)/330)**2+((yy-450)/280)**2))*(10+5*n)
    o,x,y=warp(3,(708,488),(960+36*a*s/1.22,mix(527,598,a)),s,extra=g[:,:,None]*np.array([.12,.55,1.],f4),border=cv2.BORDER_CONSTANT)
    m=ss(1.,.45,np.hypot((x-705)/470,(y-400)/400));k=ss(.6,1.18,s);return np.maximum(o-14*(1-k),0)*mix(m,1,k)[:,:,None]*(1+.04*n)*min(1,(t-18.2)/1.2),s
def s_wheel(t):
    p=lnr(22.3,28,t);z=mix(1.36,1.03,sm(-.35,1.05,p));lv=1 if z<1.12 else 2
    return warp(4,(679,390),(960,mix(542,540,p)),z,tex=G4(an(t),2),extra=steam(t,78,(.62,.80,.95),760,30))[0]*.96
def s_old(t):
    e=sm(25.6,32.3,t);e=.85*e+.15*np.clip(lnr(25.6,34.5,t),0,1);z=3.72*(1.0/3.72)**e;tg=(960,mix(540,205,(1-z/3.72)/(1-1/3.72)))
    o,x,y=warp(5,(676,142),tg,z,tz=mix(.09,.02,e),tex=G5(an(t),3 if z>1.75 else 2));sk=cv2.remap(SKY5,x,y,cv2.INTER_LINEAR);s=cv2.remap(smoke(t*.55),x,y,cv2.INTER_LINEAR)*sk*.8
    m=np.maximum(Y1.draw(t,29.6,span=5,grow=.02),Y2.draw(t,30.0,span=5,grow=.02))*sk
    if m.max()>0:                                              # the year soaks into the paper like ink
        n=cv2.resize(FOG,(W,H));th=1-sm(29.6,32.2,t);k=ss(th-.25,th+.12,n*.75+.2)*m*.86;ed=cv2.GaussianBlur(k,(0,0),5)*.35;k=np.maximum(k,ed)*(.90+.10*n);o=o*(1-k[:,:,None])+k[:,:,None]*np.array([24,36,50],f4)
    o=o*(1-s[:,:,None])+s[:,:,None]*np.array([78,100,114],f4);return o*(1.03+.02*np.sin(t*7)*np.sin(t*2))
def s_new(t):
    e=sm(29.5,39.5,t);z=mix(1.88,1.02,e)-.02*np.clip(lnr(31.5,40,t),0,1);o,x,y=warp(6,(671.5,143),(960,205),z,tz=.12*np.clip(lnr(31.5,40,t),0,1))
    sm_=cv2.remap(SKY,x*1.5,y*1.5,cv2.INTER_LINEAR);g=np.exp(-(((x-640)/420)**2+((y-560)/260)**2));o+=(g*24)[:,:,None]*np.array([.35,.7,1.],f4)
    o=(o-128)*1.06+122;sh=1-.13*ss(.45,.7,cv2.resize(np.roll(FOG,int(t*9),1),(W,H)))*sm_;o*=sh[:,:,None]
    m=np.maximum(T1.draw(t,34.3,span=6,grow=.02),T2.draw(t,35.1,span=6,grow=.02))
    if m.max()>0:
        k=m*sm_;s=np.roll(cv2.GaussianBlur(m,(0,0),12),(10,8),(0,1))*sm_*(1-k);o=o*(1-.16*s[:,:,None]);x_=(Xn+.35*Yn-(-300+2700*(t-35.2)/4.2))/190;l=np.exp(-x_*x_)
        face=np.array([30,33,38],f4)*(1+.5*ss(460,300,Yn))[:,:,None]+l[:,:,None]*np.array([64,120,170],f4);o=o*(1-.96*k[:,:,None])+face*.96*k[:,:,None]
    return ink(o,S2.draw(t,36.3,span=5),t,36.3,glow=.45,dark=.6)
def comp(t):
    if t<6.6: return s_city(t)
    if t<13.6:
        s=pos(t);Y0=s*TOT2;ys=np.arange(H)+Y0;o=np.zeros((H,W,3),f4);of=260*(1-sm(6.6,8.4,t));fade=ss(H-230+of,H-10+of,ys.astype(f4))[:,None,None];i0=int(np.floor(Y0));fr=np.float32([[1,0,0],[0,1,-(Y0-i0)]])
        shf=lambda a:cv2.warpAffine(a,fr,(W,H),flags=cv2.INTER_LINEAR)
        if Y0<H: c=s_city(t);c=np.vstack([c,np.repeat(cv2.GaussianBlur(c[-3:],(0,0),25)[-1:],H+2,0)]);o+=shf(c[i0:i0+H+1])*(1-fade)
        f2=ss(TOT2-230,TOT2+90,ys.astype(f4))[:,None,None];o+=shf(EARTH[np.clip(np.arange(i0-(H-190),i0-(H-190)+H+1),0,len(EARTH)-1)])*fade*(1-f2)*.92
        if Y0+H>TOT2-230: tn=s_tunnel(t);tn=np.vstack([np.repeat(cv2.GaussianBlur(tn[:3],(0,0),25)[:1],H+2,0),tn]);j=int(i0-TOT2+H+2);o+=shf(tn[max(j,0):max(j,0)+H+1])*f2 if j>=0 else 0
        sp=(pos(t+.01)-pos(t-.01))/.02*TOT2/30*.4
        if sp>2: k=int(sp)|1;o=cv2.blur(o,(1,k))
        return gauge(o,t,s)
    if t<14: return gauge(s_tunnel(t),t,1.)
    if t<22.4: return s_tunnel(t)
    X=lambda a,b,q,k=0:a*(1-q)+b*q
    if t<25.6:
        l=s_lamp(t)[0]
        if t<22.5: return l
        q=sm(22.5,25.2,t);w=s_wheel(t);lum=cv2.GaussianBlur(cv2.resize(w.mean(2),(480,270)),(0,0),6);lum=cv2.resize(lum/lum.max(),(W,H));qq=np.clip(q*1.7-(1-lum)*.7,0,1)[:,:,None];qq=qq*qq*(3-2*qq);return X(l,w,qq)
    if t<28.4: q=sm(25.6,28.2,t);return X(s_wheel(t),s_old(t),q)
    if t<31.8: return s_old(t)
    if t<35.4:                                                 # colour comes back like daylight crossing the square
        q=lnr(31.8,35.2,t);q=np.clip(q,0,1);f=(Xn+.25*Yn)/2200+(cv2.resize(FOG,(W,H))-.5)*.35;m=ss(0,.62,q*1.85-f-.1)[:,:,None];return X(s_old(t),s_new(t),m)+(m*(1-m))[:,:,:]*np.array([20,48,66],f4)
    return s_new(t)
def frame2(i):
    t=i/FPS;o=comp(t)
    if t<8: o+=dust(t*.5,36*(1-sm(6,8,t)),(160,190,230))
    elif 13<t<24: o+=dust(t*.6,75*sm(13,15,t)*(1-sm(22.5,24,t)),(130,175,215))
    elif t>33: o+=dust(t*.5,60*sm(33,36,t),(150,215,255))
    sep=sm(23.5,25.5,t)*(1-sm(32,34.5,t))
    if sep>0:
        r=np.random.default_rng(i//3);o*=1+.006*np.sin(t*11)*np.sin(t*3.1)*sep
        for _ in range(3): cv2.circle(o,(int(r.random()*W),int(r.random()*H)),int(r.integers(1,3)),(60,75,85),-1,cv2.LINE_AA) if r.random()<sep*.6 else 0
    hi=np.clip(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA)-160,0,200);o+=cv2.resize(cv2.GaussianBlur(hi,(0,0),11),(W,H))*.38
    ex=np.clip(o.max(2,keepdims=True)-235,0,400);o+=ex*np.array([.34,.30,.12],f4);o*=VIG
    g=np.random.default_rng(i).normal(size=(hh,hw)).astype(f4);o+=(cv2.resize(g,(W,H))*(2.8+2.2*sep))[:,:,None]
    o*=sm(-.5,1.4,t)*(1-sm(38.7,39.95,t));return o.clip(0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='s':
        import time
        for x in sys.argv[2:]: q=time.time();cv2.imwrite(f's_{float(x):05.2f}.jpg',cv2.resize(frame2(round(float(x)*30)),(1280,720),interpolation=cv2.INTER_AREA));print(x,round(time.time()-q,2),flush=True)
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame2(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
