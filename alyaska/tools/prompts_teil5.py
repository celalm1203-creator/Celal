import json
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses")
NEG_TL = NEG.replace("helmets, ", "")
PROM = "bearded Russian fur hunters from Siberia in fur caps and rough sheepskin coats"
ALEUT = "Aleut (Unangan) hunters in long hooded waterproof parkas made of seal gut and tall pointed wooden visor hats"
SHEL = "Grigori Shelikhov, a Russian fur merchant of about 37 with a round clean-shaven face, short grey powdered hair and a dark red 18th century merchant coat"
PAUL = "Emperor Paul I of Russia, a short man of about 45 with a distinctive upturned snub nose, a white powdered wig, a dark green 18th century coat with red collar and a blue sash across the chest"
BAR = "Alexander Baranov, a stocky stern Russian man of about 50, bald head, clean-shaven weathered face, plain dark brown wool coat"
TL = "Tlingit warriors from the Northwest Coast wearing carved painted wooden helmets with faces, wooden slat body armor and dark blankets with black and red formline designs"
P = [
("L5_01","Als diese Felle China erreichen, bekommen die Händler große Augen.","At a border market in the late 18th century, Chinese Qing dynasty merchants in silk robes and round hats examining glossy dark sea otter furs held up by Russian traders in fur coats, amazed faces, wooden market stalls without any signs, winter light"),
("L5_02","Chinesische Adlige zahlen für Seeotterfell unglaubliche Preise.","A wealthy Chinese Qing dynasty nobleman in a richly embroidered silk robe lined and trimmed with thick dark sea otter fur, seated in an elegant palace room with lacquered furniture, a servant placing a stack of silver ingots on the table, warm lamplight"),
("L5_03","Von ein paar Fellen kann eine Familie jahrelang leben.","A poor 18th century Russian peasant family in a warm wooden log house, the father proudly showing a few dark sea otter furs to his wife and children, a bag of silver coins on the table, a stove glowing, happy faces"),
("L5_04","Man nennt es das weiche Gold.","A single luxurious dark brown sea otter fur draped over a wooden table, the dense fur shining with golden highlights in a beam of warm light like treasure, a few gold coins beside it, dark background"),
("L5_05","Hunderte Jäger aus Sibirien strömen aufs Meer.","Hundreds of "+PROM+" crowding a wooden harbor on a grey Siberian coast, carrying bundles, muskets and traps, boarding small wooden sailing boats, cold sea, low clouds"),
("L5_06","In kleinen Schiffen ohne Nägel,","A small crude 18th century Russian wooden sailing boat with one mast and a square sail on a cold grey sea, its hull made of rough planks, a few fur hunters on board"),
("L5_07","deren Planken mit Seilen zusammengebunden sind.","Close-up of the hull of a crude wooden boat whose planks are sewn together with leather straps and twisted rope instead of nails, moss stuffed into the seams, a hunter's hands pulling a rope tight, on a pebble beach"),
("L5_08","Auf den Inseln leben die Aleuten.","A traditional Aleut village on a green treeless island in the Aleutians, low grass-covered semi-underground houses with smoke rising, wooden drying racks with fish, people in long parkas, misty sea and volcano behind"),
("L5_09","Sie sind die besten Meeresjäger der Welt.","An "+ALEUT.replace("Aleut (Unangan) hunters in","Aleut hunter in a").replace("parkas","parka").replace("hats","hat")+", sitting in a narrow sleek skin kayak on rough grey sea, holding a double-bladed paddle, proud focused face"),
("L5_10","In Booten aus Tierhaut fahren sie aufs offene Meer","A group of slender Aleut skin kayaks with upturned split bows paddling fast across the open stormy grey sea, "+ALEUT+", spray, distant islands"),
("L5_11","und jagen den Seeotter mit Speeren.","An Aleut hunter in a skin kayak raising a throwing board to hurl a long light dart at a sea otter swimming among kelp, motion, cold grey sea, no blood"),
("L5_12","Die Russen können das nicht.",PROM+" standing on a rocky shore watching helplessly as sea otters swim far out in the water, one hunter holding a clumsy heavy musket, frustrated faces"),
("L5_13","Also zwingen sie die Aleuten dazu.","Armed "+PROM+" with muskets standing in front of a group of Aleut men in parkas on a beach, a Russian leader pointing at the sea and kayaks, tense threatening mood, overcast"),
("L5_14","Sie nehmen Frauen und Kinder als Geiseln.","Aleut women and children in parkas sitting sadly inside a wooden stockade, a bearded Russian guard with a musket at the gate, grey sky, the men's kayaks leaving in the background, sorrowful"),
("L5_15","Die Männer müssen jagen und Felle bringen.","Exhausted Aleut hunters handing bundles of sea otter furs to a Russian clerk in a fur cap sitting at a wooden table with a ledger, other Russians counting the furs, beach camp"),
("L5_16","Wer sich wehrt, wird bestraft.","Silhouettes against a dim red evening sky, a Russian overseer with a raised whip standing over a kneeling Aleut man on a beach, other Aleuts looking away, dark tragic mood, no blood"),
("L5_17","Dazu kommen die Krankheiten, die die Fremden mitbringen.","Inside a dark Aleut earth lodge lit by a small oil lamp, sick people lying on mats under fur blankets, a woman caring for a feverish child, sorrowful atmosphere"),
("L5_18","In wenigen Jahrzehnten schrumpft die Zahl der Aleuten auf einen Bruchteil.","An abandoned Aleut village on a windswept green island, collapsed grass-covered houses, broken wooden racks, an empty kayak frame lying in the grass, grey fog, no people, melancholic"),
("L5_19","Der Händler Grigori Schelichow ...",SHEL+", portrait, standing confidently in a wooden office with a map of the North Pacific on the wall and a pile of furs, candlelight, half-length"),
("L5_20","... gründet auf der Insel Kodiak die erste feste russische Siedlung.","The first small Russian settlement on Kodiak Island in 1784, a few log houses and a wooden fort with a palisade on the shore of a calm bay, green hills, a small two-masted ship at anchor, settlers carrying logs"),
("L5_21","1799 gründet Zar Paul der Erste ...",PAUL+", formal portrait, standing in a grand palace hall in St Petersburg, stern proud expression, half-length"),
("L5_22","... eine neue Gesellschaft: die Russisch-Amerikanische Kompanie.","A large official parchment charter with a heavy red wax seal and a double-headed eagle seal impression lying on a palace desk, a quill and inkwell, a gloved hand pressing the seal, candlelight, no readable writing"),
("L5_23","Sie soll Alaska verwalten.","Company clerks in 18th century coats working at long wooden desks in a counting house, ledgers, maps of Alaska on the walls, bundles of furs on shelves, warm window light"),
("L5_24","Eine Firma mit eigener Flagge,","A white, blue and red horizontal striped flag with a black double-headed eagle in the upper corner flying from a tall wooden flagpole above a wooden fort on the Alaskan coast, wind, clouds"),
("L5_25","eigenen Schiffen und eigenen Gesetzen.","Several 18th century wooden merchant sailing ships of the Russian-American Company anchored in a calm Alaskan bay, flying striped flags, rowing boats loading barrels, spruce forest and snowy mountains behind"),
("L5_26","Eigentlich eine Kolonie, die von einer Firma regiert wird.","Wealthy company directors in powdered wigs and silk coats sitting around a long table in a St Petersburg boardroom, studying a large map of Alaska, candles, portraits on the walls, power and greed"),
("L5_27","Ihr Chef vor Ort ist Alexander Baranow, ein harter, sturer Händler.",BAR+", portrait, standing on a rocky Alaskan shore, arms crossed, stubborn determined look, grey sea and spruce forest behind, half-length"),
("L5_28","Als er nach Alaska kommt, ist er schon dreiundvierzig.",BAR.replace("about 50","about 43")+", standing at the railing of a wooden sailing ship, looking at the wild snowy coast of Alaska for the first time, wind in his coat, wooden ship rail"),
("L5_29","Sein Schiff geht unterwegs unter,","A small 18th century wooden sailing ship sinking near a rocky island in a storm, broken mast, men escaping in a rowing boat, dark waves"),
("L5_30","und er verbringt seinen ersten Winter im Zelt am Strand.",BAR+", wrapped in a blanket, sitting alone in front of a canvas tent on a snowy beach in winter, a small campfire, stormy grey sea, a few wrecked planks on the sand"),
("L5_31","Baranow soll jahrelang ein Kettenhemd unter der Kleidung getragen haben.","Close-up of a stocky man's chest, his dark brown wool coat half open revealing an iron chain mail shirt underneath, candlelight glinting on the metal rings, mysterious"),
("L5_32","Denn Feinde, die ihn angreifen könnten, gibt es überall.",BAR+", holding a flintlock pistol, standing alert at the edge of a dark misty spruce forest at dusk, shadowy figures hidden between the trees, tense"),
("L5_33","Achtundzwanzig Jahre wird er Alaska regieren,",BAR.replace("about 50","about 70").replace("bald head","bald head with grey stubble")+", older and tired, sitting at a wooden desk in a log house by candlelight, writing in a ledger, a window with snow outside"),
("L5_34","fast ohne jede Hilfe aus dem fernen Sankt Petersburg.","The Winter Palace in St Petersburg in the 18th century seen from across the frozen Neva river, tiny and far away in the snowy haze, cold blue twilight, distant and unreachable"),
("L5_35","Aber die Tlingit sind keine Aleuten.",TL+", standing proudly in a row on a rocky beach in front of large wooden plank houses with painted fronts and tall carved totem poles, spruce forest, mist"),
("L5_36","Sie sind Krieger, und sie haben Gewehre.","Close view of "+TL+", holding flintlock muskets, crouching in a dark spruce forest, determined fierce faces, smoke"),
("L5_37","Achtzehnhundertzwei greifen sie die Festung an und brennen sie nieder.","A Russian wooden fort with log palisade and blockhouses burning at night in a spruce forest on the Alaskan coast, huge flames and sparks, silhouettes of Tlingit warriors with muskets in the foreground"),
("L5_38","Kaum jemand überlebt.","The smoking charred ruins of a burnt wooden fort in the grey morning fog, black logs, a broken palisade, snow and ash, no people, silent and desolate"),
("L5_39","Zwei Jahre später kommt Baranow mit einem Kriegsschiff zurück.","A large 18th century three-masted wooden warship with a row of cannons sailing into a misty Alaskan bay surrounded by spruce forest and a snow-capped volcano, small rowing boats ahead"),
("L5_40","Nach einem harten Kampf gründet er eine neue Stadt.","Cannons firing from an 18th century wooden warship toward a Tlingit wooden fort on a forested hill, thick white gun smoke over the water, Russian soldiers and Aleut kayaks in the bay, dramatic battle, no blood"),
("L5_41","Nowo-Archangelsk.","A new Russian colonial town being built in 1804 on a rocky hill above a bay, log houses, a wooden fort with blockhouses, workers raising walls, spruce forest, snow-capped volcano across the water, soft morning light"),
("L5_44","Sitka wächst. Es gibt eine Kirche, eine Schule,","A wooden Russian Orthodox church with a green onion dome and bell tower in the small colonial town of Sitka in the early 19th century, log houses, people in coats on a muddy street, spruce forest behind"),
("L5_45","eine Bibliothek,","An early 19th century library room in a wooden colonial building, shelves full of leather-bound books, a globe, a man in a dark coat reading by the window, warm light"),
("L5_46","eine Werft.","A shipyard on the shore of Sitka bay in the early 19th century, the wooden frame of a ship under construction, carpenters with axes and saws, piles of timber, spruce forest and mountains"),
("L5_47","Seeleute nennen die Stadt scherzhaft das Paris des Pazifiks.","An elegant ball in a large wooden governor's house in Sitka in the early 19th century, naval officers in dark coats and ladies in long dresses dancing, candles in chandeliers, musicians with violins, warm golden light"),
("L5_48","Aber es gibt ein Problem. Ein riesiges Problem.","A large empty wooden storehouse in a colonial fort, empty barrels and empty shelves, dust in a beam of grey light through a small window, a worried man in a fur cap standing in the doorway"),
("L5_49","Es gibt nichts zu essen.","A hungry thin Russian settler in a worn fur coat sitting alone in a cold log house, looking into an empty wooden bowl, grey winter light, despair"),
]
pl = {s["id"]: s for s in json.load(open("plan/teil5_shots.json"))["shots"]}
with open("PROMPTS_TEIL5.txt", "w") as f:
    f.write("NEGATIVE PROMPT (hamısı üçün):\n" + NEG + "\n\nNEGATIVE PROMPT (yalnız L5_35, L5_36, L5_37 — Tlinqit dəbilqələri üçün):\n" + NEG_TL + "\n\n")
    for i, w, p in P:
        f.write(f"{i}  — „{w}“\n{p}{SUF}\n\n")
with open("BILDER_TEIL5.md", "w") as f:
    f.write("# Teil 5 — şəkillər (16:9, Leonardo)\n\nL5_42 = Teil 1-dən L1_01 (Sitka), L5_43 = L1_06 (ilişən bayraq) təkrar istifadə olunur.\n\n| Kadr | Vaxt | Söz |\n|---|---|---|\n")
    for s in pl.values():
        w = next((x[1] for x in P if x[0] == s["id"]), "(xəritə)" if s["id"].startswith("M") else "(Teil 1-dən)")
        f.write(f"| {s['id']} | {s['start']:.2f}–{s['end']:.2f} | {w} |\n")
print(len(P))
