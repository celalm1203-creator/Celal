"""Shaded-relief maps from real elevation data (AWS terrain tiles + Natural Earth)."""
import cv2,numpy as np,subprocess,json,os,sys,math
from zr_paths import HOME,CACHE
from concurrent.futures import ThreadPoolExecutor
(HOME/'tiles').mkdir(parents=True,exist_ok=True);f4=np.float32
mx=lambda lo:(lo+180)/360;my=lambda la:(1-math.log(math.tan(math.radians(la))+1/math.cos(math.radians(la)))/math.pi)/2
class Map:                                                      # window in web-mercator, W x H pixels
    def __init__(s,lon,lat,width,W=3840,H=2160): s.W,s.H=W,H;s.k=W/(width/360);s.x0=mx(lon)-W/2/s.k;s.y0=my(lat)-H/2/s.k
    def p(s,lo,la): return ((mx(lo)-s.x0)*s.k,(my(la)-s.y0)*s.k)
def tile(a):
    z,x,y=a;f=str(HOME/f'tiles/{z}_{x}_{y}.png')
    if not os.path.exists(f): subprocess.run(['curl','-s','-m','40','--retry','3','-o',f,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x%2**z}/{y}.png'])
    i=cv2.imread(f);return a,None if i is None else i.astype(f4)
def dem(m):
    z=min(13,max(2,math.ceil(math.log2(m.k/256))-0));n=2**z;xa,xb=int(math.floor(m.x0*n)),int(math.floor((m.x0+m.W/m.k)*n));ya,yb=max(0,int(m.y0*n)),min(n-1,int((m.y0+m.H/m.k)*n));T=[(z,x,y) for x in range(xa,xb+1) for y in range(ya,yb+1)]
    big=np.zeros(((yb-ya+1)*256,(xb-xa+1)*256),f4)
    with ThreadPoolExecutor(12) as e:
        for (_,x,y),i in e.map(tile,T):
            if i is not None: big[(y-ya)*256:(y-ya+1)*256,(x-xa)*256:(x-xa+1)*256]=i[:,:,2]*256+i[:,:,1]+i[:,:,0]/256-32768
    s=256*n/m.k;M=np.float32([[1/s,0,(xa/n-m.x0)*m.k],[0,1/s,(ya/n-m.y0)*m.k]]);print(z,len(T));return cv2.warpAffine(big,M,(m.W,m.H),flags=cv2.INTER_AREA if s>1 else cv2.INTER_CUBIC)
def shade(d,m,ex): 
    px=40075016/m.k*math.cos(math.radians(50))
    out=0
    for sg,w in((1.2,.5),(5,.3),(16,.2)):
        g=cv2.GaussianBlur(np.maximum(d,-5),(0,0),sg);gx=cv2.Sobel(g,cv2.CV_32F,1,0,scale=.125)/px*ex;gy=cv2.Sobel(g,cv2.CV_32F,0,1,scale=.125)/px*ex;n=np.sqrt(gx*gx+gy*gy+1);out=out+w*((gx*.55+gy*.62+.56)/n)
    return out
GJ={}
def gj(f): 
    if f not in GJ: GJ[f]=json.load(open(HOME/'geo'/f))
    return GJ[f]
def rings(g): return [g['coordinates'][0]] if g['type']=='Polygon' else [p[0] for p in g['coordinates']] if g['type']=='MultiPolygon' else [g['coordinates']] if g['type']=='LineString' else g['coordinates']
def poly(m,rs): 
    a=np.zeros((m.H,m.W),'u1')
    for r in rs:
        q=np.array([m.p(x,min(84,max(-80,y))) for x,y,*_ in r]);cv2.fillPoly(a,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return a
def lines(m,rs,w):
    a=np.zeros((m.H,m.W),'u1')
    for r in rs: q=np.array([m.p(x,min(84,max(-80,y))) for x,y,*_ in r]);cv2.polylines(a,[np.round(q*16).astype(np.int32)],False,255,w,cv2.LINE_AA,4)
    return a
PAL=[(0,(88,96,70)),(60,(108,112,80)),(200,(138,130,92)),(450,(158,138,100)),(900,(150,124,96)),(1800,(172,156,140)),(3200,(222,220,218))]
def mask_cs(m,d):
    a=np.zeros((m.H,m.W),f4);x0,y0=m.p(46.5,47.3);x1,y1=m.p(55.2,36.3);x0,x1,y0,y1=[int(v) for v in(max(0,x0),min(m.W,x1),max(0,y0),min(m.H,y1))]
    if x1>x0 and y1>y0: a[y0:y1,x0:x1]=cv2.GaussianBlur((d[y0:y1,x0:x1]<-26.5).astype(f4),(0,0),1.5)
    return a
def render(m,ex=9,rivers=((0,3),),name=None,sea=(38,62,76)):
    d=dem(m);cs=mask_cs(m,d);land=poly(m,[r for f in gj('land.json')['features'] for r in rings(f['geometry'])]).astype(f4)/255*(1-cs);h=shade(d,m,ex)
    c=np.stack([np.interp(d,[p[0] for p in PAL],[p[1][k] for p in PAL]) for k in range(3)],2).astype(f4);c=c*(np.clip(h/.56,.35,1.75)**1.05)[:,:,None]
    depth=np.interp(d,[-4000,-200,0],[.62,.86,1.12]).astype(f4);w=np.array(sea,f4)*depth[:,:,None];cst=cv2.GaussianBlur(land,(0,0),9);w=w*(1+.45*cst)[:,:,None];o=w*(1-land[:,:,None])+c*land[:,:,None]
    R=lines(m,[r for f in (gj('r.json')['features']+(gj('re.json')['features'] if m.k/360>70 else [])) if f['geometry'] and (m.k/360>70 or (f['properties'].get('scalerank') or 9)<=(4 if m.k/360<40 else 6)) for r in rings(f['geometry'])],rivers[0][1]).astype(f4)/255*.85;L=poly(m,[r for f in gj('lakes.json')['features'] for r in rings(f['geometry'])]).astype(f4)/255
    R=np.maximum(R,L)*land;o=o*(1-R[:,:,None])+np.array(sea,f4)*1.25*R[:,:,None];o=o[:,:,::-1];g=o.mean(2,keepdims=True);o=g+(o-g)*.92
    if name: cv2.imwrite(name,o.clip(0,255).astype('u1'))
    return o

MP={}
def defmap(name,lon,lat,width,exaggeration=None):              # width = degrees of longitude shown; the picture is rendered once and cached
    m=Map(lon,lat,width);MP[name]=m;f=CACHE/f'maps/{name}.png';key=CACHE/f'maps/{name}.key';k=f'{lon},{lat},{width},{exaggeration}'
    if not f.exists() or not key.exists() or key.read_text()!=k:
        ex=exaggeration or float(np.interp(math.log10(width),[-.4,.35,1.,1.35,1.75,2.2],[5.5,20,16,14,9,5]));render(m,ex,((0,4 if width<12 else 3),),str(f));key.write_text(k)
    return m
def borders(year,contains):                                     # historical state outline, e.g. borders(1880,'german'); see github.com/aourednik/historical-basemaps for the years
    f=HOME/f'geo/w{year}.json'
    if not f.exists(): subprocess.run(['curl','-s','-f','-o',str(f),f'https://raw.githubusercontent.com/aourednik/historical-basemaps/master/geojson/world_{year}.geojson'],check=True)
    r=[q for q in gj(f.name)['features'] if contains.lower() in str(q['properties'].get('NAME','')).lower()]
    if not r: print('names in that year:',sorted({str(q['properties'].get('NAME')) for q in gj(f.name)['features']}))
    return [x for q in r for x in rings(q['geometry'])]
