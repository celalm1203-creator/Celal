"""Tools for the opening (first 30-40 s) only: words that stand inside the scene, and transitions that grow out of the picture. Later in the film use plain dissolves."""
from gfx import *
_r=np.random.default_rng(4);NZ=[cv2.resize(_r.random((90,24)).astype(f4),(700,900),interpolation=cv2.INTER_CUBIC) for _ in(0,1)]
tri=lambda v,p:np.abs((v%(2*p))-p)
def ripple(t): return cv2.remap(NZ[0],tri(X*.35+t*22,698).astype(f4),tri(Y*.9+t*60,898).astype(f4),1)+cv2.remap(NZ[1],tri(X*.6-t*30,698).astype(f4),tri(Y*1.5-t*45,898).astype(f4),1)-1
def word(lines,x=960,y=540,fit=1600,size=0,lead=1.02,al='m',w=W,h=H):   # coverage mask of big capitals, `fit` = width in pixels
    k=(tuple(lines),x,y,fit,size,lead,al,w,h)
    def mk():
        F=fnt('AX',200);sz=size or int(200*fit/max(F.getlength(l) for l in lines));A=Image.new('L',(w,h),0);d=ImageDraw.Draw(A)
        for i,l in enumerate(lines): F=fnt('AX',sz);d.text((x-(F.getlength(l)/2 if al=='m' else 0),y+(i-(len(lines)-1)/2)*sz*lead*.86+sz*.35),l,font=F,fill=255,anchor='ls')
        return np.asarray(A).astype(f4)/255
    return once(k,mk)
def lum(o,s=1): return o.mean(2) if s<=1 else cv2.resize(cv2.GaussianBlur(cv2.resize(o,(480,270),interpolation=cv2.INTER_AREA),(0,0),s/4),(W,H)).mean(2)
def ink(o,m,col,a=1.,shade=.0):                                  # paint the word so that it takes on the light and grain of what it stands on
    g=lum(o);b=lum(o,30);k=np.clip(1-shade+shade*(.5+.0065*(g-b)+.004*b),.15,1.3);m=m*a;return o*(1-.92*m[:,:,None])+(m*k*.95)[:,:,None]*col
def behind(o,m,front,col,a=1.,shade=.25): return ink(o,m*(1-front),col,a,shade)          # front = mask of what stands before the word (depth, sky or luminance mask)
def depth_front(k,view,level,soft_=.05):                         # mask of everything nearer than `level` (0 far .. 1 near); view=(x,y) source coordinates of the frame in picture pixels
    i,s,D=pic(k);z=D.shape[1]/i.shape[1];return ss(level,level+soft_,cv2.remap(D,(view[0]*z).astype(f4),(view[1]*z).astype(f4),1,borderMode=cv2.BORDER_REPLICATE))
def lie(m,quad): h,w=m.shape;return cv2.warpPerspective(m,cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),np.float32(quad)),(W,H),flags=1)   # word on a wall or on the ground: quad = 4 screen points (tl,tr,br,bl) following the vanishing lines
def reveal(m,u,x0=100,x1=1820,soft_=.25): return m*ss(0,soft_,u*(1+soft_)-(X-x0)/(x1-x0))
def water(o,lv,t,dark=.70):                                      # water standing at height lv: mirror, ripples, bright edge
    yy=Y-lv;u=np.clip(yy,1,None);px=(X-960)*2.2/(1+u/160)+t*22;py=2600/(1+u/70);r=cv2.remap(NZ[0],tri(px,698).astype(f4),tri(py+t*48,898).astype(f4),1)+cv2.remap(NZ[1],tri(px*1.6-t*30,698).astype(f4),tri(py*1.7-t*37,898).astype(f4),1)-1;a=np.clip(u/110,.05,1)
    rf=cv2.remap(cv2.GaussianBlur(o,(0,0),1.6),(X+r*13*a).astype(f4),(lv-yy+r*36*a).astype(f4),1,borderMode=cv2.BORDER_REFLECT);w=rf*(dark-.26*np.clip(yy/400,0,1))[:,:,None]*C(.92,1.,1.04)+C(8,14,16);k=ss(-1.5,1.5,yy+r*3)[:,:,None];return o*(1-k)+w*k+(np.exp(-(yy/2.4)**2)*30)[:,:,None]
