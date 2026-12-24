from eng import *
from relief import rings,gj,dem
import heapq
P=lambda *c:C(*c)
_S={}
def once(k,f):
    if k not in _S: _S[k]=f()
    return _S[k]
def bgcol(c,v=.45): return np.array(C(*c),f4)[None,None]*(1.12-v*np.hypot((X-960)/1300,(Y-500)/820))[:,:,None]
def noise(h,w,gy,gx,s): r=np.random.default_rng(s);return cv2.resize(r.random((gy,gx)).astype(f4),(w,h),interpolation=cv2.INTER_CUBIC)
# ---- the ground cut open: shallow coal first, then shaft, steam pump and the deep seams
def _ground():
    h,w=2300,W;y=np.arange(h,dtype=f4)[:,None];n=noise(h,w,3,5,1);n2=noise(h,w,40,60,2);q=y+(n-.5)*150+(n2-.5)*16+np.arange(w,dtype=f4)[None]*.10-90;o=np.zeros((h,w,3),f4);cols=[(112,92,62),(134,112,78),(26,25,25),(120,104,82),(104,94,80),(24,23,23),(92,86,78),(80,76,72),(22,21,22),(70,68,68),(58,58,60),(20,20,21),(50,50,54)];th=[70,95,34,260,250,46,250,260,40,240,240,60,900];t=-60
    for c,k in zip(cols,th): o[(q>=t)&(q<t+k)]=C(*c);t+=k
    o=cv2.GaussianBlur(o,(0,0),1.4)*(.62+.30*noise(h,w,120,110,3)+.42*noise(h,w,500,420,4))[:,:,None];return o*(1.08-.42*(y/h))[:,:,None]
