import json
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses")
VEN = "a tall Russian Orthodox priest of about 30 with long dark hair, a full dark beard and kind intelligent eyes, wearing a black cassock with a silver pectoral cross"
P = [
("L7_01","Jäger, die früher tausende Felle brachten, kommen jetzt mit leeren Händen zurück.","Tired Aleut hunters in hooded gut-skin parkas paddling their empty skin kayaks back to a grey rocky shore, no animals and no furs in the boats, Russian fur traders in fur caps waiting on the beach with disappointed faces, cold mist"),
("L7_02","Die Gewinne von früher sind vorbei.","A nearly empty fur storehouse of the Russian-American Company in the 1830s, a few thin furs hanging on wooden racks, a worried clerk in a dark coat sitting at a desk beside a closed ledger and an empty open money chest, grey light through a small window"),
("L7_03","Doch in diesen Jahren passiert in Alaska noch etwas anderes.","A small wooden Russian Orthodox chapel with a blue onion dome and a three-bar cross standing alone on a misty grassy shore of a treeless Aleutian island, a skin kayak pulled up on the beach, soft dawn light"),
("L7_04","Orthodoxe Priester kommen.","Russian Orthodox priests in black cassocks with large silver pectoral crosses stepping from a wooden rowboat onto a rocky Alaskan beach in the 1820s, one holding an icon, Aleut villagers in hooded parkas watching beside grass-roofed earth houses, grey sea"),
("L7_05","Einer von ihnen, Ioann Weniaminow …","Portrait of Ioann Veniaminov in the 1820s, "+VEN+", standing in a simple wooden chapel by candlelight"),
("L7_06","… und erfindet für sie eine Schrift.",VEN[0].upper()+VEN[1:]+", sitting with Aleut men and children in hooded parkas inside a dim grass-roofed earth house, showing them a handwritten book, oil lamp light, attentive faces"),
("L7_07","Russland hat in Alaska nur wenige Spuren hinterlassen.","An old weathered wooden Russian Orthodox church with green onion domes in a small remote Alaskan village, a little cemetery with Orthodox crosses in tall grass, a few simple wooden houses, wide empty landscape, low clouds"),
("L7_08","Aber die tiefsten Spuren stammen nicht von Soldaten …","A few Russian soldiers of the 1830s in long grey greatcoats and black shakos with flintlock muskets standing guard on the wooden palisade of a coastal fort in Alaska, an old cannon, grey sea, cold mist"),
("L7_09","… sondern von diesen Priestern.","A Russian Orthodox priest in a black cassock blessing Aleut families in hooded parkas in front of a small wooden church with an onion dome, children holding candles, warm golden evening light"),
("L7_10","Und die meisten wissen nicht einmal, dass es einen Zaren gibt.","An Athabaskan family in fringed caribou-skin clothing sitting around a campfire beside a birch-bark canoe on the bank of a wide river in the forests of interior Alaska, spruce trees, mountains in the distance, peaceful evening, no Europeans"),
]
pl = {s["id"]: s for s in json.load(open("plan/teil7_shots.json"))["shots"]}
with open("PROMPTS_TEIL7.txt", "w") as f:
    f.write("NEGATIVE PROMPT (hamısı üçün):\n" + NEG + "\n\n")
    for i, w, p in P:
        f.write(f"{i}  — „{w}“\n{p}{SUF}\n\n")
with open("BILDER_TEIL7.md", "w") as f:
    f.write("# Teil 7 — şəkillər (16:9, Leonardo)\n\n| Kadr | Vaxt | Söz |\n|---|---|---|\n")
    for s in pl.values():
        w = next((x[1] for x in P if x[0] == s["id"]), "(xəritə)")
        f.write(f"| {s['id']} | {s['start']:.2f}–{s['end']:.2f} | {w} |\n")
print(len(P))
