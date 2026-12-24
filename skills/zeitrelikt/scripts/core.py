"""Timeline, renderer, sound mix and delivery. A project's film.py does `from core import *`, lists shots with S(...) and ends with main()."""
import wave,shutil
from eng import *
from concurrent.futures import ThreadPoolExecutor
norm=lambda s:re.sub(r'[^a-zäöüßçğışəñéèêàâáóíúôûîï0-9]','',s.lower())
def adur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
class Part:                                                     # knows at which second of its recording any words of the script are spoken
    def __init__(s,i):
        s.i=i;s.txt=(PRJ/f'text/S{i}.txt').read_text();s.file=media_voice(i);s.d=adur(s.file);w=json.loads((CACHE/f'words/S{i}.json').read_text());b='';tb=[]
        for x,p,e in w:
            for k,c in enumerate(norm(x)): b+=c;tb.append(p+(e-p)*k/max(len(norm(x)),1))
        a=norm(s.txt);s.x=[];s.y=[]
        for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
            if m.size>=4: s.x+=range(m.a,m.a+m.size);s.y+=tb[m.b:m.b+m.size]
    def t(s,q,after=''):
        j=s.txt.find(q,s.txt.find(after) if after else 0)
        if j<0: raise SystemExit(f'S{s.i}: words not found in the text: {q!r}')
        return float(np.interp(len(norm(s.txt[:j])),s.x,s.y))
def media_voice(i):
    for e in('mp3','wav','m4a'):
        f=PRJ/f'voice/S{i}.{e}'
        if f.exists(): return str(f)
    raise SystemExit(f'voice/S{i}.mp3 is missing')
PT={};SEG={};GAP=1.7;LEAD=1.1;START=2.0;TAIL=6.5                  # seconds: pause between parts, picture before voice, first words, after the last word
_S=[];SH=[];EV=[];MUSIC=[];HOOK=[];END=0   # HOOK: functions run once the clock is known, e.g. lambda: EV.append(('boom',tm(9,'eine Explosion'),.34))
def S(part,cue,pic,over=None,tr=.7,amb=None,after='',at=None):
    """one shot. cue = words (from text/S<part>.txt) at which it begins. pic = f(t,d)->frame, or dyn(lambda R: f) when it needs spoken times.
    over = f(o,t,d) drawn on top. tr = dissolve seconds (0 = cut) or (transition_function, seconds). amb = (kind, gain). at = fixed film second instead of a cue."""
    _S.append((part,cue,pic,over,tr,amb,after,at))
class dyn:
    def __init__(s,f): s.f=f
def split_voice(part,*seg): SEG[part]=list(seg)                  # (from, to, film_second) pieces of one recording, to open pauses inside a part
def layout():
    global END
    ids=sorted({s[0] for s in _S});e=None
    for i in ids: PT.setdefault(i,Part(i))
    for i in ids:
        if i not in SEG: SEG[i]=[(0,PT[i].d,START if e is None else e+GAP)]
        a,b,o=SEG[i][-1];e=o+b-a
    END=e+TAIL;seen=set()
    for p,c,f,x,tr,amb,af,at in _S:
        d=tr[1] if isinstance(tr,tuple) else tr
        if at is not None: st=at
        elif p not in seen: st=0. if not SH else SEG[p][0][2]-LEAD
        else: st=tm(p,c,af)-(.12 if d else 0)-d*.45
        seen.add(p);g=f.f((lambda st:lambda c,a='',part=p:tm(part,c,a)-st)(st)) if isinstance(f,dyn) else f;SH.append([st,g,x,tr,p,c,amb])
    for i,s in enumerate(SH):
        n=SH[i+1] if i+1<len(SH) else None;s.append((n[0]+(n[3][1] if isinstance(n[3],tuple) else n[3]) if n else END)-s[0])
        if sys.argv[1:2]!=['list']: continue
        if s[-1]<1.2: print(f'! very short shot S{s[4]} {s[5]!r}: {s[-1]:.1f}s')
        if s[-1]>13: print(f'! long shot S{s[4]} {s[5]!r}: {s[-1]:.1f}s')
    [h() for h in HOOK]
def tm(p,c,after=''):                                            # film second at which words are spoken
    t=PT[p].t(c,after)
    for a,b,o in SEG[p]:
        if t<b: return o+max(0,t-a)
    return SEG[p][-1][2]+t-SEG[p][-1][0]