SKYC=None
def section(mode):
    def f(t,d):
        G=once('ground',_ground);s=(0 if mode==1 else mix(0,900,sm(.8,d-.6,t)));base=560;o=np.zeros((H,W,3),f4);hz=base-s
        sky=once('sky',lambda:(C(150,176,190)[None,None]*(1-(np.linspace(0,1,1100)[:,None,None])**1.4)+C(232,214,176)[None,None]*(np.linspace(0,1,1100)[:,None,None])**1.4+(noise(1100,W,7,9,9)[:,:,None]-.5)*22).astype(f4))
        y0=int(math.floor(s));fr=s-y0;top=max(0,int(round(hz)));
        if top>0: o[:top]=sky[1100-base+0+int(s):1100-base+int(s)+top][:top]
        gy=np.arange(top,H)-int(round(hz));o[top:]=G[np.clip(gy,0,2299)]
        hill=once('hill',lambda:(26*np.sin(np.arange(W)/330.)+14*np.sin(np.arange(W)/140.+1)).astype(f4))
        gr=hz-8+hill*.35;m=ss(-1,1,Y-gr[None])*ss(1,-1,Y-(gr[None]+22+6*np.sin(X/23.)));o=o*(1-m[:,:,None])+C(92,112,54)*(.85+.3*noise(H,W,90,200,6))[:,:,None]*m[:,:,None]
        b=mask(lambda k:cv2.fillPoly(k,[np.round(np.concatenate([np.stack([np.arange(0,W,8),gr[::8]-34-26*np.sin(np.arange(0,W,8)/210.+2)],1),[[W,hz+30],[0,hz+30]]])*16).astype(np.int32)],255,cv2.LINE_AA,4));k=b*ss(2,-2,Y-gr[None]);o=o*(1-.55*k[:,:,None])+C(120,128,92)*.55*k[:,:,None]
        def house(x,sc,c=(214,200,172)):
            yb=gr[int(x)]+6;a=lambda u,v:(x+u*sc,yb-v*sc);D=[([a(-30,0),a(30,0),a(30,34),a(-30,34)],c),([a(-37,33),a(37,33),a(24,62),a(-24,62)],(112,58,42))]
            for q,cc in D: nonlocal_o(q,cc)
            for u in(-20,-4,12): nonlocal_o([a(u,10),a(u+9,10),a(u+9,22),a(u,22)],(70,64,60))
        def nonlocal_o(q,c):
            nonlocal o;m=mask(lambda k:cv2.fillPoly(k,[np.round(np.array(q)*16).astype(np.int32)],255,cv2.LINE_AA,4));o=lay(o,m,C(*c))
        if hz>-150:
            for x,sc in((330,1.),(470,.8),(1500,1.05),(1660,.75)): house(x,sc)
        if mode==1:                                              # men can only reach the seam where it touches the surface
            u=sm(1.2,3.2,t);px=1130;q=[(px-120,hz-6),(px+130,hz-6),(px+82,hz+118*u),(px-70,hz+118*u)];m=mask(lambda k:cv2.fillPoly(k,[np.round(np.array(q)*16).astype(np.int32)],255,cv2.LINE_AA,4));o=o*(1-m[:,:,None]*.0);sk=C(214,200,168)*(.95);o=lay(o,m*ss(hz+150,hz-20,Y)*.55,C(60,48,38));
            a=sm(2.4,3.6,t);o=text(o,'Kohle',px+190,hz+92,'AX',40,IV,a);m=mask(lambda k:pl(k,[(px+70,hz+80),(px+178,hz+80)],3));o=lay(o,m,IV,a)
        else:
            sx=960;tp=hz-4;L=sm(.5,d-1.0,t);dp=hz+1330;yb=mix(tp+140,dp,L);m=ss(sx-47,sx-45,X)*ss(sx+47,sx+45,X)*ss(tp-1,tp+1,Y)*ss(yb+1,yb-1,Y);o=lay(o,m,C(20,18,17));e=(ss(5,3,np.abs(X-sx+47))+ss(5,3,np.abs(X-sx-47)))*ss(tp-1,tp+1,Y)*ss(yb+1,yb-1,Y);o=lay(o,e,C(150,120,88),.9)
            for z,sd in((520,1),(1000,-1),(1290,1)):              # galleries follow the seams
                gy=hz+z+(-10 if sd>0 else 30);u=sm(0,1.6,(yb-gy)/260)
                if u>0: x1=sx+sd*(47+620*u);m=ss(min(sx,x1)-1,min(sx,x1)+1,X)*ss(max(sx,x1)+1,max(sx,x1)-1,X)*ss(gy-32,gy-30,Y)*ss(gy+32,gy+30,Y);o=lay(o,m,C(24,21,19));[None for _ in()];o=o+(m*np.exp(-(((X-(sx+sd*330))/90)**2+((Y-gy+14)/34)**2)))[:,:,None]*C(230,160,80)*.9*u
            wl=yb-mix(30,16,L);m=ss(sx-45,sx-43,X)*ss(sx+45,sx+43,X)*ss(wl-1,wl+1,Y)*ss(yb+1,yb-1,Y);o=lay(o,m,C(70,120,140),.9)
            o=lay(o,ss(sx+14,sx+16,X)*ss(sx+27,sx+25,X)*ss(hz-90,hz-88,Y)*ss(yb-6,yb-8,Y),C(150,152,156))
            for j in range(9): yy=yb-((t*260+j*170)%max(200,yb-hz+80));o=lay(o,mask(lambda k:cv2.circle(k,(int((sx+20.5)*8),int(yy*8)),int(4.6*8),255,-1,cv2.LINE_AA,3))*(yy>hz-86),C(150,206,226))
            if hz>-330:                                          # engine house with its beam
                for q,c in(([(sx-190,hz+4),(sx-62,hz+4),(sx-62,hz-190),(sx-190,hz-190)],(142,84,62)),([(sx-202,hz-188),(sx-50,hz-188),(sx-126,hz-252)],(92,54,44)),([(sx-262,hz+4),(sx-222,hz+4),(sx-228,hz-300),(sx-256,hz-300)],(126,74,56))): nonlocal_o(q,c)
                an=.20*np.sin(t*2.6);cx,cy=sx-64,hz-168;nonlocal_o([(cx-92*np.cos(an),cy-92*np.sin(an)-8),(cx+92*np.cos(an),cy+92*np.sin(an)-8),(cx+92*np.cos(an),cy+92*np.sin(an)+8),(cx-92*np.cos(an),cy-92*np.sin(an)+8)],(64,62,62))
                for j in range(16): a=(t*.22+j/16)%1;xx,yy=sx-242+a*150,hz-306-a*190;r=np.exp(-(((X-xx)**2+(Y-yy)**2)/(2*(12+60*a)**2)));o=lay(o,r*(1-a)**1.4*.55,C(226,224,220))
        return grade(o,.95,1.05)
    return f
# ---- the region at dusk: every light is a settlement that grows
CIT=[('Duisburg',6.763,51.434,1.),('Oberhausen',6.863,51.496,.6),('Bottrop',6.929,51.523,.5),('Essen',7.012,51.456,1.15),('Gelsenkirchen',7.094,51.518,.9),('Bochum',7.216,51.482,.9),('Herne',7.226,51.538,.6),('Dortmund',7.468,51.514,1.15)]
def growth(t1,t2):
    r=np.random.default_rng(12);P_=[]
    for n,lo,la,s in CIT:
        for j in range(int(190*s)): R=abs(r.normal())*.075*s**.5;a=r.random()*6.28;P_.append((lo+R*np.cos(a)*1.5,la+R*np.sin(a)*.8,r.random()**.7,r.uniform(.6,1.5)))
    def f(t,d):
        v=View('ruhr',(7.16,51.50,1.05),(7.14,51.49,1.28),t/d);nt=sm(0,2.2,t);o=v.draw(mix(1,.55,nt),mix(1,.34,nt));o=o*(1-nt*.25)+o*C(.80,.95,1.25)*nt*.25;g=.09+.91*sm(t1-.9,t2+.8,t)
        a=np.zeros((H,W),f4);q=np.array([(*v.p(lo,la),b,s) for lo,la,b,s in P_])
        for x,y,b,s in q:
            k=min(1,max(0,(g-b)*7))
            if k>0 and 3<x<W-4 and 3<y<H-4: cv2.circle(a,(int(x*8),int(y*8)),int((1.5+1.4*s)*8),float(k),-1,cv2.LINE_AA,3)
        o=o+(soft(a,30)*470+soft(a,9)*190)[:,:,None]*C(1.,.66,.30)+a[:,:,None]*C(255,226,170);o=o*(1-.55*ss(640,1000,Y))[:,:,None]
        for (s,sub,a0,a1) in(('370.000 Menschen','1850',.9,t1-.7),('3 Millionen Menschen','1905',t2-.9,99)):
            k=sm(a0,a0+1,t)*(1-sm(a1,a1+.7,t));o=text(o,s,112,940,'AX',72,IV,k,shadow=.6);o=text(o,sub,114,862,'AM',40,C(255,196,120),k,shadow=.6)
        return o
    return f
