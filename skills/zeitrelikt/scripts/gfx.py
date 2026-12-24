"""Animated maps and number scenes, all in the house look. Each function returns f(t, d) -> frame."""
from eng import *
import heapq
def bgcol(c,v=.45): return np.array(C(*c),f4)[None,None]*(1.12-v*np.hypot((X-960)/1300,(Y-500)/820))[:,:,None]
def noise(h,w,gy,gx,s): r=np.random.default_rng(s);return cv2.resize(r.random((gy,gx)).astype(f4),(w,h),interpolation=cv2.INTER_CUBIC)
_S={}
def once(k,f):
    if k not in _S: _S[k]=f()
    return _S[k]
AMB=C(255,196,120)
def head(o,t,main,sub='',t0=.8,t1=99,size=56):                   # headline of a map or number, lower left
    k=sm(t0,t0+1.1,t)*(1-sm(t1,t1+.7,t));o=corner(o,k);o=text(o,main,112,930 if sub else 960,'AX',size,IV,k);return text(o,sub,114,985,'AM',40,AMB,k) if sub else o
def _places(o,v,L,t):                                            # (name, lon, lat, second it appears [, dx, dy, align])
    for p in L: n,lo,la,s=p[:4];dx,dy,al=(list(p[4:])+[18,10,'l'][len(p)-4:])[:3];o=city(o,v,n,lo,la,sm(s,s+.8,t),dx,dy,34,al)
    return o
def route_map(m,c0,c1,ways_,places=(),h=None,sat=.92,gain=.80,col=AMB,w=5):
    """ways_ = [((lon,lat),(lon,lat),start,duration,bow)] : movement of people, goods, armies. c0,c1 = (lon,lat,zoom) of the camera"""
    def f(t,d): v=View(m,c0,c1,t/d);o=ways(v.draw(sat,gain),[(bow(v,a,b,k),s,u) for a,b,s,u,k in ways_],t,col,w);o=_places(o,v,places,t);return head(o,t,*h) if h else o
    return f
def sea_map(m,c0,c1,points,places=(),h=None,sat=.85,gain=.76):   # one long way through many points (ship, march, river journey)
    def f(t,d):
        v=View(m,c0,c1,t/d);q=np.array([v.p(*p) for p in points],f4);s=np.linspace(0,len(q)-1,360);i=np.minimum(s.astype(int),len(q)-2);r=(s-i)[:,None];g=lambda k:q[np.clip(k,0,len(q)-1)];p=.5*(2*g(i)+(g(i+1)-g(i-1))*r+(2*g(i-1)-5*g(i)+4*g(i+1)-g(i+2))*r**2+(3*g(i)-g(i-1)-3*g(i+1)+g(i+2))*r**3)
        o=ways(v.draw(sat,gain),[(list(map(tuple,p)),.4,max(1,d-1.6))],t);o=_places(o,v,places,t);return head(o,t,*h) if h else o
    return f
def area_map(m,c0,c1,areas,places=(),h=None,sat=.8,gain=.82):    # areas = [(rings, (r,g,b), start)] ; rings from borders(year,name) or your own [(lon,lat),...]
    def f(t,d):
        v=View(m,c0,c1,t/d);o=v.draw(sat,gain)
        for r,c,s in areas: o=area(o,v,r,C(*c),sm(s,s+1.6,t)*.62)
        o=_places(o,v,places,t);return head(o,t,*h) if h else o
    return f
def pin_map(m,c0,name,lon,lat,sub='',zoom=2.1,near=()):          # fly towards one place
    def f(t,d):
        v=View(m,c0,(lon,lat,zoom),sm(0,d*.9,t));o=v.draw(.75,.74);x,y=v.p(lon,lat);o=dot(o,x,y,13,RD,sm(.6,1.4,t),(t*.5)%1 if t>1.4 else 0);o=_places(o,v,near,t);o=text(o,name,x+34,y+4,'AX',54,IV,sm(.9,1.8,t),shadow=.7);return text(o,sub,x+36,y+52,'AM',34,AMB,sm(1.3,2.2,t),shadow=.7) if sub else o
    return f
