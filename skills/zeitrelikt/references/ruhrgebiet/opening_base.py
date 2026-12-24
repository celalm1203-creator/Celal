import cv2,numpy as np,sys,subprocess
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(1);W,H=1920,1080;f4=np.float32;Z='../g/z/';FPS=30;DUR=33.0
X,Y=np.meshgrid(np.arange(W,dtype=f4),np.arange(H,dtype=f4));mix=lambda a,b,u:a+(b-a)*u
def ss(a,b,x): x=np.clip((x-a)/(b-a),0,1);return x*x*(3-2*x)
def sm(a,b,t): x=float(np.clip((t-a)/(b-a),0,1));return x**3*(x*(6*x-15)+10)
VIG=(1-.34*ss(.55,1.35,np.hypot((X-960)/1150,(Y-540)/760)))[:,:,None]
def grade(o,con=1.08,sat=.9,gain=1.,lift=0,cool=0):             # keep the real colours, calm them, deepen the shadows
    o=o.astype(f4)*gain;g=(o@np.array([.114,.587,.299],f4))[:,:,None];o=g+(o-g)*sat;o=(o-112)*con+107+lift
    s=np.clip(1-g/130,0,1);return o+s*np.array([5+cool,1,-3],f4)+(1-s)*np.array([-2,0,2],f4)
I={};D={}
def im(k):
    if k not in I: I[k]=cv2.imread(k+'.png');D[k]=np.load(k+'.npy')
    return I[k],D[k]
def par(k,z,cx=960,cy=540,tz=0,tx=0,ty=0,sx=None,sy=None):       # camera move with true parallax; (cx,cy) in the picture sits at (sx,sy) on screen
    i,d=im(k);q=i.shape[1]/W;sx=cx if sx is None else sx;sy=cy if sy is None else sy;x0=(X-sx)/z+cx;y0=(Y-sy)/z+cy;x,y=x0,y0
    if tz or tx or ty:
        for _ in range(5): e=cv2.remap(d,x/2,y/2,1,borderMode=cv2.BORDER_REPLICATE)-.4;x=x0+(-tz*(x0-cx)+tx)*e;y=y0+(-tz*(y0-cy)+ty)*e
    return x,y,q
def tex(k,x,y,q): return cv2.remap(im(k)[0],x*q,y*q,cv2.INTER_LINEAR if q*1.<2.2 else cv2.INTER_AREA*0+1,borderMode=cv2.BORDER_REFLECT).astype(f4)
_r=np.random.default_rng(4);NZ=[cv2.resize(_r.random((90,24)).astype(f4),(700,900),interpolation=cv2.INTER_CUBIC) for _ in(0,1)]
# ---- slow motion from the 50 fps mine footage, in-betweens from optical flow
class Slow:
    def __init__(s,f): s.c=cv2.VideoCapture(Z+f);s.F={};s.dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);s.fl={}
    def fr(s,n):
        if n not in s.F:
            if int(s.c.get(1))!=n: s.c.set(1,n)
            s.F[n]=s.c.read()[1]
            for k in [k for k in s.F if k<n-2]: s.F.pop(k)
        return s.F[n]
    def at(s,p):
        p=round(p) if abs(p-round(p))<.03 else p;n=int(p);u=p-n;a,b=s.fr(n),s.fr(n+1)
        if u<.03: return a.astype(f4)
        if n not in s.fl:
            g=[cv2.resize(cv2.cvtColor(v,6),(960,540),interpolation=cv2.INTER_AREA) for v in(a,b)];s.fl={n:[cv2.resize(cv2.GaussianBlur(s.dis.calc(g[i],g[1-i],None),(0,0),2),(W,H))*2 for i in(0,1)]}
        f,r=s.fl[n];A=cv2.remap(a,X-u*f[:,:,0],Y-u*f[:,:,1],1,borderMode=1);B=cv2.remap(b,X-(1-u)*r[:,:,0],Y-(1-u)*r[:,:,1],1,borderMode=1);return A*(1-u)+B*float(u)