def migration(tw):                                               # where they came from
    PL=[('Posen',16.92,52.41,.6),('Ostpreußen',20.6,54.25,1.5),('Masuren',21.6,53.75,2.3)]
    def f(t,d):
        v=View('east',(15.6,52.3,1.04),(14.9,52.2,1.12),t/d);o=v.draw(.95,.80);R=(7.1,51.48);L=[]
        for i,(n,lo,la,s) in enumerate(PL):
            for j in(-1,0,1): L.append((bow(v,(lo+j*.5,la+j*.28),R,-.10-.03*j-.02*i),tw[i]+.25+.2*abs(j),2.2))
        o=ways(o,L,t);o=city(o,v,'Ruhrgebiet',*R,sm(.2,1,t),-22,58,38,'m',11)
        for i,(n,lo,la,s) in enumerate(PL): o=city(o,v,n,lo,la,sm(tw[i]-.1,tw[i]+.7,t),20,(-18,-18,34)[i],36)
        return o
    return f
def bells():                                                     # brass bell plate, drawn
    N=['Schmidt','Kowalski','Becker','Nowak','Schimanski','Yılmaz']
    def mk():
        h,w=1500,2300;o=np.zeros((h,w,3),f4)+C(112,58,44);r=np.random.default_rng(2)
        for y in range(0,h,86):
            for x in range(-120,w,236): s=118*((y//86)%2);o[y+6:y+82,max(0,x+s+6):max(0,x+s+230)]=C(150,82,60)*r.uniform(.78,1.14)
        o=cv2.GaussianBlur(o,(0,0),1.6)*(.82+.36*noise(h,w,300,460,7))[:,:,None];x0,y0,x1,y1=690,110,1610,1390;m=np.zeros((h,w),'u1');cv2.rectangle(m,(x0,y0),(x1,y1),255,-1);sh=cv2.GaussianBlur(np.roll(m,(26,20),(0,1)),(0,0),20).astype(f4)/255;o*=(1-.65*sh)[:,:,None];b=noise(1,h*1,1,900,3)
        br=(C(196,158,92)[None,None]*(.86+.16*np.repeat(noise(h,1,700,1,5),w,1)+.16*noise(h,w,4,5,8))[:,:,None]);mm=m.astype(f4)[:,:,None]/255;o=o*(1-mm)+br*mm;A=Image.fromarray(o.clip(0,255).astype('u1')[:,:,::-1]);d=ImageDraw.Draw(A)
        for k,n in enumerate(N):
            y=y0+80+k*196;d.rounded_rectangle((x0+70,y,x0+660,y+128),8,fill=(238,230,208),outline=(104,78,40),width=4);d.text((x0+104,y+68),n,font=fnt('AM',68),fill=(44,38,34),anchor='lm');cx,cy=x1-130,y+64
            for rr,c in((58,(96,72,36)),(52,(214,178,110)),(40,(120,92,50)),(36,(232,226,212)),(30,(246,242,232))): d.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill=c)
        return np.asarray(A)[:,:,::-1].copy()
    def f(t,d):
        i=once('bells',mk);u=t/d;q=mix(.98,.84,sm(-.2*d,1.1*d,t));cx,cy=mix(1170,1110,u),mix(560,860,sm(-.1*d,1.05*d,t));o=cv2.warpAffine(i,np.float32([[1/q,0,960-cx/q],[0,1/q,540-cy/q]]),(W,H),flags=1).astype(f4);l=np.exp(-(((X-mix(500,1300,u))/900)**2));return grade(o*(.72+.42*l)[:,:,None],.95)
    return f
def rings3():                                                    # three seamless steel tyres
    def f(t,d):
        o=bgcol((44,58,66),.6);cs=[(960,392),(812,648),(1108,648)];R=170;L=(-.55,-.83)
        for i,(x,y) in enumerate(cs):
            a=sm(.2+i*.55,1.7+i*.55,t);y=y-(1-a)*26;z=1+.03*t/d;x,y=960+(x-960)*z,540+(y-540)*z;r=np.hypot(X-x,Y-y);w=25*z;e=np.abs(r-R*z);m=ss(w+.8,w-.8,e)*a
            if a<=0: continue
            nx,ny=(X-x)/np.maximum(r,1),(Y-y)/np.maximum(r,1);p=(r-R*z)/w;nz=np.sqrt(np.clip(1-p*p,0,1));l=np.clip((nx*L[0]+ny*L[1])*p*.9+nz*.50,0,1);an=np.arctan2(ny,nx);sp=np.exp(-((np.sin((an-t*.25-i)*.5))/.22)**2)*nz**6
            sh=soft(np.roll(m,(16,12),(0,1)),16);o=o*(1-.5*sh*(1-m))[:,:,None];c=C(168,176,184)*(.28+.95*l)[:,:,None]+(sp*120)[:,:,None];o=o*(1-m[:,:,None])+c*m[:,:,None]
        return o
    return f
def empire():
    F=[r for q in gj('dl/w1880.json')['features'] if 'german' in str(q['properties'].get('NAME','')).lower() for r in rings(q['geometry'])]
    def f(t,d):
        v=View('east',(11.8,51.6,1.05),(11.2,51.5,1.16),t/d);o=v.draw(.8,.82);a=sm(.4,2.0,t);o=area(o,v,F,C(196,120,70),a*.62);o=city(o,v,'Berlin',13.40,52.52,sm(1.2,2,t),20,10,34);o=city(o,v,'Essen',7.01,51.46,sm(1.9,2.8,t),0,52,40,'m',12)
        k=sm(1.0,2.2,t);o=corner(o,k);o=text(o,'Deutsches Reich',112,930,'AX',56,IV,k);return text(o,'1871',114,985,'AM',40,C(255,196,120),k)
    return f
def troops(tw):
    def f(t,d):
        v=View('west',(5.1,50.3,1.02),(5.9,51.0,1.35),sm(0,d,t));o=v.draw(.9,.82);R=(7.0,51.47);a=sm(tw,tw+1.8,t);ring=[[(7.0+.62*np.cos(k)*1.0,51.47+.21*np.sin(k)) for k in np.linspace(0,6.283,60)]];o=area(o,v,ring,C(200,62,38),a*.7);L=[(bow(v,(3.2,49.6),(6.72,51.38),.10),tw-1.6,2.4),(bow(v,(5.2,49.1),(6.95,51.36),.08),tw-1.3,2.4),(bow(v,(4.4,50.9),(6.66,51.50),-.12),tw-1.0,2.2)]
        o=ways(o,L,t,C(214,226,240),7);k=sm(.4,1.3,t);x,y=v.p(3.9,49.5);o=text(o,'Frankreich',x,y,'AX',38,IV,k,'m',4);x,y=v.p(4.6,50.72);o=text(o,'Belgien',x,y,'AX',30,IV,k,'m',3);x,y=v.p(7.0,51.47);return text(o,'Ruhrgebiet',x,y-150*v.z*2 if 0 else y-78,'AX',38,IV,sm(tw-.4,tw+.5,t),'m')
    return f
def bread(t1,t2):                                                # price of one loaf in 1923
    def note():
        A=Image.new('RGB',(760,400),(206,196,160));d=ImageDraw.Draw(A);r=np.random.default_rng(4)
        for k in range(0,760,9): d.line([(k,0),(k-160,400)],fill=(192,182,146),width=2)
        d.rectangle((22,22,738,378),outline=(110,92,66),width=5);d.rectangle((36,36,724,364),outline=(140,120,88),width=2);d.ellipse((292,96,468,304),outline=(120,100,72),width=6);d.ellipse((306,112,454,288),outline=(150,130,96),width=3);d.text((380,200),'M',font=fnt('AX',92),fill=(120,96,66),anchor='mm')
        for x in(140,620): d.text((x,120),'Mark',font=fnt('AM',48),fill=(96,78,54),anchor='mm');d.text((x,290),'1923',font=fnt('AM',40),fill=(120,100,72),anchor='mm')
        return np.asarray(A)[:,:,::-1].astype(f4)*(.94+.1*noise(400,760,30,50,3))[:,:,None]
    R=np.random.default_rng(8);PO=[(R.normal(1330,250),R.uniform(180,1060),R.uniform(-.5,.5),R.random()) for _ in range(150)];PO.sort(key=lambda p:p[3])
    def f(t,d):
        n=once('note',note);o=bgcol((58,70,66),.5);u=sm(t1+.4,t2+1.2,t);N=3+int(147*u**1.6)
        if 'pile' not in _S or t<.05: _S['pile']=(0,None)
        cnt,base=_S['pile']
        if base is None or cnt>N-6: cnt=0;base=o.copy()
        done=max(0,N-6)
        def one(o,p,fall):
            x,y,a,_=p;y=y-(1-fall)*620;a=a+(1-fall)*.7;c,s=math.cos(a)*.42,math.sin(a)*.42;M=np.float32([[c,-s,x-380*c+200*s],[s,c,y-380*s-200*c]]);xs=max(0,int(x-200));xe=min(W,int(x+200));ys=max(0,int(y-200));ye=min(H,int(y+200))
            if xe<=xs or ye<=ys: return o
            M[0,2]-=xs;M[1,2]-=ys;w=cv2.warpAffine(n,M,(xe-xs,ye-ys));m=cv2.warpAffine(np.ones((400,760),f4),M,(xe-xs,ye-ys),flags=1);sh=cv2.GaussianBlur(np.roll(m,(7,5),(0,1)),(0,0),7);q=o[ys:ye,xs:xe]*(1-.42*sh*fall)[:,:,None];o[ys:ye,xs:xe]=q*(1-m[:,:,None])+w*m[:,:,None];return o
        for p in PO[cnt:done]: base=one(base,p,1.)
        _S['pile']=(done,base);o=base.copy();ph_=3+147*u**1.6
        for j,p in enumerate(PO[done:N]): o=one(o,p,sm(-1,6,(ph_-(done+j))*1.0) if u<1 else 1.)
        o=o*(1-.55*ss(1100,200,X))[:,:,None]
        for main,sub,a0,a1 in(('250 Mark','Januar 1923',t1-.4,t2-1.0),('201 Milliarden Mark','November 1923',t2-.5,99)):
            k=sm(a0,a0+.9,t)*(1-sm(a1,a1+.6,t));o=text(o,main,116,560,'AX',88 if len(main)<10 else 76,IV,k,shadow=.6);o=text(o,sub,120,466,'AM',42,C(255,196,120),k,shadow=.6);
        return text(o,'Preis für ein Brot',120,640,'AM',38,C(222,214,198),sm(t1-.6,t1+.4,t),shadow=.6)
    return f
def forced(tw):
    PT=[(30.5,50.4,.0),(28,53.8,.3),(36.2,50.0,.5),(24.0,49.8,.2),(21.0,52.2,.1),(32.0,47.5,.7),(37.6,54.5,.9),(2.35,48.9,1.4),(4.9,52.4,1.5),(4.4,50.8,1.7),(12.5,42.5,2.2),(20.5,44.8,1.9),(14.4,50.1,1.2),(25.3,54.7,.6),(-.6,44.8,2.0),(9.2,45.5,2.4)]
    def f(t,d):
        v=View('euro',(18,50.4,1.12),(14.5,50.8,1.32),t/d);o=v.draw(.35,.46);R=(7.05,51.47);L=[(bow(v,(lo,la),R,.10 if lo>7 else -.12),tw+s*1.25,2.3) for lo,la,s in PT];o=ways(o,L,t,C(222,214,204),3);x,y=v.p(*R);o=dot(o,x,y,12,RD,sm(.2,1,t));return text(o,'Ruhrgebiet',x,y+62,'AX',34,IV,sm(.3,1.1,t),'m',shadow=.7)
    return f
def people():                                                    # one light for every hundred people
    G=[(260+c*28.4,190+r*28.4) for r in range(20) for c in range(50)];R=np.random.default_rng(3);o_=R.permutation(1000)
    def f(t,d):
        o=bgcol((30,34,40),.5);a=np.zeros((H,W),f4);k=sm(0,2.6,t)*1080
        for i,(x,y) in enumerate(G):
            b=min(1,max(0,(k-o_[i])/70))
            if b>0: cv2.circle(a,(int(x*8),int(y*8)),int(6.2*8),float(b),-1,cv2.LINE_AA,3)
        o=o+(soft(a,10)*34)[:,:,None]*C(1,.9,.74);o=lay(o,a,C(226,218,204),.92);q=sm(1.3,2.3,t);o=text(o,'Mindestens 100.000 Menschen',260,860,'AX',52,IV,q);return text(o,'Zwangsarbeit bei Krupp. Jeder Punkt steht für hundert von ihnen.',262,918,'AM',34,C(214,206,192),q)
    return f
def bomber():
    def f(t,d):
        o=np.zeros((H,W,3),f4);hz=640;s=(Y/hz).clip(0,1);o[:]=C(16,26,44)*(1-s)[:,:,None]*1.0+C(58,82,106)*s[:,:,None];n=once('cl',lambda:.55*noise(H,W*2,7,16,3)+.45*noise(H,W*2,22,46,4));q=int(t*26);cl=ss(.45,.8,n[:,q:q+W])*ss(700,330,Y);mxx,my_=1330,210;r=np.hypot(X-mxx,Y-my_);o+=(np.exp(-r/210)*120+np.exp(-r/620)*46)[:,:,None]*C(.80,.90,1.);o=lay(o,ss(45,42,r),C(236,238,232));lit=np.exp(-r/420);o=o*(1-.62*cl[:,:,None])+(cl*(.30+.9*lit))[:,:,None]*C(84,104,126)*.9
        h=np.interp(X[0],np.linspace(0,W,14),[600,585,560,572,596,612,622,616,600,580,566,574,590,604]);o=lay(o,ss(-1,1,Y-h[None])*(Y<hz+2),C(14,20,28));w=Y>=hz;yy=(Y-hz).clip(1);rp=cv2.remap(once('w1',lambda:noise(900,1400,260,150,8)),(((X-960)/(.25+yy/150)+4000+t*20)%1399).astype(f4),((5200/(yy+14)+t*34)%899).astype(f4),1);wa=C(20,34,50)[None,None]*(1.1-.4*yy/440)[:,:,None]+(ss(.62,.90,rp)*np.exp(-((X-mxx)/(70+yy*.55))**2)*150)[:,:,None]*C(.85,.95,1)+(ss(.62,.9,rp)*22)[:,:,None];o=np.where(w[:,:,None],wa,o)
        z=mix(.62,1.75,(t/d)**1.35);x0,y0=960+mix(-150,40,t/d)+6*np.sin(t*1.1),mix(560,452,(t/d)**1.2)+4*np.sin(t*1.9);ro=.045*np.sin(t*.8)-.03;c_,s_=math.cos(ro),math.sin(ro);A=lambda u,v:(x0+(u*c_-v*s_)*z,y0+(u*s_+v*c_)*z)   # a Lancaster seen head-on
        def shape(k):
            F=lambda L_: cv2.fillPoly(k,[np.round(np.array([A(*p) for p in L_])*16).astype(np.int32)],255,cv2.LINE_AA,4)
            for g in(-1,1):
                F([(0,4),(g*70,6),(g*300,-34),(g*304,-31),(g*304,-28),(g*74,17),(0,16)]);F([(g*4,-10),(g*62,-13),(g*62,-9),(g*4,-5)]);cv2.ellipse(k,tuple(int(q*16) for q in A(g*63,-12)),(int(3.2*z*16),int(17*z*16)),math.degrees(ro),0,360,255,-1,cv2.LINE_AA,4)
                for e,yy in((62,8),(128,-3)): cv2.ellipse(k,tuple(int(q*16) for q in A(g*e,yy)),(int(10.5*z*16),int(12.5*z*16)),0,0,360,255,-1,cv2.LINE_AA,4)
            cv2.ellipse(k,tuple(int(q*16) for q in A(0,2)),(int(17*z*16),int(23*z*16)),math.degrees(ro),0,360,255,-1,cv2.LINE_AA,4);F([(-8,-18),(-6,-29),(6,-29),(8,-18)])
        mm=mask(shape);pp=np.zeros((H,W),'u1');[cv2.ellipse(pp,tuple(int(q*16) for q in A(g*e,yy)),(int(33*z*16),int(33*z*16)),0,0,360,255,-1,cv2.LINE_AA,4) for g in(-1,1) for e,yy in((62,8),(128,-3))]
        o=lay(o,pp.astype(f4)/255,C(120,140,160),.13);rf=cv2.warpAffine(mm,np.float32([[1,0,0],[0,-.55,hz+ (hz-y0)*1.0+.55*y0+ (hz-y0)*.0]]),(W,H));o=lay(o,cv2.GaussianBlur(rf,(0,0),6)*(Y>hz),C(8,14,24),.55);o=lay(o,mm,C(10,13,19),.98);e=np.clip(mm-np.roll(mm,max(1,int(2*z)),0),0,1)*mm;return lay(o,e,C(150,176,200),.8)
    return f
def bounce(t1):                                                  # how the bomb crossed the lake: side view
    def f(t,d):
        o=bgcol((26,44,60),.4);wl=690;o=np.where((Y>wl)[:,:,None],C(38,84,106)*(1.1-.5*((Y-wl)/390).clip(0,1))[:,:,None],o);bed=ss(-1,1,Y-(930+30*np.sin(X/300)));o=lay(o,bed,C(62,56,48));dam=[(1500,640),(1560,640),(1650,980),(1486,980)];m=mask(lambda k:cv2.fillPoly(k,[np.array(dam,np.int32)],255,cv2.LINE_AA));o=lay(o*(1-.0),m,C(168,160,146));o=np.where(((X>1575+(Y-640)*.265)&(Y>wl)&(Y<940))[:,:,None],bgcol((26,44,60),.4),o);o=lay(o,ss(-1,1,Y-945)*(X>1560),C(74,86,56))
        o=lay(o,mask(lambda k:pl(k,[(0,wl),(1494,wl)],2)),C(190,220,230),.6);T=t-t1*.25;xs=[300,620,880,1090,1260,1390,1486];hs=[0,120,86,58,36,20];ts=np.cumsum([0,.55,.62,.52,.44,.36,.3]);u0=.8;pts=[(180+(300-180)*s,330+(wl-330)*s*s) for s in np.linspace(0,1,20)]
        for a,b,h in zip(xs[:-1],xs[1:],hs[1:]+[8]): pts+=[(a+(b-a)*s,wl-10-4*h*s*(1-s)) for s in np.linspace(0,1,24)]
        pts+=[(1484,wl-8+s*170) for s in np.linspace(0,1,24)];u=np.clip((t-u0)/max(1.,d-u0-1.0),0,1);n=max(1,int(u*(len(pts)-1)));dsh=np.zeros((H,W),'u1');[pl(dsh,pts[j:j+3],4) for j in range(0,n-1,4) if n>2];o=lay(o,dsh.astype(f4)/255,IV,.75);x,y=pts[n];o=lay(o,mask(lambda k:cv2.circle(k,(int(x*8),int(y*8)),13*8,255,-1,cv2.LINE_AA,3)),C(228,92,58))
        for j,a in enumerate(xs[:-1]):
            k=(n-(20+24*j))/16
            if 0<k<2.4: r=20+46*k;o=lay(o,mask(lambda q:cv2.ellipse(q,(int(a),wl),(int(r),int(r*.22)),0,180,360,255,3,cv2.LINE_AA)),IV,max(0,1-k/2.4)*.8)
        i,s_,D=pic('S8_01');mm=ss(150,95,s_.mean(2)).astype(f4);z=.13;px=mix(60,560,t/d);M=np.float32([[-z,z*.13,px+mm.shape[1]*z],[z*.13,z,205]]);
        k=sm(.6,1.5,t);o=text(o,'Möhnesee',820,840,'AM',40,IV,k,'m');o=text(o,'Staumauer',1690,600,'AM',38,IV,k,'m');return o
    return f
def _valley():                                                   # the way the water took, following the real terrain
    m=MP['moehne'];d=cv2.resize(dem(m),(960,540),interpolation=cv2.INTER_AREA);d=cv2.GaussianBlur(d,(0,0),.8);S=[m.p(8.0590,51.4893),m.p(7.962,51.452),m.p(7.868,51.494),m.p(7.785,51.480)];S=[(int(x/4),int(y/4)) for x,y in S];out=[]
    for a,b in zip(S[:-1],S[1:]):
        b=(min(959,max(0,b[0])),min(539,max(0,b[1])));D={a:0};pv={};q=[(0,a)]
        while q:
            c,u=heapq.heappop(q)
            if u==b: break
            if c>D[u]: continue
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dx,u[1]+dy)
                if 0<=v[0]<960 and 0<=v[1]<540:
                    k=c+math.hypot(dx,dy)*(1+max(0,d[v[1],v[0]]-128)**1.25*.05)
                    if k<D.get(v,1e18): D[v]=k;pv[v]=u;heapq.heappush(q,(k,v))
        p=[b]
        while p[-1]!=a: p.append(pv[p[-1]])
        out+=p[::-1]
    p=np.array(out,f4)*4;k=np.hanning(33)/np.hanning(33).sum();e=np.pad(p,((16,16),(0,0)),mode='edge');return np.stack([np.convolve(e[:,i],k,'valid') for i in(0,1)],1)