# transitions: pass as tr=(tr_water,1.0) etc.  a = old frame, b = new frame, u = 0..1
def tr_water(a,b,u,t):                                           # water rises over the lens
    lv=mix(790,-90,u**1.25);r=ripple(t);k=ss(-2,2,Y-lv+r*16)*sm(0,.34,u);am=62*(1-u)**1.2;w=cv2.remap(b,(X+r*am).astype(f4),(Y+r*am*.8).astype(f4),1,borderMode=cv2.BORDER_REFLECT);q=.62*(1-u)**1.1;w=w*(1-q)+C(10,40,48)*q+(np.clip(r-.22,0,1)*150*(1-u))[:,:,None];return a*(1-k[:,:,None])+w*k[:,:,None]+(np.exp(-((Y-lv+r*16)/5)**2)*110*sm(0,.25,u))[:,:,None]
def strata(cols=((116,90,66),(136,108,74),(26,24,24),(104,84,60),(92,72,50),(22,20,20),(86,74,56),(66,56,42),(20,18,18),(56,48,38),(44,38,30))):
    h,w=720,960;y=np.arange(h,dtype=f4)[:,None];q=y+(noise(h,w,3,5,21)-.5)*70+(noise(h,w,20,40,22)-.5)*14;b=np.zeros((h,w,3),f4);t=-40;r=np.random.default_rng(1)
    for c in cols: k=20 if sum(c)<90 else r.uniform(70,100);b[(q>=t)&(q<t+k)]=C(*c);t+=k
    b[q>=t]=C(*cols[-1]);b=cv2.GaussianBlur(b,(0,0),1)*(.55+.45*noise(h,w,60,90,23)+.45*noise(h,w,200,300,24))[:,:,None];b=cv2.resize(b,(W,2300),interpolation=cv2.INTER_CUBIC);return np.vstack([b,b[::-1][:200]])
def tr_down(a,b,u,t):                                            # down through sand, soil, rock into the next scene
    E_=once('strata',strata);HT=H+2100;e=u**3*(u*(6*u-15)+10);y0=e*HT;v=30*u*u*(u-1)**2*HT/27*.42;ys=np.arange(H)+y0;ea=E_[np.clip((ys-H).astype(int),0,2299)]*(1.05-.35*(ys/HT))[:,None,None];fa=ss(H-90,H+30,ys)[:,None,None];fb=ss(HT-120,HT+60,ys)[:,None,None]
    o=a[np.clip(ys.astype(int),0,H-1)]*(1-fa)+ea*fa*(1-fb)+b[np.clip((ys-HT).astype(int),0,H-1)]*fb;n=int(v)|1;return cv2.blur(o.astype(f4),(1,n)) if n>2 else o
def tr_exit(a,b,u,t,cx=960,cy=505,r=150):                        # out of a dark opening (tunnel, tomb, gate) into daylight
    z=1+2.6*u**2.2;Z=lambda i,k:cv2.warpAffine(i,np.float32([[k,0,cx*(1-k)],[0,k,cy*(1-k)]]),(W,H),borderMode=cv2.BORDER_REFLECT);a=Z(a,z)*(1-.4*u);s=r*z+2100*u**3.2;dx=np.abs(X-cx)/(s*.8);dy=(Y-cy)/s;d=np.where(dy<0,np.hypot(dx,dy),np.maximum(dx,dy*1.02));k=ss(1.02,.97,d)[:,:,None]*sm(0,.35,u);w=(1-u)**1.5;b=Z(b,mix(.42,1,sm(0,1,u)))*(1-.72*w)+C(255,250,236)*.72*w
    return a*(1-k)+b*k+(np.exp(-np.clip(d-1,0,None)*5.5)*(d>1)*sm(0,.3,u)*(1-u)**.5*120)[:,:,None]*C(1,.95,.82)
def tr_dive(a,b,u,t,q=(960,600)):                                # into something dark at screen point q
    z=1+7*u**2.4;a=cv2.warpAffine(a,np.float32([[z,0,q[0]*(1-z)],[0,z,q[1]*(1-z)]]),(W,H));k=1.25-.25*sm(.5,1,u);return a*(1-sm(.35,.72,u))+cv2.warpAffine(b,np.float32([[k,0,960*(1-k)],[0,k,540*(1-k)]]),(W,H))*sm(.62,1,u)
def tr_fog(a,b,u,t):                                             # mist, dust or sand drifts through
    r=soft(ripple(t*.3).astype(f4),70)*3.2;k=ss(0,.55,u*1.7-.35-(1-X/W)*.35+r*.35);f=np.sin(np.pi*np.clip(k,0,1))*.55;o=a*(1-k[:,:,None])+b*k[:,:,None];return o*(1-f[:,:,None])+C(214,208,200)*f[:,:,None]
def tr_light(a,b,u,t): k=sm(.35,1,u);return a*(1-k)+(b+110*(1-u)**1.6)*k   # a light source in the old picture becomes the new sky; brighten the old shot towards its end
