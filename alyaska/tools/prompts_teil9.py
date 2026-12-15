"""Leonardo prompts for Teil 9 -> PROMPTS_TEIL9.txt, BILDER_TEIL9.md"""
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses")
P = [
 ("L9_01", "19.5–23.5", "1863 New York harbour, a Russian steam frigate with sails and a white flag with a blue diagonal cross at anchor, crowds of Americans in top hats and long dresses cheering and waving handkerchiefs on a wooden pier, rowing boats, festive atmosphere, autumn sunlight"),
 ("L9_02", "28.0–37.0", "December 1866, a secret meeting at night in a St Petersburg palace study, five Russian statesmen in dark 1860s frock coats and dark uniforms seated around a table with papers and an unlabelled map, a tall man with large sideburns and moustache at the head of the table, candlelight, heavy curtains, snow outside the window"),
 ("L9_03", "37.0–41.2", "Portrait of a Russian diplomat of the 1860s, about 60 years old, with grey side whiskers and a clean-shaven chin, wearing a dark frock coat with a white shirt and black cravat, intelligent cautious eyes, standing in a Washington office with bookshelves, warm lamp light"),
 ("L9_04", "56.4–59.2, 87.1–89.7", "Portrait of William H. Seward in 1866, an American statesman of about 65, thin face, large hooked nose, unruly grey hair, deep visible scars on his right cheek and jaw, wearing a dark frock coat and a white high-collar shirt with a black bow, sitting at a desk with a cigar, serious tired eyes"),
 ("L9_05", "59.2–64.7", "Washington at night in April 1865, a dark street with gas lamps and brick townhouses, a crowd of shocked people in 1860s coats and top hats gathering, a horse-drawn carriage, soldiers running, dramatic moonlight and lantern light, tense atmosphere"),
 ("L9_06", "64.7–69.9", "A tall young man in a long dark coat and a wide-brimmed hat creeping up a dark wooden staircase inside an elegant 1860s Washington townhouse at night, holding a small package, a single oil lamp on the landing, long shadows, suspense"),
 ("L9_07", "69.9–74.9", "An overturned horse-drawn carriage of the 1860s on a cobblestone street in Washington, frightened horses rearing, passers-by in top hats rushing to help an elderly gentleman lying on the ground, spring daylight"),
 ("L9_08", "74.9–78.6", "Night attack in an 1860s bedroom, a dark silhouette of an attacker with a raised knife lunging at an old man lying in a bed with white sheets and a metal frame around his jaw, a soldier in a blue coat rushing through the door, dim lamp light, dramatic shadows, no blood"),
 ("L9_09", "78.6–87.1", "An elderly American statesman of the 1860s recovering in bed, propped on pillows, his jaw held by a metal splint frame with bandages, pale but alive, a doctor in a black frock coat checking on him, morning light through tall curtains"),
 ("L9_10", "98.9–100.8", "Negotiation in 1867 in a Washington office, a thin American statesman with grey hair and a hooked nose and a Russian diplomat with grey side whiskers sitting opposite each other at a desk with papers, quill and ink, both leaning forward, lamp light"),
 ("L9_11", "110.2–117.4, 123.6–130.9", "Evening in a Washington parlour in March 1867, an elderly American statesman with grey hair playing a card game of whist with his family at a round table, oil lamps, a fireplace, cards in hand, cosy warm light"),
 ("L9_12", "117.4–123.6", "A Russian diplomat with grey side whiskers in a dark overcoat and top hat standing in the doorway of a lamplit 1860s Washington parlour at night, bringing news, an elderly statesman at a card table turning towards him, a servant holding the door, warm light against the dark street outside"),
 ("L9_13", "130.9–134.6", "The State Department building in Washington in 1867 at night, a plain neoclassical brick and stone building, several windows suddenly lit with warm lamp light, a horse-drawn carriage waiting outside, dark sky, gas street lamps"),
 ("L9_14", "134.6–139.6", "Tired clerks of 1867 in shirt sleeves and waistcoats writing a long treaty by hand with quill pens at desks covered with papers in a government office at night, oil lamps, one yawning, an old clock on the wall"),
 ("L9_15", "139.6–144.9", "The signing of a treaty at 4 o'clock in the morning in 1867, a group of tired American and Russian officials in dark frock coats standing around a table in a lamplit office, an elderly grey-haired statesman signing a document with a quill while a Russian diplomat with grey side whiskers watches, dawn not yet, solemn mood"),
]
with open("PROMPTS_TEIL9.txt", "w") as f:
    for n, tm, p in P:
        f.write(f"{n}  ({tm} s)\nPROMPT: {p}{SUF}\nNEGATIVE: {NEG}\n\n")
with open("BILDER_TEIL9.md", "w") as f:
    f.write("# Teil 9 – Bilder\n\n")
    for n, tm, p in P:
        f.write(f"- **{n}** ({tm} s): {p}\n")
