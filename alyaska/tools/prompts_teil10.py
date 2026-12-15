"""Leonardo prompts for Teil 10 -> PROMPTS_TEIL10.txt, BILDER_TEIL10.md"""
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses, lampshade, electric lamp, light bulb, headlines, kayak")
P = [
 ("L10_01", "0–4.4", "A busy American city street on a spring morning in 1867, a group of men in frock coats, waistcoats and top hats standing on the wooden sidewalk reading large newspapers and laughing out loud, one slapping his knee, a newsboy in a flat cap holding a stack of folded newspapers, red brick buildings, a horse-drawn carriage passing, soft morning sunlight"),
 ("L10_02", "15.8–20.5", "A satirical scene of 1867, a thin elderly American statesman with unruly grey hair and a large hooked nose, in a black frock coat, straining to drag a gigantic block of blue ice on a rope through a snowy town street, amused onlookers in top hats and long dresses laughing and pointing, humorous mood"),
 ("L10_03", "20.5–27.7", "The United States Senate chamber in 1867, a tall clean-shaven senator of about 55 with thick dark hair turning grey and long sideburns, in a dark frock coat, standing and giving a long passionate speech with one hand raised, rows of wooden desks with seated senators listening, a gallery with spectators, daylight from a high glass ceiling"),
 ("L10_04", "57.0–62.7", "A dim corridor of an elegant 1860s Washington hotel at night, a Russian diplomat with grey side whiskers in a dark frock coat secretly handing a thick envelope stuffed with banknotes to an American politician in a top hat, both glancing around suspiciously, a single candle on a side table, deep shadows, secretive mood"),
 ("L10_05", "62.7–71.1", "A cluttered 1860s newspaper office, journalists in waistcoats and shirt sleeves at wooden desks piled with papers, one man secretly counting a bundle of banknotes half hidden in a drawer while two colleagues whisper behind him, dusty daylight through tall windows, suspicious atmosphere"),
 ("L10_06", "128.5–133.1", "October 1867, American soldiers in dark blue coats and kepis and American traders with crates, barrels and handcarts streaming into the muddy main street of the small wooden Russian colonial town of Sitka, log houses, an orthodox church with a green onion dome, sailing ships in the grey harbour behind, misty spruce-covered mountains, busy scene"),
 ("L10_07", "133.1–136.9", "Sitka 1867, an American trader in a bowler hat and long coat paying gold coins to a Russian merchant with a beard in front of a wooden log warehouse, workers carrying crates and barrels out of the warehouse, a Russian family with bundles watching sadly, grey overcast light"),
 ("L10_08", "148.4–154.6", "A small wooden Russian Orthodox church with blue onion domes and an orthodox three-bar cross in a remote Alaskan coastal village of the late 19th century, Alaska Native families in fur parkas and simple woollen clothes walking to the church, grass-covered houses, a grey sea and misty mountains behind, calm peaceful mood"),
]
with open("PROMPTS_TEIL10.txt", "w") as f:
    for n, tm, p in P:
        f.write(f"{n}  ({tm} s)\nPROMPT: {p}{SUF}\nNEGATIVE: {NEG}\n\n")
with open("BILDER_TEIL10.md", "w") as f:
    f.write("# Teil 10 – Bilder\n\n")
    for n, tm, p in P:
        f.write(f"- **{n}** ({tm} s): {p}\n")
    f.write("\nWiederverwendet aus Teil 1 (Zeremonie in Sitka): L1_01, L1_06, L1_08, L1_10, L1_12\n")
