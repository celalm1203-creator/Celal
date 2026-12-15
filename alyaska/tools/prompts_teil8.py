"""Leonardo prompts for Teil 8 -> PROMPTS_TEIL8.txt, BILDER_TEIL8.md"""
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses")
NEG_P = NEG.replace("peaked cap, epaulettes, 20th century uniform, ", "20th century uniform, medal ribbon bar, ") + ", crown, sunglasses"
P = [
 ("L8_01", "12.4–16.4", NEG, "A British Royal Navy squadron of the 1850s at sea, large wooden steam frigates with three masts, full sails and a single black funnel, rows of cannon ports along the hulls, heavy waves and spray, stormy grey sky, the Union flag at the stern"),
 ("L8_02", "28.8–33.1", NEG, "1854 Anglo-French frigates firing broadsides at a small wooden Russian harbour town in a bay surrounded by snow-capped volcanoes in Kamchatka, cannon smoke and flashes, earthen gun batteries on the shore, rowing boats full of marines in red coats heading to the beach"),
 ("L8_03", "33.1–37.7", NEG, "Russian soldiers of 1854 in long dark green greatcoats and round flat forage caps without visor hiding among bushes and rocks on a steep wooded hillside, aiming muskets down at enemy marines in red coats climbing the slope below, gunsmoke, tense ambush"),
 ("L8_04", "42.3–44.8", NEG, "Russian statesmen of the 1850s in dark frock coats gathered around a large table in a grand St Petersburg palace hall, one reading an urgent dispatch, a large unlabelled map spread on the table, tall windows, candlelight, worried faces"),
 ("L8_05", "53.7–57.9", NEG, "The Russian colonial town of Novo-Arkhangelsk in Alaska in the 1850s, wooden log houses and a fortified governor's house on a rocky hill above a calm harbour, an Orthodox church with a green onion dome, forested mountains behind, a few sailing ships at anchor, peaceful quiet morning"),
 ("L8_06", "57.9–64.0", NEG, "Two businessmen of 1854 shaking hands across a wooden desk with documents, a quill pen and a candle, one a Russian merchant with a beard in a dark frock coat, the other a British gentleman with sideburns in a dark tailcoat and cravat, a fur pelt on a chair, warm office light"),
 ("L8_07", "81.8–85.8", NEG_P, "Portrait of Tsar Alexander II of Russia around 1856, a man of about 38 with thick sideburns, a large moustache and short wavy hair, wearing a dark green Russian general's uniform of the 1850s with gold epaulettes and a red sash, standing in a palace study, serious calm expression"),
 ("L8_08", "93.6–100.2", NEG_P, "Portrait of Grand Duke Konstantin Nikolayevich of Russia around 1857, a slim man of about 30 with a short dark beard and moustache and intelligent eyes, wearing a dark navy blue admiral's uniform of the 1850s with gold epaulettes, standing beside a window overlooking ships, determined expression"),
 ("L8_09", "100.2–102.8", NEG_P, "In a St Petersburg palace study in the 1850s, a slim bearded Grand Duke in a dark navy uniform speaks earnestly to the Tsar with large sideburns and moustache in a dark green uniform, both leaning over a desk with an unlabelled map of a northern coast, candlelight, serious decision"),
 ("L8_10", "111.6–114.6", NEG, "A small wooden Russian fort with a palisade on a rocky coast in Alaska at dusk, dark storm clouds gathering over the sea, a single lantern in a watchtower, a few soldiers in greatcoats looking out to the horizon, ominous mood"),
]
with open("PROMPTS_TEIL8.txt", "w") as f:
    for n, tm, neg, p in P:
        f.write(f"{n}  ({tm} s)\nPROMPT: {p}{SUF}\nNEGATIVE: {neg}\n\n")
with open("BILDER_TEIL8.md", "w") as f:
    f.write("# Teil 8 – Bilder\n\n")
    for n, tm, neg, p in P:
        f.write(f"- **{n}** ({tm} s): {p}\n")
print(NEG_P)
