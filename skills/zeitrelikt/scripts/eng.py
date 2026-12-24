"""Zeitrelikt picture engine: photographs with depth, footage, archive prints, relief maps, type."""
import cv2,numpy as np,json,math,sys,os,re,difflib,subprocess
from PIL import Image,ImageDraw,ImageFont
from zr_paths import *
from relief import MP,defmap,borders,rings,gj,dem
cv2.setNumThreads(1);f4=np.float32;W,H=1920,1080;FPS=30
X,Y=np.meshgrid(np.arange(W,dtype=f4),np.arange(H,dtype=f4));hx,hy=np.meshgrid(np.arange(W//2,dtype=f4)*2+.5,np.arange(H//2,dtype=f4)*2+.5)
mix=lambda a,b,u:a+(b-a)*u
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def sm(a,b,t): x=float(np.clip((t-a)/(b-a),0,1));return x**3*(x*(6*x-15)+10)
C=lambda r,g,b:np.array([b,g,r],f4)
IV,RD,INK=C(244,238,226),C(200,62,38),C(30,26,24)
VIG=(1-.30*ss(.55,1.35,np.hypot((X-960)/1150,(Y-540)/760)))[:,:,None].astype(f4)
_g=np.random.default_rng(3);GR=[cv2.resize(_g.normal(size=(540,960)).astype(f4),(W,H))[:,:,None]*2.3 for _ in range(7)]
FONT={'AX':str(SKILL/'assets/display.ttf'),'AM':str(SKILL/'assets/text.ttf')};_F={};_T={}
def fnt(n,s):
    if (n,s) not in _F: _F[(n,s)]=ImageFont.truetype(FONT[n],s)
    return _F[(n,s)]
def tx(s,n,size,tr=0):                                           # cached line of type, returned as a padded alpha patch
    k=(s,n,size,tr)
    if k not in _T:
        F=fnt(n,size);d=ImageDraw.Draw(Image.new('L',(4,4)));w=int(sum(d.textlength(c,font=F)+tr for c in s))+60 if tr else int(d.textlength(s,font=F))+60;A=Image.new('L',(w,int(size*1.7)),0);d=ImageDraw.Draw(A);y=int(size*1.2)
        if tr:
            x=30
            for c in s: d.text((x,y),c,font=F,fill=255,anchor='ls');x+=d.textlength(c,font=F)+tr
        else: d.text((30,y),s,font=F,fill=255,anchor='ls')
        _T[k]=np.asarray(A).astype(f4)/255
    return _T[k]
def put(o,m,x,y,col,a=1.,shadow=.45):                            # paste an alpha patch, sub-pixel position
    if a<=.004: return o
    ix,iy=int(math.floor(x)),int(math.floor(y));h,w=m.shape;p=14;m=cv2.warpAffine(m,np.float32([[1,0,x-ix+p],[0,1,y-iy+p]]),(w+2*p+1,h+2*p+1));ix-=p;iy-=p;h,w=m.shape;x0,y0,x1,y1=max(ix,0),max(iy,0),min(ix+w,W),min(iy+h,H)
    if x1<=x0 or y1<=y0: return o
    m=m[y0-iy:y1-iy,x0-ix:x1-ix]*a;r=o[y0:y1,x0:x1]
    if shadow: r=r*(1-np.clip(cv2.GaussianBlur(m,(0,0),7)*1.5,0,1)[:,:,None]*shadow)
    o[y0:y1,x0:x1]=r*(1-m[:,:,None])+m[:,:,None]*col;return o
def text(o,s,x,y,n='AM',size=40,col=IV,a=1.,al='l',tr=0,shadow=.45):    # y is the baseline
    m=tx(s,n,size,tr);w=m.shape[1]-60;return put(o,m,x-30-(w/2 if al=='m' else w if al=='r' else 0),y-int(size*1.2),col,a,shadow)
def wipe(m,u,soft=.25): x=np.arange(m.shape[1],dtype=f4)/m.shape[1];return m*np.clip((u*(1+soft)-x)/soft,0,1)[None]
def corner(o,a): 
    if a>0: o*=1-(.46*a)*(ss(560,1080,Y)*ss(1250,0,X))[:,:,None]
    return o
def cap(o,t,main,sub='',t0=.9,t1=5.2):                           # small lower-left caption
    a=sm(t0,t0+1.,t)*(1-sm(t1,t1+.8,t))
    if a<=0: return o
    o=corner(o,a);y=968 if sub else 986;h=(78 if sub else 40);k=int(h*sm(t0-.1,t0+.7,t));o[y-34:y-34+k,112:117]=o[y-34:y-34+k,112:117]*(1-a)+RD*a
    d=(1-sm(t0,t0+1.1,t))*14;o=text(o,main,142+d,y,'AX',33,IV,a)
    return text(o,sub,142+d*1.6,y+42,'AM',29,C(214,206,192),a) if sub else o
def title(o,t,s,t0=.6,t1=5.0):                                   # chapter name, once per part
    a=1-sm(t1,t1+.9,t);u=sm(t0,t0+1.7,t)
    if a<=0 or u<=0: return o
    o=corner(o,a*min(1,u*2));L=s if isinstance(s,list) else [s];y0=958-(len(L)-1)*84
    n=int(110*sm(t0,t0+1.2,t));o[y0-104:y0-98,114:114+n]=o[y0-104:y0-98,114:114+n]*(1-a)+RD*a
    for i,l in enumerate(L): m=wipe(tx(l,'AX',74),sm(t0+.15+i*.25,t0+2.0+i*.25,t));o=put(o,m,112-30,y0+i*84-int(74*1.2),IV,a)
    return o
# ---------- colour
def grade(o,sat=.92,con=1.07,gain=1.,tint=None):
    o=o*gain;g=o@np.array([.114,.587,.299],f4)
    if sat!=1: o=g[:,:,None]+(o-g[:,:,None])*sat
    if tint is not None: o=o*(1-tint[1])+g[:,:,None]*tint[0]*tint[1]
    return (o-112)*con+108
SEP=(C(1.05,.99,.88),.62)
# ---------- pictures
_I={}
def pic(k):
    if k not in _I:
        if len(_I)>5: _I.pop(next(iter(_I)))
        i=cv2.imread(str(CACHE/f'ph/{k}.jpg'));_I[k]=(i,cv2.resize(i,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),np.load(CACHE/f'ph/{k}.npy').astype(f4))
    return _I[k]
def ph(k,r0,r1,par=.05,dx=0,sat=.92,con=1.07,gain=1.,tint=None):
    """full-frame move over a photograph. r = (centre x, centre y, width) as fractions of the picture; par/dx = depth parallax"""
    def f(t,d):
        i,s,D=pic(k);h,w=i.shape[:2];u=.5*(t/d)+.5*sm(-.15*d,1.15*d,t);cx,cy,rw=[mix(a,b,u) for a,b in zip(r0,r1)];rw=min(rw,1,h/w*16/9);rh=rw*9/16*w/h;cx=min(max(cx,rw/2),1-rw/2);cy=min(max(cy,rh/2),1-rh/2);q=rw*w/W
        x=(hx-960)*q+cx*w;y=(hy-540)*q+cy*h;v=(u-.5)*2;z=D.shape[1]/w
        for _ in range(3): e=cv2.remap(D,x*z,y*z,1,borderMode=cv2.BORDER_REPLICATE)-.45;e1=x;x=(hx-960)*q*(1-par*v*e)+cx*w+dx*v*q*e;y=(hy-540)*q*(1-par*v*e)+cy*h
        x=cv2.resize(x,(W,H));y=cv2.resize(y,(W,H));o=cv2.remap(i,x,y,1,borderMode=cv2.BORDER_REFLECT) if q<1.35 else cv2.remap(s,x*.6-.2,y*.6-.2,1,borderMode=cv2.BORDER_REFLECT)
        return grade(o.astype(f4),sat,con,gain,tint)
    return f
_B={}
def pr(k,base,side=0,hfit=.80,wfit=.62,tint=None,sat=.95,drift=1.,gain=1.):
    """a small archive print lying on a coloured board, drifting very slowly"""
    def f(t,d):
        i,s,D=pic(k);h,w=i.shape[:2];key=(k,tuple(base))
        if key not in _B:
            if len(_B)>3: _B.pop(next(iter(_B)))
            g=cv2.resize(s[int(s.shape[0]*.2):int(s.shape[0]*.8)],(192,108),interpolation=cv2.INTER_AREA);g=cv2.resize(cv2.GaussianBlur(g,(0,0),9),(W,H),interpolation=cv2.INTER_CUBIC).astype(f4).mean(2)/255;r=np.random.default_rng(5);n=cv2.GaussianBlur(cv2.resize(r.normal(size=(H,W)).astype(f4),(W,H)),(0,0),1.1)*2.2+cv2.resize(r.normal(size=(9,16)).astype(f4),(W,H),interpolation=cv2.INTER_CUBIC)*2.
            _B[key]=(np.array(base,f4)[None,None]*(.62+.62*g)[:,:,None]+n[:,:,None])*(1.10-.38*(Y/H)[:,:,None])
        o=_B[key].copy();sc=min(H*hfit/h,W*wfit/w);u=t/d;z=sc*(1+.045*drift*u);cx,cy=960+side*(W*.19)+mix(-9,9,u)*drift,528+mix(5,-5,u);a=mix(-.9,.7,u)*drift;p=[]
        for ax,ay in((-1,-1),(1,-1),(1,1),(-1,1)):
            xx,yy=ax*w/2*z,ay*h/2*z;zz=1+xx*math.radians(a)*2.4/W*.9;p.append((cx+xx/zz,cy+yy/zz))
        q=np.float32(p);M=cv2.getPerspectiveTransform(np.float32([[0,0],[s.shape[1],0],[s.shape[1],s.shape[0]],[0,s.shape[0]]]),q);m=np.zeros((H//2,W//2),'u1');cv2.fillPoly(m,[np.round((q+[16,24])*8).astype(np.int32)],255,cv2.LINE_AA,4);sh=cv2.resize(cv2.GaussianBlur(m,(0,0),15),(W,H)).astype(f4)/255;o*=(1-.62*sh)[:,:,None]
        m=np.zeros((H,W),'u1');cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4);m=m.astype(f4)[:,:,None]/255;pp=grade(cv2.warpPerspective(s,M,(W,H),flags=cv2.INTER_AREA if 0 else 1,borderMode=cv2.BORDER_REPLICATE).astype(f4),sat,1.05,gain,tint);return o*(1-m)+pp*m
    return f
# ---------- footage
class Clip:
    def __init__(s,f): s.c=cv2.VideoCapture(f);s.n=-1;s.fr=None;s.rate=s.c.get(5);s.N=int(s.c.get(7))
    def at(s,n):
        n=int(min(max(n,0),s.N-2))
        if n==s.n: return s.fr
        if n<s.n or n>s.n+40: s.c.set(1,n);s.n=n-1
        while s.n<n:
            ok,i=s.c.read();s.n+=1
            if ok: s.fr=i
        return s.fr
_C={}
def clip(k):
    if k not in _C: _C[k]=Clip(media(k,('mp4','mov','webm')))
    return _C[k]
def vd(k,t0,r0=(.5,.5,1),r1=None,speed=1.,sat=.9,con=1.07,gain=1.,tint=None,ramp=None):
    def f(t,d):
        c=clip(k);tt=ramp(t,d) if ramp else t*speed;i=c.at((t0+tt)*c.rate);h,w=i.shape[:2];a=r1 or r0;cx,cy,rw=[mix(p,q,t/d) for p,q in zip(r0,a)];q=rw*w/W;M=np.float32([[1/q,0,960-cx*w/q],[0,1/q,540-cy*h/q]])
        o=cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_CUBIC if q<.9 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT).astype(f4);return grade(o,sat,con,gain,tint)
    return f
def film(k,t0,box,base,hfit=.84,sat=0.,tint=SEP,speed=1.):       # very old, low-resolution film: shown smaller, as projected
    def f(t,d):
        c=clip(k);i=c.at((t0+t*speed)*c.rate);h,w=i.shape[:2];a,b,e,g=box;i=i[int(b*h):int(g*h),int(a*w):int(e*w)];h,w=i.shape[:2];q=H*hfit*(1+.02*t/d)/h;i=cv2.resize(i,None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC);i=cv2.addWeighted(i,1.35,cv2.GaussianBlur(i,(0,0),2.2),-.35,0);h,w=i.shape[:2]
        o=np.array(base,f4)[None,None]*(1.05-.45*np.hypot((X-960)/1300,(Y-540)/800))[:,:,None];gl=np.zeros((H//4,W//4),f4);x0,y0=(W-w)//2,(H-h)//2-8;gl[y0//4:(y0+h)//4,x0//4:(x0+w)//4]=1;o=o*(1+.55*cv2.resize(cv2.GaussianBlur(gl,(0,0),22),(W,H)))[:,:,None]
        y1,x1=max(y0,0),max(x0,0);p=grade(i.astype(f4),sat,1.06,1.05+.03*np.sin(t*17)*np.sin(t*5),tint);o[y1:y0+h,x1:x0+w]=p[y1-y0:,x1-x0:][:H-y1,:W-x1];return o
    return f
# ---------- maps
_M={}
def mimg(k):
    if k not in _M:
        if len(_M)>2: _M.pop(next(iter(_M)))
        i=cv2.imread(str(CACHE/f'maps/{k}.png'));_M[k]=(i,cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
    return _M[k]
class View:
    def __init__(s,k,c0,c1,u):                                   # c = (lon, lat, zoom)   zoom 1 = whole map picture
        m=MP[k];a,b=m.p(c0[0],c0[1]),m.p(c1[0],c1[1]);s.z=math.exp(mix(math.log(c0[2]),math.log(c1[2]),u))*.5;s.cx,s.cy=mix(a[0],b[0],u),mix(a[1],b[1],u);vw,vh=960/s.z,540/s.z;s.cx=min(max(s.cx,vw),m.W-vw);s.cy=min(max(s.cy,vh),m.H-vh);s.m=m;s.k=k
    def p(s,lo,la): x,y=s.m.p(lo,la);return ((x-s.cx)*s.z+960,(y-s.cy)*s.z+540)
    def draw(s,sat=1.,gain=1.):
        i,h=mimg(s.k);z=s.z
        if z<.62: o=cv2.warpAffine(h,np.float32([[2*z,0,960-s.cx*z],[0,2*z,540-s.cy*z]]),(W,H),flags=1)
        else: o=cv2.warpAffine(i,np.float32([[z,0,960-s.cx*z],[0,z,540-s.cy*z]]),(W,H),flags=1)
        return grade(o.astype(f4),sat,1.04,gain)
def mask(fn): a=np.zeros((H,W),'u1');fn(a);return a.astype(f4)/255
def pl(a,p,w,closed=False): cv2.polylines(a,[np.round(np.array(p)*16).astype(np.int32)],closed,255,w,cv2.LINE_AA,4)
def lay(o,m,col,a=1.): m=(m*a)[:,:,None];return o*(1-m)+m*col
def soft(m,s): return cv2.resize(cv2.GaussianBlur(cv2.resize(m,(480,270),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H))
def bow(v,a,b,k=.16,n=70):                                       # curved way between two places
    (x0,y0),(x1,y1)=v.p(*a),v.p(*b);cx,cy=(x0+x1)/2+(y1-y0)*k,(y0+y1)/2-(x1-x0)*k;return [((1-s)**2*x0+2*s*(1-s)*cx+s*s*x1,(1-s)**2*y0+2*s*(1-s)*cy+s*s*y1) for s in np.linspace(0,1,n)]
def ways(o,L,t,col=C(255,196,120),w=5):                          # L = [(points, start, duration)]: lines grow, small lights travel along them
    a=np.zeros((H,W),'u1');b=np.zeros((H,W),'u1')
    for p,s,d in L:
        u=sm(s,s+d,t);n=max(2,int(u*len(p)))
        if u<=0: continue
        pl(a,p[:n],w)
        for j in range(4):
            q=(t*.16+j/4)%1
            if q<u: x,y=p[int(q*(len(p)-1))];cv2.circle(b,(int(x*8),int(y*8)),int(6.5*8),255,-1,cv2.LINE_AA,3)
    a=a.astype(f4)/255;b=b.astype(f4)/255;o=o*(1-.35*soft(a,14))[:,:,None];o=lay(o,a,col,.85);return lay(o+(soft(b,16)*190)[:,:,None]*col/255,b,C(255,246,228))
def dot(o,x,y,r,col=RD,a=1.,ring=0.):
    m=mask(lambda k:cv2.circle(k,(int(x*16),int(y*16)),int(r*16),255,-1,cv2.LINE_AA,4));o=lay(o*(1-.4*a*soft(m,10))[:,:,None],m,IV,a);m=mask(lambda k:cv2.circle(k,(int(x*16),int(y*16)),int(r*.62*16),255,-1,cv2.LINE_AA,4));o=lay(o,m,col,a)
    if ring>0: m=mask(lambda k:cv2.circle(k,(int(x*16),int(y*16)),int((r+70*ring)*16),255,3,cv2.LINE_AA,4));o=lay(o,m,IV,a*(1-ring)*.8)
    return o
def city(o,v,n,lo,la,a,dx=18,dy=9,size=30,al='l',r=8,col=RD): 
    if a<=0: return o
    x,y=v.p(lo,la);o=dot(o,x,y,r,col,a);return text(o,n,x+dx,y+dy,'AM',size,IV,a,al,shadow=.7)
def area(o,v,rings,col,a,edge=.8):
    q=[np.round(np.array([v.p(*p[:2]) for p in r])*16).astype(np.int32) for r in rings]
    def f(k): 
        for r in q: cv2.fillPoly(k,[r],255,cv2.LINE_AA,4)
    m=mask(f);e=np.zeros((H,W),'u1');[cv2.polylines(e,[r],True,255,3,cv2.LINE_AA,4) for r in q];o=o*(1-.0)+0;g=o.mean(2,keepdims=True);o=o*(1-m[:,:,None]*a)+(g*.75+40)*col/170*m[:,:,None]*a;return lay(o,e.astype(f4)/255,IV,a*edge)