def lights_map(m,c0,c1,towns,t1,t2,first,last,start=.09):        # population growth: settlements as lights at dusk. towns=[(lon,lat,weight)], first/last=(big,small)
    r=np.random.default_rng(12);P_=[(lo+(R:=abs(r.normal())*.075*s**.5)*np.cos(a:=r.random()*6.28)*1.5,la+R*np.sin(a)*.8,r.random()**.7,r.uniform(.6,1.5)) for lo,la,s in towns for _ in range(int(190*s))]
    def f(t,d):
        v=View(m,c0,c1,t/d);nt=sm(0,2.2,t);o=v.draw(mix(1,.55,nt),mix(1,.34,nt));o=o*(1-nt*.25)+o*C(.80,.95,1.25)*nt*.25;g=start+(1-start)*sm(t1,t2,t);a=np.zeros((H,W),f4)
        for lo,la,b,s in P_:
            k=min(1,max(0,(g-b)*7));x,y=v.p(lo,la)
            if k>0 and 3<x<W-4 and 3<y<H-4: cv2.circle(a,(int(x*8),int(y*8)),int((1.5+1.4*s)*8),float(k),-1,cv2.LINE_AA,3)
        o=o+(soft(a,30)*470+soft(a,9)*190)[:,:,None]*C(1.,.66,.30)+a[:,:,None]*C(255,226,170);o*=(1-.55*ss(640,1000,Y))[:,:,None]
        for (b,s),x,y in((first,.9,t1+.2),(last,t2-.6,99)): o=text(o,b,112,940,'AX',72,IV,(k:=sm(x,x+1,t)*(1-sm(y,y+.7,t))),shadow=.6);o=text(o,s,114,862,'AM',40,AMB,k,shadow=.6)
        return o
    return f
