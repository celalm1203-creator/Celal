from gfx import *
N_=lambda s:re.sub(r'[^a-zäöüß0-9]','',s.lower())
class Part:                                                      # finds the second at which words are spoken
    def __init__(s,i):
        s.i=i;s.txt=open(f'/home/user/Celal/ruhrgebiet/teile/teil-{i:02}.txt').read();w=json.load(open(f'../a/w{i:02}.json'));s.d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'../a/z/CELAL1/S{i}.mp3'],capture_output=True,text=True).stdout);b='';tb=[]
        for x,p,e in w:
            for k,c in enumerate(N_(x)): b+=c;tb.append(p+(e-p)*k/max(len(N_(x)),1))
        a=N_(s.txt);s.x=[];s.y=[]
        for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
            if m.size>=4: s.x+=range(m.a,m.a+m.size);s.y+=tb[m.b:m.b+m.size]
    def t(s,q,after=''): j=s.txt.find(q,s.txt.find(after) if after else 0);assert j>=0,(s.i,q);return float(np.interp(len(N_(s.txt[:j])),s.x,s.y))
OL,TE,RU,SL,BR,GR_=(66,92,96),(72,70,44),(48,62,112),(84,72,60),(60,84,112),(74,78,64)   # board colours (B,G,R)
OL,TE,RU,SL,BR,GR_=[np.array(c)*.82 for c in(OL,TE,RU,SL,BR,GR_)]
E=[]                                                             # (part, cue, picture, extra, dissolve)
def S(p,cue,f,x=None,tr=.7,after=''): E.append((p,cue,f,x,tr,after))
K=lambda main,sub='',a=.9,b=5.2:(lambda o,t,d:cap(o,t,main,sub,a,min(b,d-.9)))
def TI(s,t1=4.6): return lambda o,t,d:title(o,t,s,.7,t1)
def both(*F): 
    def f(o,t,d):
        for g in F: o=g(o,t,d)
        return o
    return f
q=lambda p,c,a='':(lambda:PT[p].t(c,a))
def ember(t,d):
    u=sm(.2,d-1.2,t);return ph('S7_02',(.5,.56,.80),(.52,.52,.62),.04,sat=1-.6*u,con=1.12)(t,d)*(1-.93*u)
