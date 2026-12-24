"""Builds the shot list page and the 13 voiceover part files from elevenlabs.txt."""
import json, pathlib, re
A="19th-century sepia albumen photograph, aged paper, faded edges, fine scratches and dust, soft focus, muted brown tones, historically accurate 1800s clothing and buildings, no modern objects, no text"
def B(y): return f"authentic black and white archival photograph, Germany {y}, heavy film grain, soft contrast, slight scratches, period-accurate clothing and objects, no flags, no insignia, no text"
C="faded 1950s colour slide photograph, West Germany, warm washed-out tones, soft film grain, period-accurate clothing and cars, no text"
D="faded 1980s press photograph, colour negative film, visible grain, muted colours, West Germany, no text"
E="cinematic documentary photograph, present day, natural light, muted colours, realistic detail, no text"
# (title, first words of the part, shots); shot = (S image | V video | M map/number made by Claude, spoken cue, prompt or note, style, motion)
P=[
("Giriş: nasoslar","Wenn hier jemand",[
("V","Wenn hier jemand","A huge old industrial water pump deep inside a dark abandoned coal mine tunnel, water dripping from the rock ceiling, wet reflections, single dim lamp",E,"Slow push-in towards the pump, water drips, faint steam drifts, lamp flickers"),
("S","Denn unter den Füßen","Long abandoned coal mine gallery with rusted rails disappearing into darkness, wooden and steel supports, black water on the floor",E,""),
("M","An manchen Stellen","Yer kəsiyi: şəhər yavaş-yavaş 25 metr çökür",0,""),
("V","Deshalb laufen","Aerial night view of a dense German city in the Ruhr region, thousands of warm window lights, old winding tower silhouette in the middle",E,"Slow aerial drift forward over the city, lights twinkle, thin fog moves"),
("S","Wie wurde aus","Massive steel coal mine headframe standing alone against a heavy grey sky, low angle",E,"")]),
("Tarlaların altındakı xəzinə","Um achtzehnhundert",[
("S","Um achtzehnhundert","Quiet rural landscape by the river Ruhr around 1800, half-timbered farmhouses, fields, a farmer with an ox cart on a dirt road",A,""),
("S","Nach Kohle gräbt","Two peasants digging coal from a shallow hillside pit with simple shovels and a wooden wheelbarrow, early 1800s",A,""),
("V","Dann kommt","Early steam engine in a brick engine house at a coal mine, large iron flywheel and beam, workers in caps standing beside it",A,"The flywheel turns steadily, steam hisses out, workers watch, static camera"),
("V","Und Europa ist","Steam locomotive of the 1850s pulling coal wagons past smoking factory chimneys",A,"The train moves towards the camera, thick smoke rises, slight camera shake"),
("M","Was dann passiert","Əhali sayğacı: 370.000 → 3 milyon, xəritədə böyüyən şəhərlər",0,"")]),
("Mühacirlər","Aber woher kommen",[
("M","Aber woher kommen","Xəritə: Posen, Şərqi Prussiya və Mazuriyadan Ruhra gedən oxlar",0,""),
("V","Hunderttausende von ihnen","Crowded railway platform in the 1880s, poor migrant families with small suitcases and bundles stepping off a steam train",A,"People step down from the train and walk forward, steam drifts across the platform"),
("S","fahren wenig später","Group of young coal miners in an iron cage lift with oil lamps, about to descend into the shaft, serious faces, 1880s",A,""),
("S","Sie gründen Vereine","Migrant workers' club posing for a group portrait in front of a brick house, 1890s, Sunday suits, moustaches, some men holding brass instruments",A,""),
("M","Klingelschildern","Köhnə qapı zəngləri: Kowalski, Nowak, Schimanski (AI yazını düzgün yaza bilmir)",0,""),
("S","Das Ruhrgebiet wird nicht","Row of brick miners' houses with children playing in the muddy street, coal mine tower behind, 1890s",A,"")]),
("Alfred Krupp","Essen, achtzehnhundert",[
("S","Essen, achtzehnhundert","Small poor steel workshop with one chimney at the edge of a small German town, winter, 1826",A,""),
("S","Seine Witwe","A serious 14-year-old boy in a plain dark coat standing in a dim forge workshop beside anvils, his widowed mother in black behind him, 1820s",A,""),
("V","Jahrelang kämpft","Workers in leather aprons hammering glowing steel on an anvil in a dark workshop, sparks flying, 1840s",A,"Hammers strike the glowing steel, sparks fly, smoke swirls"),
("S","Denn genau an der","Close-up of a cracked iron railway wheel lying on gravel beside the tracks, 1850s",A,""),
("V","Und wenn bei voller","Steam train of the 1850s racing at full speed over a high viaduct, seen from the side, dramatic smoke",A,"The train speeds across the viaduct, smoke streams back, camera shakes, tense mood"),
("M","Krupps Reifen halten","Üç halqa animasiyası və satış oxları",0,"")]),
("Toplar və saray","Doch Krupp gießt",[
("V","Doch Krupp gießt","Long row of large steel cannons in a vast 1860s factory hall, workers inspecting the barrels",A,"Slow tracking shot along the row of cannons, dust floats in the light"),
("S","Achtzehnhundertsiebzig","Prussian artillery crew with a field cannon on a smoky hill, 1870, spiked helmets, distant soldiers",A,""),
("M","Ein Jahr später","Xəritə: 1871, Alman İmperiyası birləşir",0,""),
("S","Als Alfred Krupp","Huge crowd of steelworkers leaving factory gates at the end of a shift, 1880s, smoking chimneys",A,""),
("S","Er selbst wohnte","Grand neoclassical villa on a wooded hill above a river, formal gardens, horse carriage at the entrance, 1880s",A,""),
("S","Seine Arbeiter wohnten","Narrow workers' colony with identical small houses, laundry lines, women and children at the doors, 1880s",A,""),
("V","Und unter Tage","Exhausted coal miner lying on his side in a very low coal seam, hacking with a pickaxe, face black with dust, small oil lamp",A,"The miner swings the pickaxe slowly, coal dust falls, the lamp flame flickers"),
("S","Ein einziger Funke","Extreme close-up of a small miner's safety lamp flame glowing in total darkness",A,"")]),
("1923: pul öləndə","Elfter Januar",[
("V","Elfter Januar","Column of French soldiers in 1920s helmets and long coats marching through a cold German industrial town, locals watching silently",B("1923"),"Soldiers march past the camera, breath visible in the cold, slight handheld shake"),
("M","Deutschland ist mit","Xəritə: fransız və belçikalı qoşunlar Ruhra girir",0,""),
("S","Die deutsche Regierung","Silent steel factory with closed gates, striking workers with folded arms standing in front, no smoke from the chimneys",B("1923"),""),
("V","Mit frisch gedrucktem","Printing press room producing endless sheets of banknotes, workers stacking bundles",B("1923"),"The press runs fast, sheets fly out, workers stack bundles"),
("M","Im Januar kostet","Çörəyin qiymət sayğacı: 250 → 201.000.000.000 Mark",0,""),
("S","Ersparnisse eines","Elderly woman at a bakery counter with a laundry basket full of worthless banknotes, a single loaf of bread on the counter",B("1923"),"")]),
("Silah emalatxanası","Zehn Jahre später kommt",[
("S","Zehn Jahre später","Dark storm clouds over a skyline of steelworks and chimneys, ominous mood",B("1930s"),""),
("V","Die Hochöfen glühen","Molten steel pouring from a giant ladle in a dark steel mill, silhouettes of workers",B("1930s"),"Molten steel pours, bright sparks burst, silhouettes move"),
("S","Für Panzer","Assembly hall with long rows of unfinished tank hulls and artillery barrels, workers between them",B("around 1940"),""),
("S","Doch als der Krieg","Young factory worker saying goodbye to his wife at a railway station, carrying a small bag, 1940s",B("around 1940"),""),
("S","Menschen, die man","Line of exhausted forced labourers in worn civilian coats seen from behind, walking towards a factory in grey morning fog, respectful and sombre",B("1943"),""),
("S","Viele hungern","Empty wooden bunk beds inside a cold bare barrack, single small window, one tin bowl on the floor",B("1943"),"")]),
("Möhne bəndi və Nürnberq","In der Nacht zum",[
("V","In der Nacht zum","Four-engine British bomber flying extremely low over a moonlit reservoir towards a large curved stone dam with two towers",B("1943"),"The bomber flies low over the water towards the dam, moonlight ripples, propellers spin"),
("M","die wie flache Steine","Sıçrayan bombanın sxemi: suyun üstü ilə bəndə doğru",0,""),
("V","Die Mauer bricht","Huge breach in a curved stone dam at night, enormous torrent of water bursting through",B("1943"),"Water bursts violently through the breach, spray fills the air, camera shakes"),
("S","Weit über tausend","Flooded valley at dawn after a disaster, ruined houses and fallen trees in brown water, nobody visible",B("1943"),""),
("S","Zwei Jahre später","Bombed-out German industrial city, endless rubble and hollow facades, a lone woman walking through",B("1945"),""),
("S","Alfried Krupp","Postwar courtroom, rows of defendants seen from behind on wooden benches, guards in white helmets, judges far in the background",B("1948"),""),
("S","Neunzehnhunderteinundfünfzig ist er","Heavy prison gate standing open, a man in coat and hat walking away seen from behind, winter morning",B("1951"),"")]),
("Bergkamen, 1946","Deutschland friert",[
("S","Deutschland friert","Family in winter coats huddled around a cold stove in a damaged apartment, empty coal bucket",B("winter 1946"),""),
("S","Also müssen die","Thin tired miners walking to a war-damaged coal mine at dawn in the snow",B("winter 1946"),""),
("V","Auf der Zeche Grimberg","Coal mine headframe building with a massive column of dark smoke rising, people running in the yard, snow on the ground",B("1946"),"Thick black smoke billows upward, small figures run, camera shakes slightly"),
("V","Vierhundertfünf","Women in headscarves waiting silently behind the iron gate of a coal mine, worried faces, falling snow",B("1946"),"Almost still, snow falls slowly, one woman lowers her head"),
("S","Und trotzdem geht","Row of worn miners' helmets and lamps hanging on hooks in an empty changing room",B("1946"),"")]),
("İqtisadi möcüzə","In den fünfziger",[
("V","In den fünfziger","Busy West German shopping street with new cars, families in good clothes, chimneys smoking in the background",C,"People stroll, cars roll by, gentle pan to the right"),
("S","Der Bergmann ist","Proud coal miner with a sooty face and white helmet smiling after his shift, headframe behind",C,""),
("V","Weil die Arbeitskräfte","Southern European guest workers with cardboard suitcases arriving by train at a West German station, early 1960s",C,"Men step off the train and look around, crowd moves, light camera drift"),
("S","Der Himmel ist grau","White laundry on a line in a backyard turning grey with soot, huge steelworks right behind the houses",C,""),
("V","Niemand ahnt","Skyline of dozens of smoking chimneys at sunset over the Ruhr region, 1950s",C,"Smoke drifts slowly across the setting sun, slow zoom out")]),
("Süqut","Neunzehnhundertachtundfünfzig",[
("S","Neunzehnhundertachtundfünfzig","Enormous black mountain of unsold coal beside a mine, one small worker standing in front of it, around 1958",C,""),
("S","Kohle aus Übersee","Large cargo ship unloading coal in a harbour next to an oil tanker, around 1960",C,""),
("M","Eine Zeche nach","Xəritə: şaxtalar bir-bir sönür, 500.000 → yarısından az",0,""),
("V","Duisburg-Rheinhausen","Thousands of steelworkers in helmets with torches blocking a large steel river bridge at dusk, winter 1987",D,"Torches flicker, the crowd moves slowly forward, breath and smoke in cold air"),
("S","Hundertsechzig Tage","Steelworkers and their families warming their hands at a burning barrel in front of a factory gate at night, 1988",D,""),
("S","Neunzehnhundertdreiundneunzig","Empty silent steel mill hall, one worker leaving with his helmet in hand, seen from behind, 1993",D,"")]),
("Dortmund → Çin","Und in Dortmund",[
("S","Nach der Jahrtausendwende","Large group of Chinese workers in blue overalls and helmets dismantling a giant steel plant, cranes, early 2000s",E,""),
("M","verpacken es und","Xəritə: Dortmunddan Şanxaya gəmi marşrutu",0,""),
("V","Und was macht","Vast empty brownfield in a German city where a steelworks once stood, puddles and rubble, grey sky",E,"Slow aerial move over the empty ground, clouds drift"),
("V","Es lässt einen","Modern lakeside promenade in a German city, sailing boats, new white houses, people at cafe tables, sunny",E,"Boats glide, people walk, water glitters, slow aerial rise")]),
("Son növbə və final","Bottrop, einund",[
("V","Bottrop, einund","Seven coal miners with black faces and white helmets standing in a mine lift cage, light coming from above",E,"The cage rises slowly, light grows stronger on their faces"),
("S","Es ist das letzte","Close-up of two coal-blackened hands holding one shiny lump of black coal, dark background",E,""),
("S","Dann ist es vorbei","Empty miners' changing hall with hooks and chains hanging from the high ceiling, one helmet left on a bench",E,""),
("V","Und heute","Preserved red-brick coal mine complex with a tall twin headframe, now a museum, visitors on the wide path, golden evening light",E,"Slow aerial approach to the headframe, visitors walk below"),
("S","Aber das ist nur","Quiet street in a poor German industrial town with closed shops and dusty empty windows, rain, one old man passing by",E,""),
("V","Und tief unter","Powerful modern water pump station deep underground, water rushing through large pipes, cold light",E,"Water rushes, slow push-in towards the pump, light pulses gently"),
("M","Das Ruhrgebiet hat Deutschland","Hər dövrdən qısa kadrlar, səsə uyğun ritmdə",0,""),
("M","Für immer","Nasos ritmi ürək döyüntüsünə keçir, qara ekran, FÜR IMMER.",0,"")]),
]
txt=pathlib.Path("elevenlabs.txt").read_text().strip()
pos=[]; at=0
for _,start,_ in P:
    i=txt.find("\n\n"+start,at); i=0 if not pos else i+2
    assert i>=0 and txt.startswith(start,i),start
    pos.append(i); at=i