def flood(tn):
    def f(t,d):
        w=once('val',_valley);v=View('moehne',(8.02,51.480,1.18),(7.955,51.468,1.45),t/d);o=v.draw(.50,.40);o=o*C(.80,.95,1.18);u=sm(.5,d*.92,t)*.97;n=max(2,int(u*len(w)));q=[((x-v.cx)*v.z+960,(y-v.cy)*v.z+540) for x,y in w[:n]]
        def g(k):
            for j in range(0,n-1,3): z=min(1,(n-j)/60);cv2.line(k,tuple(int(c) for c in q[j]),tuple(int(c) for c in q[min(j+3,n-1)]),int(255*min(1,.35+.65*z)),int(10+20*z),cv2.LINE_AA)
        m=mask(g);o=o*(1-.4*soft(m,22))[:,:,None];r=.82+.36*noise(H,W,60,110,5);o=lay(o,cv2.GaussianBlur(m,(0,0),2),C(126,186,206)*1.,.94)+(soft(m,26)*46)[:,:,None]*C(.6,.9,1.);x,y=q[-1];o+=(np.exp(-((X-x)**2+(Y-y)**2)/(2*26**2))*120)[:,:,None]
        o=city(o,v,'Möhnetalsperre',8.0590,51.4893,sm(.2,1,t),4,-34,34);return city(o,v,'Neheim',7.962,51.452,sm(tn-1.2,tn-.3,t),24,40,34)
    return f