def people(n,big,small,cols=50,base=(30,34,40)):                 # n dots, each a stated number of human beings. For victims: no colour, no drama
    rows=-(-n//cols);st=min(28.4*50/cols,620/rows);G=[(260+(i%cols)*st,190+(i//cols)*st) for i in range(n)];o_=np.random.default_rng(3).permutation(n)
    def f(t,d):
        a=np.zeros((H,W),f4);k=sm(0,2.6,t)*(n*1.08)
        for i,(x,y) in enumerate(G):
            b=min(1,max(0,(k-o_[i])/(n*.07)))
            if b>0: cv2.circle(a,(int(x*8),int(y*8)),int(st*.22*8),float(b),-1,cv2.LINE_AA,3)
        o=bgcol(base,.5)+(soft(a,10)*34)[:,:,None]*C(1,.9,.74);o=lay(o,a,C(226,218,204),.92);q=sm(1.3,2.3,t);o=text(o,big,260,870,'AX',52,IV,q);return text(o,small,262,926,'AM',34,C(214,206,192),q)
    return f
def dim_out(n,left,t1,t2,first,last,note='',base=(24,28,36)):    # n lamps, only `left` stay lit: decline, closures, losses
    c=17;G=[(250+(i%c)*78+((i//c)%2)*39,200+(i//c)*92) for i in range(n)];rk=np.random.default_rng(6).permutation(n)
    def f(t,d):
        o=bgcol(base,.45);a=np.zeros((H,W),f4);b=np.zeros((H,W),f4);g=sm(t1,t2,t)*(n-left)
        for i,(x,y) in enumerate(G):
            on=1-min(1,max(0,g-rk[i]));e=min(1,max(0,t*2.2-.2-(i%c)*.06));fl=1+.10*np.sin(t*7+i*2.1)*np.sin(t*3.3+i);cv2.rectangle(b,(int(x-13),int(y-20)),(int(x+13),int(y+24)),float(.55*e),2,cv2.LINE_AA);cv2.line(b,(int(x-9),int(y-28)),(int(x+9),int(y-28)),float(.55*e),3,cv2.LINE_AA)
            if on*e>.01: cv2.ellipse(a,(int(x*8),int((y+4)*8)),(int(5.5*8),int(11*8)),0,0,360,float(on*e*fl),-1,cv2.LINE_AA,3)
        o=lay(o,b.clip(0,1),C(150,142,128),.8);o=o+(soft(a,32)*330+soft(a,10)*120)[:,:,None]*C(1.,.62,.26);o=lay(o,a.clip(0,1),C(255,232,184))
        for (m_,s),x,y in((first,.4,t2-1.4),(last,t2-.8,99)): k=sm(x,x+.9,t)*(1-sm(y,y+.6,t));o=text(o,m_,212,900,'AX',62,IV,k);o=text(o,s,214,834,'AM',38,AMB,k)
        return text(o,note,214,956,'AM',34,C(214,206,192),sm(.7,1.6,t)) if note else o
    return f
def numbers(rows,note='',base=(44,58,66)):                       # rows=[(big, small, from, to)] : one figure at a time on a calm ground
    def f(t,d):
        o=bgcol(base,.55)
        for b,s,x,y in rows: k=sm(x,x+.9,t)*(1-sm(y,y+.6,t));o=text(o,s,960,440,'AM',44,AMB,k,'m',shadow=0);o=text(o,b,960,560,'AX',104 if len(b)<16 else 78,IV,k,'m',shadow=0)
        return text(o,note,960,650,'AM',38,C(222,214,198),sm(.6,1.6,t),'m',shadow=0) if note else o
    return f
def valley(m,points,floor,k=1.25):                               # the way water or an army takes through real terrain: cheapest path along low ground
    M=MP[m];d=cv2.GaussianBlur(cv2.resize(dem(M),(960,540),interpolation=cv2.INTER_AREA),(0,0),.8);S_=[tuple(int(min(q,max(0,c/4))) for c,q in zip(M.p(*p),(959,539))) for p in points];out=[]
    for a,b in zip(S_[:-1],S_[1:]):
        D={a:0};pv={};q=[(0,a)]
        while q:
            c,u=heapq.heappop(q)
            if u==b: break
            if c>D[u]: continue
            for dx,dy in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dx,u[1]+dy)
                if 0<=v[0]<960 and 0<=v[1]<540:
                    e=c+math.hypot(dx,dy)*(1+max(0,d[v[1],v[0]]-floor)**k*.05)
                    if e<D.get(v,1e18): D[v]=e;pv[v]=u;heapq.heappush(q,(e,v))
        p=[b]
        while p[-1]!=a: p.append(pv[p[-1]])
        out+=p[::-1]
    p=np.array(out,f4)*4;w=np.hanning(33)/np.hanning(33).sum();e=np.pad(p,((16,16),(0,0)),mode='edge');return np.stack([np.convolve(e[:,i],w,'valid') for i in(0,1)],1)
def flow_map(m,c0,c1,points,floor,places=(),h=None,col=(126,186,206)):
    def f(t,d):
        w=once(('v',m,str(points)),lambda:valley(m,points,floor));v=View(m,c0,c1,t/d);o=v.draw(.50,.42)*C(.80,.95,1.18);n=max(2,int(sm(.5,d*.92,t)*.99*len(w)));q=[((x-v.cx)*v.z+960,(y-v.cy)*v.z+540) for x,y in w[:n]];a=mask(lambda k:[cv2.line(k,tuple(int(c) for c in q[j]),tuple(int(c) for c in q[min(j+3,n-1)]),int(255*min(1,.35+.65*min(1,(n-j)/60))),int(10+20*min(1,(n-j)/60)),cv2.LINE_AA) for j in range(0,n-1,3)])
        o=o*(1-.4*soft(a,22))[:,:,None];o=lay(o,cv2.GaussianBlur(a,(0,0),2),C(*col),.94)+(soft(a,26)*46)[:,:,None]*C(.6,.9,1.);x,y=q[-1];o+=(np.exp(-((X-x)**2+(Y-y)**2)/(2*26**2))*120)[:,:,None];o=_places(o,v,places,t);return head(o,t,*h) if h else o
    return f
def fade_out(pic,start=.2,tail=1.2,to=.07):                      # any picture slowly going dark (an ending, a fire dying)
    def f(t,d): return pic(t,d)*(1-(1-to)*sm(start,d-tail,t))
    return f
def shake(pic,at):                                               # one heavy blow at second `at`, then darkness; use at most once per film
    def f(t,d):
        o=pic(t,d)
        if t>at: u=t-at;a=30*math.exp(-u*1.15);o=cv2.warpAffine(o,np.float32([[1.03,0,-29+a*math.sin(u*47)],[0,1.03,-16+a*.8*math.sin(u*39+1)]]),(W,H),borderMode=cv2.BORDER_REFLECT)*(1-.55*sm(0,1.6,u))+60*math.exp(-u*9)
        return o*(1-sm(d-1.5,d-.1,t))
    return f
def end_title(pic,at):                                           # last shot: the picture goes black after second `at`, then the film's name
    def f(t,d): o=pic(t,d)*(1-sm(at+.6,at+2.6,t));a=sm(at+2.4,at+4.,t)*(1-sm(d-1.3,d-.2,t));o=text(o,TITLE.upper(),960,540,'AX',70,IV,a,'m',6,0);return text(o,SUB,960,606,'AM',36,C(214,206,192),a,'m',1,0)
    return f
