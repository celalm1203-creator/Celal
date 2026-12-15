import json
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses")
REZ = ("Nikolai Rezanov, a handsome Russian nobleman of about 42 with short dark unpowdered hair, long sideburns, clean-shaven, "
       "wearing a dark green early 19th century court coat with a high collar and a silver star order on the chest")
CON = ("a 15-year-old Spanish Californian girl with dark hair in a braided bun and dark eyes, wearing a modest high-waisted "
       "early 19th century Spanish colonial dress and a lace mantilla")
P = [
("L6_01","In Alaska wächst kein Getreide.","Russian settlers of the early 19th century in fur caps and wool coats kneeling in a small failed vegetable garden on cold rocky ground beside a log settlement in Alaska, frozen withered plants, snowy mountains, grey sky"),
("L6_02","In Sitka sind die Winter Hungerwinter.","The small Russian colonial fort town of Sitka in deep winter in the early 19th century, log houses half buried in snow, thin hungry settlers in fur coats huddled around a small fire, grey dusk, falling snow"),
("L6_03","Menschen sterben an Skorbut.","A sick emaciated Russian settler lying on a wooden bunk in a dim log barracks, pale face, hollow eyes, a comrade giving him water from a wooden cup, candlelight"),
("L6_04","Nikolai Rezanov.","Portrait of "+REZ+", standing in a candle-lit study with old maps on the wall, proud serious expression"),
("L6_05","Was er sieht, entsetzt ihn.",REZ+", arriving at a Russian log fort in Alaska and looking shocked and horrified at a group of starving emaciated settlers in ragged fur coats, wooden palisade, snowy mountains, grey light"),
("L6_06","In San Francisco lernt Rezanov die Tochter des spanischen Kommandanten kennen.","The Spanish presidio of San Francisco in 1806, low whitewashed adobe buildings with red tile roofs around a dusty square, Spanish soldiers in leather jackets and wide-brimmed hats, an older Spanish commandant in a blue coat welcoming "+REZ+" and Russian sailors, golden hills and the bay behind"),
("L6_07","Sie heißt Concepción. Sie ist 15.","Portrait of "+CON+", standing in the sunny courtyard of a Spanish adobe mission with flowers, soft warm light, calm innocent face"),
("L6_08","Historiker streiten bis heute.","Old folded letters with red wax seals and ribbons, a quill, an inkwell and a small oval portrait miniature spread on an old wooden desk, candlelight, dust, mystery"),
("L6_09","War das echte Liebe …","A single red rose lying on a folded letter with a red wax seal on a dark wooden table, warm candlelight, romantic mood"),
("L6_10","… oder kühle Berechnung?","Heavy sacks of wheat spilling golden grain on a wooden table next to a merchant's brass balance scale and a pile of silver coins, cold calculating mood, grey light"),
("L6_11","Die beiden verloben sich.","Inside a whitewashed Spanish colonial room in 1806, "+REZ+" bowing formally before the Spanish commandant, a stern older man in a blue coat; the mother and her teenage daughter in a modest dress standing beside them, a Franciscan friar in a brown habit watching, candles"),
("L6_12","Rezanov verspricht, er kommt zurück.","Farewell on the shore of San Francisco bay in 1806, a Russian sailing ship at anchor, a rowboat with a Russian nobleman in a dark green coat standing and looking back, on the beach a Spanish family with a young girl in a dark mantilla watching him leave, golden evening light"),
("L6_13","Concepción wartet jahrelang.","A young Spanish Californian woman in a dark dress and lace mantilla standing alone at the window of an adobe house, looking out at the empty sea, waiting, melancholy, evening light"),
("L6_14","Sie heiratet nie und wird am Ende Nonne.","An elderly nun in a white Dominican habit with a black veil praying alone in a simple adobe mission chapel, candles, peaceful sad face"),
("L6_15","In Russland gibt es über diese Geschichte eine berühmte Rockoper.","A grand theatre stage seen from the dark auditorium, dramatic spotlights and smoke, a large wooden sailing ship set with white sails, a male and a female singer in early 19th century costumes on stage reaching toward each other, dark silhouettes of the audience in the foreground"),
("L6_16","Fort Ross. Hier säen sie Getreide und halten Vieh.","Fort Ross around 1820, a Russian wooden stockade fort with two log blockhouses and a small wooden chapel with a dome on a grassy coastal bluff above the Pacific in northern California, wheat fields and cattle grazing around it, settlers working, blue sea, cypress trees"),
("L6_17","Aber das Land ist neblig und feucht, die Ernten sind schlecht.","Thick cold sea fog rolling over a poor thin wheat field with flattened rotting stalks beside a wooden stockade on the northern California coast, a disappointed Russian farmer in a wool coat holding a handful of spoiled grain, grey light"),
("L6_18","Und auch hier gehen die Seeotter zur Neige.","An empty rocky northern California coastline with kelp and surf, a lone hunter in a narrow skin kayak searching the empty water, no animals anywhere, grey afternoon"),
("L6_19","Johann August Sutter.","Portrait of Johann August Sutter in the 1840s, a German-Swiss man of about 40 with a broad face, receding brown hair, a thick mustache and side whiskers, wearing a dark frock coat and a cravat, standing proudly in front of an adobe fort in the Sacramento Valley"),
("L6_20","Und jetzt pass auf.","Dawn over a quiet river valley in the Sierra Nevada foothills in 1848, pine forest, mist on the water, a small wooden sawmill on the riverbank, calm before the storm"),
("L6_21","… finden Arbeiter etwas Glänzendes im Wasser.","A worker in 1848 in a plain cotton shirt, suspenders and a wide-brimmed felt hat kneeling in the shallow water of the channel below a wooden sawmill in California, picking a shining yellow speck out of the gravel, amazed face, morning light"),
("L6_22","Gold.","Close-up of a rough weathered hand holding a small shining nugget of raw gold, water droplets, sunlight sparkling, blurred river behind"),
]
pl = {s["id"]: s for s in json.load(open("plan/teil6_shots.json"))["shots"]}
with open("PROMPTS_TEIL6.txt", "w") as f:
    f.write("NEGATIVE PROMPT (hamısı üçün):\n" + NEG + "\n\n")
    for i, w, p in P:
        f.write(f"{i}  — „{w}“\n{p}{SUF}\n\n")
with open("BILDER_TEIL6.md", "w") as f:
    f.write("# Teil 6 — şəkillər (16:9, Leonardo)\n\nL6_04b = L6_04 təkrar.\n\n| Kadr | Vaxt | Söz |\n|---|---|---|\n")
    for s in pl.values():
        w = next((x[1] for x in P if x[0] == s["id"]), "(xəritə)" if s["id"].startswith("M") else "(təkrar)")
        f.write(f"| {s['id']} | {s['start']:.2f}–{s['end']:.2f} | {w} |\n")
print(len(P))