S(1,'Das ist der Preis',ph('S5_03',(.24,.55,.52),(.74,.55,.56),.03,tint=SEP),K('Krupp-Werke in Essen, um 1880'),0)
S(1,'Wie wurde',vd('S2_01',2,(.5,.5,.96),(.5,.52,.86),sat=.95,gain=1.12))
S(1,'das industrielle',ph('S4_01',(.48,.46,.96),(.55,.45,.80),.06,tint=SEP))
S(1,'Und warum',vd('S13_02',1.0,(.45,.5,.95),(.42,.5,.88),ramp=lambda t,d:(lambda u:d*(u-u**2.6/2.6)*1.0)(min(1,t/(d-.2)))))
S(2,'Um achtzehnhundert',vd('S2_01',12,(.5,.52,.98),(.5,.5,.86),gain=1.12),TI(['Der Schatz','unter den Feldern'],6.6),1.0)
S(2,'Nach Kohle',section(1),None,.9)
S(2,'Dann kommt',vd('S13_02',4.5,(.46,.5,.92),(.52,.48,.80)))
S(2,'Sie pumpt',section(2),None,.7)
S(2,'Und Europa',vd('S2_04',9,(.62,.50,.72),(.58,.50,.64),sat=.75))
S(2,'jeder Hochofen',ph('S2_05',(.5,.5,.98),(.45,.42,.72),.06,tint=SEP),None,.5)
S(2,'Was dann passiert','growth',None,.9)
S(3,'Aber woher',film('S3_01',26,(.035,.05,.965,.95),(44,58,66)),TI('Die Ankunft'),1.0)
S(3,'aus Posen','mig',None,.8)
S(3,'Sie steigen',film('S3_01',38,(.035,.05,.965,.95),(44,58,66)))
S(3,'und fahren',film('S9_02',3,(.02,.02,.98,.98),(38,46,54)),None,.5)
S(3,'Sie gründen',ph('S3_04',(.42,.5,.80),(.50,.52,.92),.05,tint=SEP),K('Polnische Bergleute, 1922','Wieliczka',.7,4.6))
S(3,'die man bis heute',bells(),None,.7)
S(3,'Das Ruhrgebiet wird nicht',ph('S3_05',(.5,.55,.98),(.47,.42,.76),.05,sat=0,tint=SEP),K('Bergarbeiterfamilie in Essen'))
S(4,'Essen,',ph('S4_01',(.30,.56,.62),(.36,.52,.80),.06,tint=SEP),both(TI('Der Erbe von Essen',4.0)),1.0)
S(4,'Er hinterlässt',vd('S4_02',3,(.46,.44,.62),(.50,.42,.52),sat=.7,gain=.86,con=1.12))
S(4,'Seine Witwe',ph('S4_03',(.45,.52,.86),(.34,.46,.58),.05,tint=SEP),K('Schmiede, Stich des 19. Jahrhunderts'))
S(4,'Jahrelang',vd('S4_04',2,(.32,.60,.55),(.33,.62,.48),sat=.72,gain=.95,con=1.1))
S(4,'ein Eisenbahnrad',ph('S4_05',(.42,.62,.80),(.56,.60,.62),.05,sat=.6))
S(4,'Und wenn bei',vd('S4_06',6,(.5,.5,.96),(.52,.52,.80),sat=.8))
S(4,'Krupps Reifen',rings3(),None,.8)
S(4,'Es ist bis',pr('S4_07',OL,.0,.84),lambda o,t,d:o,.8)
S(5,'Doch Krupp',ph('S5_01',(.5,.5,.98),(.46,.47,.74),.05,tint=SEP),TI('Kanonen und Paläste',4.0),1.0)
S(5,'Achtzehnhundertsiebzig',ph('S5_02',(.60,.62,.70),(.40,.62,.62),.05,gain=1.05),K('Deutsch-Französischer Krieg, 1870/71'))
S(5,'Ein Jahr später',empire(),None,.9)
S(5,'Als Alfred',ph('S5_03',(.72,.52,.50),(.30,.52,.52),.03,tint=SEP),K('Alfred Krupp stirbt 1887'))
S(5,'Er selbst',ph('S5_04',(.5,.52,.98),(.46,.50,.72),.05),K('Villa Hügel, Essen'))
S(5,'Seine Arbeiter',ph('S5_05',(.40,.5,.94),(.60,.48,.82),.06,tint=SEP),K('Kruppsche Arbeiterkolonie Kronenberg','um 1910'))
S(5,'Dafür verlangte',ph('S5_05',(.76,.50,.56),(.80,.50,.40),.05,tint=SEP,gain=.9))
S(5,'Und unter Tage',ph('S5_07',(.5,.55,.96),(.40,.56,.62),.05,tint=SEP,gain=.86))
S(5,'Hitze.',pr('S5_08',SL,0,.84,tint=SEP))
S(5,'Ein einziger',lampflame(),None,.9)
S(6,'Elfter Januar',ph('S6_01',(.5,.56,.98),(.52,.58,.74),.06,sat=0,tint=SEP),both(TI('Als das Geld starb',4.4),K('Französische Truppen in Essen, 1923','',5.4,8.4)),1.0)
S(6,'Deutschland ist','troops',None,.9)
S(6,'Die deutsche Regierung',ph('S6_02',(.62,.55,.76),(.52,.52,.96),.05,tint=SEP),K('Essen, 1923'))
S(6,'Aber wer bezahlt',ph('S6_03',(.5,.36,1.),(.58,.34,.86),.05,sat=0,tint=SEP),K('Gelddruck, um 1914'))
S(6,'Die Mark verliert',ph('S6_04',(.5,.5,.98),(.62,.40,.74),.05,sat=0,tint=SEP))
S(6,'Im Januar','bread',None,.9)
S(6,'Ersparnisse',ph('S6_04',(.42,.42,.52),(.36,.60,.44),.05,sat=0,tint=SEP,gain=.9),None,.9)
S(7,'Zehn Jahre',ph('S7_01',(.62,.6,.92),(.74,.66,.70),.05,gain=.86),TI('Die Waffenschmiede',5.0),1.0)
S(7,'Die Hochöfen',ph('S7_02',(.5,.44,1.),(.55,.52,.84),.05,con=1.12))
S(7,'Für Panzer',ph('S7_03',(.5,.55,.98),(.56,.62,.72),.06,sat=0,tint=SEP),K('Sturmgeschütze, deutsche Rüstungsproduktion','',.8,5))
S(7,'Doch als der Krieg',ph('S7_03',(.62,.80,.60),(.42,.78,.52),.05,sat=0,tint=SEP,gain=.8))
S(7,'Menschen, die','forced',None,1.0)
S(7,'Allein bei',people(),None,1.0)
S(7,'Viele hungern',ph('S7_07',(.5,.42,.92),(.44,.40,.74),.05,sat=.35,gain=.72),None,1.2)
S(8,'In der Nacht',bomber(),TI('Die Nacht der Flut',4.8),1.0)
S(8,'Sie werfen','bounce',None,.9)
S(8,'Die Mauer bricht',ph('S8_02',(.5,.47,.98),(.56,.46,.62),.04,sat=0,tint=SEP),K('Möhnetalsperre, Mai 1943','',.7,3.6),0)
S(8,'rast durch','flood',None,.9)
S(8,'Unter ihnen',ph('S8_04',(.5,.72,1.),(.52,.62,.92),.05,sat=0,tint=SEP,gain=.95),K('Zerstörung nach der Flutwelle','1943',.8,5))
S(8,'Zwei Jahre später',ph('S8_05',(.5,.62,.98),(.48,.46,.80),.05,sat=0,tint=SEP),K('Krupp-Werke in Essen, 1945','',.6,3.6))
S(8,'Alfried Krupp',pr('S8_06',BR,.0,.66,.80,tint=SEP,sat=0),K('Krupp-Prozess, Nürnberg 1948'))
S(8,'Das Urteil',ph('S8_07',(.52,.55,.95),(.60,.62,.76),.05,sat=.7,gain=.86))
S(8,'Wie viele',ph('S8_08',(.5,.5,.98),(.47,.42,.70),.05,gain=.95))
S(8,'Und sein Vermögen',ph('S5_04',(.34,.44,.46),(.44,.46,.60),.05),None,.9)
S(9,'Deutschland friert',pr('S9_01',SL,.0,.88,tint=SEP,sat=0),both(TI('Ein Winter ohne Kohle',4.8)),1.0)
S(9,'Also müssen',film('S9_02',10,(.02,.02,.98,.98),(38,46,54)))
S(9,'Bergkamen,',zoomto('Bergkamen',7.644,51.616,'20. Februar 1946'),None,.9)
S(9,'Auf der Zeche','grimberg',K('Zeche Grimberg in Bergkamen','',.8,3.4),.8)
S(9,'Vierhundertfünf',ph('S9_05',(.5,.16,.92),(.5,.80,.92),.0,sat=.7,gain=.86),K('Gedenkstätte Bergkamen','Die Namen der Toten',1.6,6.2),1.4)
S(9,'Und trotzdem',ph('S9_06',(.5,.62,.96),(.5,.58,.62),.10,gain=.95),None,1.2)
S(10,'In den fünfziger',ph('S12_02',(.5,.58,.90),(.40,.52,.66),.05,gain=1.12),TI('Das Wunder',4.4),1.0)
S(10,'Der Bergmann',ph('S10_02',(.60,.45,.80),(.50,.44,.98),.05,sat=0,tint=SEP),K('Bergmann in Essen nach der Schicht'))
S(10,'Weil die','guests',None,.9)
S(10,'Wieder steigen',ph('S10_03',(.5,.55,.98),(.44,.56,.72),.05,sat=0,tint=SEP),K('Italienische „Gastarbeiter“ am Bahnhof','Freiburg'))
S(10,'Der Himmel',ph('S10_04',(.56,.52,.92),(.62,.60,.68),.05,sat=.75,gain=.95))
S(10,'Aber das stört',ph('S13_15',(.40,.5,.80),(.62,.48,.70),.05,tint=SEP),None,.8)
S(10,'Niemand ahnt',ph('S10_06',(.5,.5,.96),(.52,.46,.72),.04),None,.9)
S(11,'Neunzehnhundertachtundfünfzig',ph('S11_01',(.5,.52,.98),(.44,.50,.78),.06,sat=0,tint=SEP),TI('Der Absturz',4.0),1.0)
S(11,'Auf den Halden',ph('S11_02',(.60,.36,.78),(.68,.40,.60),.05,sat=.75))
S(11,'Kohle aus',ph('S11_03',(.36,.52,.80),(.56,.52,.86),.05),None,.7)
S(11,'Eine Zeche','lamps',None,1.0)
S(11,'Dann trifft',ph('S7_02',(.5,.62,.9),(.5,.56,.7),.05,con=1.12),None,.6)
S(11,'Duisburg-Rheinhausen',ph('S11_05',(.5,.5,.98),(.52,.44,.74),.05,sat=0,tint=SEP),K('Krupp-Hüttenwerk Rheinhausen, 1976'))
S(11,'Sie besetzen',ph('S11_06',(.60,.58,.92),(.70,.62,.68),.06,sat=0,tint=SEP),K('Fackelzug der IG Metall, Kiel','',.6,4))
S(11,'Hundertsechzig',ph('S11_07',(.5,.5,.98),(.42,.44,.78),.05,sat=.9),K('Brücke der Solidarität, Duisburg'),.8)
S(11,'Doch das Werk',ember,None,.9)
S(12,'Und in Dortmund',ph('S12_01',(.5,.34,1.),(.5,.58,.94),.06,gain=1.15),TI(['Ein Stahlwerk','geht auf Reisen'],3.6),1.0)
S(12,'Nach der Jahrtausendwende',ph('S12_02',(.46,.62,.52),(.44,.56,.40),.04,gain=1.12),K('Stahlwerk Phoenix-Ost, Dortmund','im Jahr 2000',.6,4))
S(12,'verpacken es',shanghai(),None,.9)
S(12,'Und was macht',vd('S12_03',3,(.5,.6,.96),(.5,.62,.90),sat=.75))
S(12,'Es lässt',vd('S12_04',2,(.5,.5,1.),(.5,.5,.94)),K('Phoenix-See, Dortmund'),.9)
S(13,'Bottrop,',ph('S13_01',(.5,.5,.96),(.56,.50,.66),.05),both(TI('Schicht im Schacht',4.2),K('Prosper-Haniel, Bottrop','',5.0,7.6)),1.0)
S(13,'fährt ein',vd('S13_02',6.5,(.46,.5,.94),(.50,.48,.80)))
S(13,'Und sie bringen',ph('S13_03',(.5,.5,.9),(.47,.55,.55),.06),None,.7)
S(13,'Der Reviersteiger',ph('S13_04',(.45,.26,1.),(.42,.20,.78),.05),K('Bottrop, 2018'))
S(13,'Dann ist es',ph('S13_05',(.52,.40,1.),(.58,.36,.74),.06),None,.9)
S(13,'Sie hat Städte',ph('S13_06',(.5,.55,.98),(.44,.55,.78),.05,sat=0,tint=SEP),K('Siedlung Altenhof, Essen','vor 1903',.6,4))
S(13,'Und jetzt passt',ph('S13_07',(.5,.5,.96),(.45,.55,.66),.05),None,.8)
S(13,'Und heute',ph('S13_08',(.44,.42,.62),(.46,.46,.92),.05),K('Zeche Zollverein, Essen'),.9)
S(13,'In alten',ph('S13_09',(.5,.5,.98),(.52,.52,.70),.05,gain=1.05),K('Jahrhunderthalle, Bochum','',.7,4))
S(13,'Wo früher',ph('S1_06',(.42,.42,.66),(.52,.48,.92),.05),None,.7)
S(13,'Aber das ist',ph('S13_11',(.42,.62,.80),(.52,.60,.98),.05,sat=.42,gain=.80),None,.9)
S(13,'Die Arbeit ging',ph('S13_12',(.52,.5,.96),(.58,.46,.70),.05,sat=.8,gain=.9))
S(13,'Und tief unter',ph('S13_13',(.5,.5,.96),(.55,.58,.62),.05,gain=.92),None,.9)
S(13,'arbeitet noch',vd('S1_01',9,(.46,.62,.74),(.46,.64,.64),sat=.35,gain=.92,con=1.1),None,.9)
S(13,'Sie fördert Wasser',ph('S13_14',(.5,.5,.96),(.58,.54,.82),.04,sat=.85),lambda o,t,d:corner(o,0) if t<1.2 else text(corner(o,sm(1.2,2.2,t)*(1-sm(d-1.6,d-.7,t))),'70 Millionen Kubikmeter im Jahr',112,970,'AX',44,IV,sm(1.2,2.2,t)*(1-sm(d-1.6,d-.7,t))),.7)
S(13,'Das Ruhrgebiet hat',ph('S13_15',(.60,.5,.92),(.44,.5,.80),.05,tint=SEP),None,.9)
S(13,'Es hat Deutschland bewaffnet',ph('S5_01',(.42,.46,.70),(.52,.48,.62),.05,tint=SEP),None,.7)
S(13,'Und es hat Deutschland',ph('S10_02',(.52,.46,.72),(.56,.42,.56),.05,sat=0,tint=SEP),None,.7)
S(13,'Die Zechen sind',ph('S13_16',(.60,.45,.92),(.62,.42,.78),.05,gain=.97),None,1.2)
S(13,'Aber die Pumpen','final',None,1.4)
PT={i:Part(i) for i in range(1,14)}
# ---------- clock: intro 0..34.4, then the parts one after the other with room to breathe
T0=34.4;GAP=1.7;OFF={1:T0+1.1-24.32};e=T0+1.1+PT[1].d-24.32
for i in range(2,14): OFF[i]=e+GAP;e=OFF[i]+PT[i].d
END=e+6.5
def tm(p,c,a=''): return OFF[p]+PT[p].t(c,a)
R=lambda p,c,a='':(lambda st:tm(p,c,a)-st)
def quake(st):                                                   # the explosion: the picture itself is shaken, then darkness and silence
    k=tm(9,'eine Explosion')-st;g=ph('S9_03',(.5,.5,.98),(.52,.42,.72),.05,sat=0,tint=SEP)
    def f(t,d):
        o=g(t,d)
        if t>k: u=t-k;a=30*math.exp(-u*1.15);o=cv2.warpAffine(o,np.float32([[1.03,0,-29+a*math.sin(u*47)],[0,1.03,-16+a*.8*math.sin(u*39+1)]]),(W,H),borderMode=cv2.BORDER_REFLECT);o=o*(1-.55*sm(0,1.6,u))+60*math.exp(-u*9)
        return o*(1-sm(d-1.5,d-.1,t))
    return f