MI=Slow('S1_04.mp4');PU=Slow('S1_01.mp4')
def scale(o,z,cx,cy): return cv2.warpAffine(o,np.float32([[z,0,960-cx*z],[0,z,540-cy*z]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def miner(t):                                                    # his lamp comes out of the dark towards us
    o=MI.at(2+t*21.);z=1.10+.035*t/4.6;o=scale(o,z,mix(800,905,sm(0,4.6,t)),mix(560,540,t/4.6));e=sm(-.2,2.6,t);l=mix(.10,1.12,e);return grade(o,1.14,.82,l*1.05,cool=2)
def zollverein(t):                                               # t 0..4.4
    x,y,q=par('zol',1.03+.05*t/4.4,960,560,tz=.05*t/4.4,ty=-10*t/4.4);o=tex('zol',x,y,q);lv=1105-330*sm(-.9,4.6,t);yy=Y-lv;u=np.clip(yy,1,None)
    px=(X-960)*2.2/(1+u/160)+t*22;py=2600/(1+u/70);r=cv2.remap(NZ[0],(px%698).astype(f4),((py+t*48)%898).astype(f4),1)+cv2.remap(NZ[1],((px*1.6-t*30)%698).astype(f4),((py*1.7-t*37)%898).astype(f4),1)-1
    a=np.clip(u/110,.05,1);rf=cv2.remap(cv2.GaussianBlur(o,(0,0),1.6),(X+r*13*a).astype(f4),(lv-yy+r*36*a).astype(f4),1,borderMode=cv2.BORDER_REFLECT);fr=(.70-.26*np.clip(yy/400,0,1))[:,:,None]
    wa=rf*fr*np.array([1.04,1.,.92],f4)+np.array([16,14,8],f4);m=ss(-1.5,1.5,yy+r*3)[:,:,None];o=o*(1-m)+wa*m+(np.exp(-(yy/2.4)**2)*30)[:,:,None];return grade(o,1.16,.92,.88,cool=4)
def dortmund(t): x,y,q=par('dor',1.05+.05*t/3,960,600,tz=.05*t/3,tx=14*t/3);return grade(tex('dor',x,y,q),1.12,1.05,1.08)
def tunnel(t):
    x,y,q=par('tun',1.05+.16*t/4,960,470,tz=.26*t/4);n=np.sin(t*5.1)*np.sin(t*2.3)*.05+np.sin(t*13)*.012;return grade(tex('tun',x,y,q),1.08,.95,1.25*(1+n))
QA,QB,QC,QD=(748.5,746.),(870.,742.),(888.5,887.5),(758.5,893.);DP=122.;BX,BY,BW,BH=730,724,180,185   # the lawn, in picture units
def earth():
    h,w=int(DP*3)+4,BW*3;r=np.random.default_rng(9);n=lambda a,b:cv2.resize(r.random((a,b)).astype(f4),(w,h),interpolation=cv2.INTER_CUBIC);y=np.arange(h,dtype=f4)[:,None];q=y+(n(3,9)-.5)*26+(n(12,40)-.5)*9;b=np.zeros((h,w,3),f4);t=0
    for th,c in((16,(38,56,64)),(44,(62,92,122)),(38,(74,104,130)),(12,(30,30,34)),(60,(70,92,108)),(52,(52,72,88)),(14,(22,22,24)),(70,(58,72,82)),(99,(40,50,58))): b[(q>=t)&(q<t+th)]=c;t+=th
    b=cv2.GaussianBlur(b,(0,0),1.1)*(.62+.42*n(70,120)+.34*n(160,260))[:,:,None];return b*(1.02-.55*(y/h))[:,:,None]
EA=earth()
def pit(d):                                                      # the block of ground slides down, the cut earth shows behind it
    T=im('aer')[0];x0,y0,w,h=BX*3,BY*3,BW*3,BH*3;c=T[y0:y0+h,x0:x0+w].astype(f4)
    if d<.02: return c
    u,v=np.meshgrid((np.arange(w,dtype=f4)+.5)/3+BX,(np.arange(h,dtype=f4)+.5)/3+BY);pg=np.array([[(p[0]-BX)*3*16,(p[1]-BY)*3*16] for p in(QA,QB,QC,QD)],np.int32);m=np.zeros((h,w),'u1');cv2.fillPoly(m,[pg],255,cv2.LINE_AA,4);m=m.astype(f4)/255
    ln=lambda x,p,q:p[1]+(x-p[0])*(q[1]-p[1])/(q[0]-p[0]);top=np.where(u<QA[0],1e3,np.where(u<QB[0],ln(u,QA,QB),ln(u,QB,QC)));dep=v-top
    fl=cv2.remap(T,((u*3)-.5).astype(f4),((v-d)*3-.5).astype(f4),1).astype(f4)*(1-.42*min(1,d/DP));wl=cv2.remap(EA,(np.mgrid[0:h,0:w][1]).astype(f4),(dep*3).clip(0,EA.shape[0]-2).astype(f4),1)
    wl=wl*np.where(u>QB[0],.62,1.)[:,:,None]*(1-.35*ss(QA[0]+26,QA[0],u))[:,:,None];k=ss(-.35,.35,dep-d)[:,:,None];fl=fl*(1-.5*np.exp(-np.clip(dep-d,0,None)/5))[:,:,None];i=wl*(1-k)+fl*k;i=i*(1-.55*np.exp(-np.clip(dep,0,None)/1.0))[:,:,None]
    return c*(1-m[:,:,None])+i*m[:,:,None]
def aerial(t):                                                   # t 0..9 ; the ground goes down with the words "25 Meter abgesackt"
    e=sm(.15,5.6,t);z=float(np.exp(mix(np.log(1.02),np.log(2.75),e)))*(1+.022*t);px,py=mix(960,846,e),mix(540,812,e);sx,sy=960,540;x=(X-sx)/z+px;y=(Y-sy)/z+py;q=3.;d=DP*sm(1.6,4.5,t)
    if z<1.9: lv=I.setdefault('aer2',cv2.resize(im('aer')[0],(2880,1620),interpolation=cv2.INTER_AREA));A_=cv2.remap(lv,(x*1.5-.25).astype(f4),(y*1.5-.25).astype(f4),1,borderMode=2).astype(f4)
    if z>1.5: B_=cv2.remap(im('aer')[0],(x*3-.5).astype(f4),(y*3-.5).astype(f4),1,borderMode=2).astype(f4)
    o=A_ if z<=1.5 else B_ if z>=1.9 else A_*(1-(z-1.5)/.4)+B_*((z-1.5)/.4)
    if d>.02: p=pit(d);r=cv2.remap(p,((x-BX)*3-.5).astype(f4),((y-BY)*3-.5).astype(f4),1);k=((x>BX+1)&(x<BX+BW-1)&(y>BY+1)&(y<BY+BH-1))[:,:,None];o=np.where(k,r,o)
    o=grade(o,1.10,.86,.95,cool=3);S=lambda a,b:((a-px)*z+sx,(b-py)*z+sy);N=2
    def layer(): L=Image.new('RGBA',(W*N,H*N),(0,0,0,0));return L,ImageDraw.Draw(L)
    def put(o,L,k=1.): a=np.asarray(L.resize((W,H),Image.LANCZOS)).astype(f4);al=a[:,:,3:]/255*k;return o*(1-al)+a[:,:,2::-1]*al
    P=lambda pts:[(a*N,b*N) for a,b in pts]
    k=sm(6.0,6.9,t)
    if k>0:                                                      # six-storey house (21 m) at the same scale, as an architect's model
        L,D_=layer();u=DP/25;hw,hh=11.5*u,17.5*u;gx,gy=798.,772.+DP*sm(6.9,8.75,t);dx,dy=5.2*u,-3.6*u;f=lambda a,b,c:S(gx-hw/2+a*hw+c*dx,gy-b*hh+c*dy);rf=lambda a:S(gx-hw/2+a*hw+.5*dx,gy-hh-3.4*u+.5*dy)
        D_.polygon(P([f(1,0,0),f(1,0,1),f(1,1,1),rf(1),f(1,1,0)]),fill=(158,150,140,255));D_.polygon(P([f(0,0,0),f(1,0,0),f(1,1,0),f(0,1,0)]),fill=(226,219,206,255));D_.polygon(P([f(-.03,.985,-.04),f(1.03,.985,-.04),rf(1.03),rf(-.03)]),fill=(140,72,54,255))
        for i in range(6):
            for j in range(5):
                a0,b0=.075+j*.185,(i+.26)/6;D_.polygon(P([f(a0,b0,0),f(a0+.10,b0,0),f(a0+.10,b0+.088,0),f(a0,b0+.088,0)]),fill=(74,82,92,255) if (i*5+j)%8!=3 else (150,140,122,255))
            for j in(.22,.62): b0=(i+.26)/6;D_.polygon(P([f(1,b0,j),f(1,b0,j+.18),f(1,b0+.088,j+.18),f(1,b0+.088,j)]),fill=(70,74,82,255))
        near=[S(QD[0]-40,QD[1]+1.4),S(QC[0]+20,QC[1]-.5),S(QC[0]+20,QC[1]+220),S(QD[0]-40,QD[1]+220)];D2=Image.new('L',(W*N,H*N),255);ImageDraw.Draw(D2).polygon(P(near),fill=0);L.putalpha(Image.fromarray(np.minimum(np.asarray(L)[:,:,3],np.asarray(D2))))
        o=put(o,L,k)
    k=sm(3.3,4.3,t)
    if k>0:                                                      # one measure, one number: the only figure in the whole opening
        L,D_=layer();mx=896.;a,b=S(mx,742),S(mx,742+max(d,1));c=(246,242,236,255)
        for p,r in((a,b),((a[0]-11,a[1]),(a[0]+11,a[1])),((b[0]-11,b[1]),(b[0]+11,b[1]))): D_.line(P([p,r]),fill=c,width=5)
        D_.text(((a[0]+26)*N,(a[1]+b[1])/2*N),'25 m',font=ImageFont.truetype('J4.ttf',66*N),fill=c,anchor='lm');sh=np.asarray(L.resize((W,H),Image.BILINEAR))[:,:,3].astype(f4)/255;o=o*(1-.62*k*np.clip(cv2.GaussianBlur(sh,(0,0),16)*2.6,0,1))[:,:,None];o=put(o,L,k)
    return o
def pump(t): o=PU.at(30*8+t*30);return grade(scale(o,1.42+.05*t/2.2,880,690),1.14,.30,.95)
def jet(t):                                                      # the still water jet gets its flow back
    x,y,q=par('jet',1.04+.04*t/2.2,1000,560);vx,vy=1.,.24+.42*np.clip((y-520)/500,-.3,1);i=im('jet')[0]
    g=im('jet')[0];lum=cv2.remap(g,x*q,y*q,1).astype(f4).mean(2);M=ss(590,760,x)*ss(-160,10,y-(480-(x-620)*.10))*ss(300,120,y-(560+(x-620)*.52));M=cv2.GaussianBlur((M*ss(70,130,cv2.GaussianBlur(lum,(0,0),14))).astype(f4),(0,0),9)
    out=0
    for ph in(0,.5): f=(t*2.1+ph)%1;w=1-abs(2*f-1);off=(f-.5)*170*M;out=out+w*tex('jet',(x-off*vx).astype(f4),(y-off*vy).astype(f4),q)
    return grade(out,1.1,.82,.95)
def skyline(t): x,y,q=par('sky',1.04+.05*t/3,960,600,tz=.03*t/3,tx=8*t/3);return grade(tex('sky',x,y,q),1.06,.92,1.)
def fogt(t):
    x,y,q=par('fog',1.05+.05*t/6,1300,500,tz=.05*t/6);o=tex('fog',x,y,q);b=cv2.resize(NZ[0],(W*2,H*2),interpolation=cv2.INTER_CUBIC);s=int(t*34);m=cv2.GaussianBlur(b[300:300+H,s:s+W],(0,0),60);m=(m-m.min())/(np.ptp(m)+1e-5);k=.10+.34*m*(.5+.5*ss(300,1000,Y));o=o*(1-k[:,:,None])+np.array([214,204,200],f4)*k[:,:,None]
    o=grade(o,1.06,.9,.90,cool=3)
    for s,f,sz,yy,sp,a in(('DAS RUHRGEBIET','J3',80,395,16,sm(1.5,3.3,t)),('Aufstieg und Niedergang','J4',40,470,3,sm(2.3,4.0,t))):
        if a>0:
            A=Image.new('L',(W,H),0);d=ImageDraw.Draw(A);F=ImageFont.truetype(f+'.ttf',sz);cx=140
            for c in s: d.text((cx,yy),c,font=F,fill=255,anchor='ls');cx+=d.textlength(c,font=F)+sp
            m=np.asarray(A).astype(f4)[:,:,None]/255*a;o=o*(1-m)+m*np.array([44,34,28],f4)
    return o
# start on screen, scene, dissolve length into it (0 = straight cut)
SEQ=[(0,miner,0),(4.35,zollverein,.7),(8.55,dortmund,.5),(11.15,tunnel,.6),(14.75,aerial,0),(23.75,pump,0),(25.55,jet,0),(26.62,skyline,0),(27.75,fogt,1.0)]
def frame(i):
    t=i/FPS;k=max(j for j in range(len(SEQ)) if SEQ[j][0]<=t);s,f,dl=SEQ[k];o=f(t-s)
    if dl and t<s+dl: u=sm(s,s+dl,t);ps,pf,_=SEQ[k-1];o=pf(t-ps)*(1-u)+o*u
    o=o*VIG+cv2.resize(np.random.default_rng(i).normal(size=(540,960)).astype(f4),(W,H))[:,:,None]*2.6;o*=sm(-.3,.9,t)*(1-sm(DUR-1.1,DUR-.05,t));return o.clip(0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='s':
        for v in sys.argv[2:]: cv2.imwrite(f's_{float(v):05.2f}.jpg',cv2.resize(frame(round(float(v)*30)),(960,540),interpolation=cv2.INTER_AREA))
    else:
        a,b,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