def zoomto(name,lo,la,sub=''):
    def f(t,d):
        u=sm(0,d*.9,t);v=View('ruhr',(7.25,51.50,1.02),(lo-.05,la-.02,2.1),u);o=v.draw(.75,.72);x,y=v.p(lo,la);o=dot(o,x,y,13,RD,sm(.6,1.4,t),(t*.5)%1 if t>1.4 else 0)
        for n,a,b,_ in CIT:
            if n in('Essen','Dortmund'): o=city(o,v,n,a,b,.8*sm(.1,.9,t),14,9,28,r=5,col=C(120,110,96))
        o=text(o,name,x+34,y+4,'AX',54,IV,sm(.9,1.8,t),shadow=.7);return text(o,sub,x+36,y+52,'AM',34,C(255,196,120),sm(1.3,2.2,t),shadow=.7) if sub else o
    return f
def guests(t1,t2):
    def f(t,d):
        v=View('south',(20.5,44.7,1.0),(20.5,45.0,1.05),t/d);o=v.draw(.95,.80);R=(7.1,51.47);L=[(bow(v,a,R,k),t1+s,2.0) for a,k,s in(((12.5,41.9),.10,0),((14.3,40.8),.14,.2),((15.6,38.1),.18,.4))]+[(bow(v,a,R,k),t2+s,2.4) for a,k,s in(((29,41),.14,0),((32.8,39.9),.17,.2),((37,37.2),.20,.4))]
        o=ways(o,L,t);o=city(o,v,'Ruhrgebiet',*R,sm(.1,.9,t),0,-30,36,'m',11);x,y=v.p(13.2,42.6);o=text(o,'Italien',x+30,y,'AX',44,IV,sm(t1-.2,t1+.6,t));x,y=v.p(33.5,38.8);return text(o,'Türkei',x,y+70,'AX',44,IV,sm(t2-.2,t2+.6,t),'m')
    return f