pos.append(len(txt))
d=pathlib.Path("teile"); d.mkdir(exist_ok=True); out=[]
for n,(title,_,shots) in enumerate(P):
    t=txt[pos[n]:pos[n+1]].strip(); k=0
    (d/f"teil-{n+1:02}.txt").write_text(t+"\n"); L=[]
    for j,(ty,cue,pr,st,mo) in enumerate(shots):
        f=t.find(cue,k); assert f>=0,(n+1,cue); k=f+1
        L.append(dict(id=f"{n+1:02}-{j+1}",t=ty,c=" ".join(t[f:].split()[:7]).rstrip(".,:?!"),p=pr+(", "+st if st else ""),m=mo))
    out.append(dict(n=f"{n+1:02}",h=title,v=t,s=round(len(t.split())/140*60),k=L))
assert "\n\n".join(o["v"] for o in out)==txt
S=[s for o in out for s in o["k"]]
c={x:sum(s["t"]==x for s in S) for x in "SVM"}
print(c,[(o["n"],o["s"],len(o["v"]),len(o["k"])) for o in out],max(len(s["p"]) for s in S))
h=pathlib.Path("template.html").read_text()
for a,b in (("@@DATA",json.dumps(out,ensure_ascii=False).replace("<","\\u003c")),("@@S",str(c["S"])),("@@V",str(c["V"])),("@@M",str(c["M"]))): h=h.replace(a,b)
pathlib.Path("index.html").write_text(h)