def final(st):
    k=tm(13,'Für immer')-st
    def f(t,d):
        o=vd('S1_01',20,(.46,.62,.70),(.44,.63,.52),sat=.35,gain=.88,con=1.1)(t,d)*(1-sm(k+.6,k+2.6,t));a=sm(k+2.4,k+4.0,t)*(1-sm(d-1.3,d-.2,t));o=text(o,'DAS RUHRGEBIET',960,540,'AX',70,IV,a,'m',6,0);return text(o,'Aufstieg und Niedergang',960,606,'AM',36,C(214,206,192),a,'m',1,0)
    return f
DYN={'growth':lambda s:growth(R(2,'Achtzehnhundertfünfzig')(s),R(2,'Fünfundfünfzig Jahre')(s)),'mig':lambda s:migration([max(.2,R(3,c)(s)) for c in('Posen','Ostpreußen','Masuren')]),'troops':lambda s:troops(R(6,'Ihre Truppen')(s)),'bread':lambda s:bread(max(.5,R(6,'zweihundertfünfzig')(s)),R(6,'Im November')(s)),'forced':lambda s:forced(R(7,'Verschleppte')(s)),'bounce':lambda s:bounce(1.),'flood':lambda s:flood(3.4),'grimberg':quake,'guests':lambda s:guests(R(10,'Aus Italien')(s)-.3,R(10,'aus der Türkei')(s)-1.1),'lamps':lambda s:lampsout(R(11,'Zehn Jahre später')(s)-2.2,R(11,'nicht einmal mehr')(s)),'final':final}
SH=[]
for p,c,f,x,tr,a in E:
    st=tm(p,c,a)-(.12 if tr else 0);first=not any(s[4]==p for s in SH)
    if first: st=OFF[p]+(24.32 if p==1 else 0)-1.1
    else: st-=tr*.45
    SH.append([st,DYN[f](st) if isinstance(f,str) else f,x,tr,p,c])