def lampsout(t1,t2):                                             # miners' lamps go out: 505 000 in 1960, 242 000 in 1970
    R=np.random.default_rng(6);G=[(250+c*78+ (r%2)*39,200+r*92) for r in range(6) for c in range(17)][:101];rk=R.permutation(101)
    def f(t,d):
        o=bgcol((24,28,36),.45);a=np.zeros((H,W),f4);b=np.zeros((H,W),f4);g=sm(t1+.3,t2+1.0,t)*53*1.06
        for i,(x,y) in enumerate(G):
            on=1-min(1,max(0,g-rk[i]));e=min(1,max(0,t*2.2-.2-(i%17)*.06));fl=1+.10*np.sin(t*7+i*2.1)*np.sin(t*3.3+i)
            cv2.rectangle(b,(int(x-13),int(y-20)),(int(x+13),int(y+24)),float(.55*e),2,cv2.LINE_AA);cv2.line(b,(int(x-9),int(y-28)),(int(x+9),int(y-28)),float(.55*e),3,cv2.LINE_AA)
            if on*e>.01: cv2.ellipse(a,(int(x*8),int((y+4)*8)),(int(5.5*8),int(11*8)),0,0,360,float(on*e*fl),-1,cv2.LINE_AA,3)
        o=lay(o,b.clip(0,1),C(150,142,128),.8);o=o+(soft(a,32)*330+soft(a,10)*120)[:,:,None]*C(1.,.62,.26);o=lay(o,a.clip(0,1),C(255,232,184))
        for m_,s,a0,a1 in(('505.000 Beschäftigte','1960',.4,t2-1.1),('242.000 Beschäftigte','1970',t2-.5,99)): k=sm(a0,a0+.9,t)*(1-sm(a1,a1+.6,t));o=text(o,m_,212,900,'AX',62,IV,k);o=text(o,s,214,834,'AM',38,C(255,196,120),k)
        return text(o,'im westdeutschen Steinkohlenbergbau',214,956,'AM',34,C(214,206,192),sm(.7,1.6,t))
    return f