def one(i,t): st,f,x,*_,d=SH[i];u=max(0.,t-st);o=f(u,d);return x(o,u,d) if x else o
def frame(n):
    t=n/FPS;i=max([j for j in range(len(SH)) if SH[j][0]<=t] or [0]);o=one(i,t);st,tr=SH[i][0],SH[i][3];fn,d=tr if isinstance(tr,tuple) else (None,tr)
    if i and d and t<st+d:
        a=one(i-1,t);u=(t-st)/d
        if fn: o=fn(np.clip(a,0,255).astype(f4),np.clip(o,0,255).astype(f4),float(u),t)
        else: u=float(ss(0,1,u));o=a*(1-u)+o*u
    o=o.astype(f4)*VIG+GR[n%7];ex=np.clip(o.max(2)-238,0,300);o+=(ex*.3)[:,:,None];return (o*sm(-.2,1.0,t)*(1-sm(END-1.,END-.05,t))).clip(0,255).astype('u1')
def enc(out): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-threads','1',out],stdin=subprocess.PIPE)
CH=285
def sheet(files,out,cols=4,w=640):
    I=[]
    for f,l in files: x=cv2.resize(cv2.imread(str(f)),(w,w*9//16),interpolation=cv2.INTER_AREA);cv2.putText(x,l,(6,22),0,.6,(0,255,255),2);I.append(x)
    while len(I)%cols: I.append(I[0]*0)
    cv2.imwrite(str(out),np.vstack([np.hstack(I[k:k+cols]) for k in range(0,len(I),cols)]))
# ---------- sound: the voice, plus very quiet room tone per shot. No music unless MUSIC is filled.
F=48000
def mix(report=True):
    from scipy.signal import butter,sosfilt
    N=int(END*F);r=np.random.default_rng(5);t=np.arange(N)/F;V=np.zeros(N,'f4');A=np.zeros((N,2),'f4');ref=None
    fl=lambda x,k,f:sosfilt(butter(2,f,k,fs=F,output='sos'),x).astype('f4');nz=lambda n,k,f:fl(r.normal(size=n),k,f);q=lambda n:np.arange(n)/F;load=lambda f,ch:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac',str(ch),'-ar',str(F),'-f','f32le','-'],capture_output=True).stdout,'f4')
    for i in SEG:
        v=load(PT[i].file,1).copy();l=np.sqrt((v[np.abs(v)>.02]**2).mean());ref=ref or l;v*=ref/l
        for a,b,o in SEG[i]:
            x=v[int(a*F):int(b*F)].copy();k=int(.02*F);x[:k]*=np.linspace(0,1,k);x[-k:]*=np.linspace(1,0,k);j=int(o*F);x=x[:N-j];V[j:j+len(x)]+=x
    def chuff(n,rate): ph=(q(n)*rate)%1;return np.exp(-ph*5)*np.clip(ph/.10,0,1)**2                       # soft attack: a hard edge here is heard as a click
    KIND=dict(wind=lambda n,c:nz(n,'low',420)*(1+.35*np.sin(2*np.pi*.13*q(n)+c)),hall=lambda n,c:nz(n,'band',(90,380)),cave=lambda n,c:nz(n,'low',130)*(1+.3*np.sin(2*np.pi*.21*q(n)+c)),
      water=lambda n,c:nz(n,'band',(350,3800))*(1+.25*np.sin(2*np.pi*.5*q(n)+c)),flood=lambda n,c:nz(n,'low',750)*(1+.2*np.sin(2*np.pi*.7*q(n)+c)),fire=lambda n,c:nz(n,'low',320)*(1+.22*np.sin(2*np.pi*.37*q(n)+c)),
      train=lambda n,c:nz(n,'band',(180,1700))*chuff(n,3.3)+.35*nz(n,'low',110),machine=lambda n,c:nz(n,'band',(120,900))*(.5+.5*np.maximum(0,np.sin(2*np.pi*1.15*q(n)))**2)+.02*np.sin(2*np.pi*50*q(n)),
      planes=lambda n,c:(sum(np.sin(2*np.pi*f*q(n)+c)*.5 for f in(78,81.5,156,163))+1.2*nz(n,'low',240))*np.linspace(.25,1.5,n),sea=lambda n,c:nz(n,'low',900)*(1+.6*np.sin(2*np.pi*.11*q(n)+c)),desert=lambda n,c:nz(n,'band',(180,900))*(1+.5*np.sin(2*np.pi*.09*q(n)+c)))
    for st,f,x,tr,p,c,amb,d in SH:
        if not amb: continue
        i=int(st*F);n=min(int(d*F),N-i);e=np.ones(n,'f4');a,b=min(int(.6*F),n//2),min(int(.8*F),n//2);e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;e[-b:]=np.cos(np.linspace(0,np.pi/2,b))**2
        for ch in(0,1): y=KIND[amb[0]](n,ch);A[i:i+n,ch]+=(y/(y.std()+1e-9)*e*amb[1]).astype('f4')
    pk=20*np.log10(np.abs(A).max()+1e-9);print(f'ambience peak {pk:.1f} dB at {np.argmax(np.abs(A).max(1))/F:.1f}s',' <-- too loud, lower the gain of that shot' if pk>-15 else '(ok)')
    for k,at,g in EV:                                             # ('boom'|'pulse', film second, gain): deliberate accents only
        i=int(at*F);n=min(int((5 if k=='boom' else 1.2)*F),N-i);u=q(n)
        y=(np.sin(2*np.pi*(30*u+12*(1-np.exp(-u*6))))*np.exp(-u*.9)*.5+nz(n,'low',160)*np.exp(-u*1.1)*2.6)*(1-np.exp(-u*60)) if k=='boom' else np.sin(2*np.pi*(46*u+3*(1-np.exp(-u*18))))*np.exp(-u*5)*(1-np.exp(-u*160));A[i:i+n]+=(y*g)[:,None].astype('f4')
    e=np.sqrt(np.convolve(V[::48]**2,np.ones(200)/200,'same'));talk=np.clip(np.interp(t,np.arange(len(e))*48/F,e).astype('f4')/.05,0,1);o=np.stack([V*.9]*2,1)+A*(1.25-.5*talk)[:,None]
    sl=np.convolve(talk[::480],np.hanning(80)/40,'same');sl=np.interp(t,np.arange(len(sl))*480/F,sl).astype('f4')
    for f,a,b,g in MUSIC:                                         # (file, from, to, gain): ducks under the voice by itself
        x=load(str(PRJ/f),2).reshape(-1,2);i=int(a*F);n=min(len(x),int((b-a)*F),N-i);e=np.interp(q(n),[0,2,max(2.1,n/F-3),n/F],[0,1,1,0]);o[i:i+n]+=x[:n]*(e*g*(1-.62*np.clip(sl[i:i+n],0,1)))[:,None].astype('f4')
    o*=np.interp(t,[0,END-1.,END],[1,1,0])[:,None].astype('f4');o*=.90/max(.90,np.abs(o).max());w=wave.open(str(CACHE/'mix.wav'),'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(F);w.writeframes((o*32767).astype('<i2').tobytes());print('mix.wav',round(END,1),'s')
# ---------- commands
def main():
    layout();a=sys.argv[1:] or ['list'];c=a[0];me=os.path.abspath(sys.argv[0])
    if c=='list':
        for i,s in enumerate(SH): print(f'{i:3} {s[0]:7.2f} {s[-1]:5.2f}s S{s[4]} {s[5]}')
        print(f'length {END:.1f}s = {int(END//60)}:{int(END%60):02}')
    elif c=='stills':                                            # stills [first:last] [moment 0..1] : one frame per shot, then a contact sheet
        x,y=(map(int,a[1].split(':')) if len(a)>1 else (0,len(SH)));q=float(a[2]) if len(a)>2 else .62;y=min(y,len(SH));fs=[]
        if os.environ.get('ZR_W') is None and y-x>3:
            W_=min(4,os.cpu_count() or 2);J=[subprocess.Popen([sys.executable,me,'stills',f'{k}:{min(y,k+-(-(y-x)//W_))}',str(q)],env={**os.environ,'ZR_W':'1'}) for k in range(x,y,-(-(y-x)//W_))];[j.wait() for j in J]
        else:
            for i in range(x,y): cv2.imwrite(str(CACHE/f'stills/{i:03}.jpg'),cv2.resize(frame(int((SH[i][0]+SH[i][-1]*q)*FPS)),(960,540),interpolation=cv2.INTER_AREA))
        if os.environ.get('ZR_W') is None:
            for n,k in enumerate(range(x,y,28)): fs=[(CACHE/f'stills/{i:03}.jpg',str(i)) for i in range(k,min(y,k+28))];sheet(fs,CACHE/f'sheet{n}.png');print(CACHE/f'sheet{n}.png')
    elif c=='at':                                                # at 12.5 13 ... : exact film seconds
        fs=[]
        for v in a[1:]: f=CACHE/f'stills/t{float(v):07.2f}.jpg';cv2.imwrite(str(f),cv2.resize(frame(round(float(v)*FPS)),(960,540),interpolation=cv2.INTER_AREA));fs.append((f,v))
        sheet(fs,CACHE/'at.png',3);print(CACHE/'at.png')
    elif c=='chunk': p=enc(a[3]);[p.stdin.write(frame(i).tobytes()) for i in range(int(a[1]),min(int(a[2]),int(END*FPS)))];p.stdin.close();sys.exit(p.wait())
    elif c=='render':                                            # resumable. render [from_s to_s] re-renders only that stretch
        T=int(END*FPS);K=range(0,-(-T//CH))
        if len(a)>2: K=[k for k in K if k*CH<float(a[2])*FPS and (k+1)*CH>float(a[1])*FPS];[(CACHE/f'chunks/{k:03}.ok').unlink(missing_ok=True) for k in K]
        def go(k):
            f=CACHE/f'chunks/{k:03}.mp4';ok=f.with_suffix('.ok')
            if not ok.exists() and subprocess.run([sys.executable,me,'chunk',str(k*CH),str(min(T,(k+1)*CH)),str(f)]).returncode==0: ok.touch()
            print(f'{len(list((CACHE/"chunks").glob("*.ok")))}/{-(-T//CH)}',flush=True)
        with ThreadPoolExecutor(os.cpu_count() or 2) as e: list(e.map(go,K))
    elif c=='mix': mix()
    elif c=='check':                                             # one-frame jumps and black stretches in the finished picture
        join();C_=cv2.VideoCapture(str(CACHE/'v.mp4'));p=None;d=[];b=[]
        while True:
            ok,x=C_.read()
            if not ok: break
            x=cv2.GaussianBlur(cv2.resize(x,(320,180),interpolation=cv2.INTER_AREA),(0,0),1.2).astype(f4);d.append(0 if p is None else float(np.abs(x-p).mean()));b.append(float(x.mean()));p=x
        d=np.array(d);m=np.array([np.median(d[max(0,i-5):i+6]) for i in range(len(d))]);print('frames',len(d),'expected',int(END*FPS));print('jumps (hard cuts are normal):',[round(i/30,2) for i in np.where(d>2.5*m+1.8)[0]]);print('dark:',[round(i/30,1) for i in range(0,len(b),15) if b[i]<4])
    elif c=='deliver':                                           # deliver [max_MB] : no re-encoding of the picture; split only in the silence between parts
        lim=float(a[1]) if len(a)>1 else 380;join();v=CACHE/'v.mp4';O=PRJ/'out';O.mkdir(exist_ok=True);[f.unlink() for f in O.glob('film*.mp4')];mb=v.stat().st_size/1e6
        kf=[float(x) for x in subprocess.run(['ffprobe','-v','error','-select_streams','v','-skip_frame','nokey','-show_entries','frame=pts_time','-of','csv=p=0',str(v)],capture_output=True,text=True).stdout.replace(',','').split()]
        ids=list(SEG);G=[(SEG[i][-1][2]+SEG[i][-1][1]-SEG[i][-1][0],SEG[j][0][2]) for i,j in zip(ids,ids[1:])];cut=[k for x,y in G for k in kf if x+.05<k<y-.05];cuts=[];st=0.;pos=lambda t:mb*t/END
        while pos(END)-pos(st)>lim*.96:
            ok=[k for k in cut if k>st and pos(k)-pos(st)<lim*.93]
            if not ok: ok=[k for k in kf if k>st and pos(k)-pos(st)<lim*.93]
            st=ok[-1];cuts.append(st)
        B=[0.]+cuts+[END]
        for n,(x,y) in enumerate(zip(B,B[1:])):
            f=O/('film.mp4' if not cuts else f'film-{n+1}.mp4');nf=round((y-x)*FPS) if y<END else 10**7
            subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(x+.006 if x else 0),'-i',str(v),'-ss',str(x),'-i',str(CACHE/'mix.wav'),'-map','0:v','-map','1:a','-c:v','copy','-frames:v',str(nf),'-c:a','aac','-b:a','320k','-t',str(y-x),'-movflags','+faststart',str(f)],check=True);print(f,f'{f.stat().st_size/1048576:.0f} MiB  {x:.1f}-{y:.1f}s')
    else: print('list | stills [a:b] [0..1] | at s s s | render [from to] | mix | check | deliver [MB]')
def join():
    v=CACHE/'v.mp4';c=sorted((CACHE/'chunks').glob('[0-9]*.mp4'));n=-(-int(END*FPS)//CH);assert len(list((CACHE/'chunks').glob('*.ok')))>=n,'render first'
    c=c[:n]
    if v.exists() and v.stat().st_mtime>max(x.stat().st_mtime for x in c): return
    (CACHE/'all.txt').write_text(''.join(f"file '{x}'\n" for x in c));subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-f','concat','-safe','0','-i',str(CACHE/'all.txt'),'-c','copy',str(v)],check=True)