for i,s in enumerate(SH): s.append((SH[i+1][0]+SH[i+1][3] if i+1<len(SH) else END)-s[0])
def one(i,t): st,f,x,_,_,_,d=SH[i];u=max(0.,t-st);o=f(u,d);return x(o,u,d) if x else o
def frame(n):
    t=n/FPS;i=max([j for j in range(len(SH)) if SH[j][0]<=t] or [0]);o=one(i,t);st,tr=SH[i][0],SH[i][3]
    if i and tr and t<st+tr: u=ss(0,1,(t-st)/tr);o=one(i-1,t)*(1-u)+o*float(u)
    o=o.astype(f4)*VIG+GR[n%7];ex=np.clip(o.max(2)-238,0,300);o+=(ex*.3)[:,:,None];return (o*sm(T0-.2,T0+1.0,t)*(1-sm(END-1.,END-.05,t))).clip(0,255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='l':
        for s in SH: print(f'{s[0]:7.2f} {s[6]:5.2f} S{s[4]} {s[5]}')
        print('END',END,{k:round(v,2) for k,v in OFF.items()})
    elif sys.argv[1]=='s':                                       # stills: shot numbers a:b, taken at a fraction of the shot
        a,b=map(int,sys.argv[2].split(':'));q=float(sys.argv[3]) if len(sys.argv)>3 else .62
        for i in range(a,min(b,len(SH))): cv2.imwrite(f'st/{i:03}.jpg',cv2.resize(frame(int((SH[i][0]+SH[i][6]*q)*FPS)),(960,540),interpolation=cv2.INTER_AREA))
    else:
        a,b,out=int(sys.argv[2]),min(int(sys.argv[3]),int(END*FPS)),sys.argv[4];p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','60','-threads','1',out],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();sys.exit(p.wait())