def shanghai():
    WP=[(7.46,51.51),(4.0,52.0),(1.6,51.0),(-3.5,49.2),(-7.6,45.5),(-10.2,39),(-8.8,36.2),(-5.6,35.95),(1.5,37.4),(9.5,37.9),(12,36.6),(20,35),(29,32.8),(32.4,31.4),(32.6,29.8),(35,26.5),(39.5,19),(43.2,12.7),(48,12),(56,12.5),(68,9.5),(80,5.6),(92,5.9),(97.5,5),(101.5,2.6),(104,1.3),(107,5),(111,11),(114.5,18),(118.5,23),(122.2,28.5),(122.4,31),(120.6,31.9)]
    def f(t,d):
        v=View('asia',(62,28,1.0),(64,27,1.05),t/d);o=v.draw(.85,.74);q=np.array([v.p(*p) for p in WP],f4);s=np.linspace(0,len(q)-1,360);i=np.minimum(s.astype(int),len(q)-2);fr=s-i;g=lambda k:q[np.clip(k,0,len(q)-1)];p=.5*((2*g(i))+(-g(i-1)+g(i+1))*fr[:,None]+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*(fr**2)[:,None]+(-g(i-1)+3*g(i)-3*g(i+1)+g(i+2))*(fr**3)[:,None])
        o=ways(o,[(list(map(tuple,p)),.4,d-1.6)],t);o=city(o,v,'Dortmund',7.46,51.51,sm(.1,.8,t),16,-20,36);return city(o,v,'bei Shanghai',120.6,31.9,sm(d-2.4,d-1.6,t),-22,10,36,'r')
    return f
def lampflame():
    def f(t,d):
        i=once('lamp',lambda:cv2.imread('../t/u3.png'));z=mix(.98,.62,sm(-.1*d,1.05*d,t));q=4032*z/W;cx,cy=708*3,mix(1180,1300,t/d);o=cv2.warpAffine(i,np.float32([[1/q,0,960-cx/q],[0,1/q,540-cy/q]]),(W,H),flags=1).astype(f4);n=.5*np.sin(t*9.1)+.3*np.sin(t*14.7+1)+.35*np.sin(t*4.3);r=np.hypot((X-960),(Y-560)*.9);o=o*(1+.07*n)+(np.exp(-r/260)*(26+20*n))[:,:,None]*C(1,.6,.2);return grade(o,.95)
    return f
