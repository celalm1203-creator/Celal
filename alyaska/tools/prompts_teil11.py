"""Leonardo prompts for Teil 11 -> PROMPTS_TEIL11.txt, BILDER_TEIL11.md"""
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
       "extra limbs, cartoon, anime, helmets, modern weapons, motorboats, yachts, peaked cap, epaulettes, 20th century uniform, "
       "metal railing, blood, gore, modern clothes, glasses, lampshade, electric lamp, light bulb, headlines, kayak")
NEG_WW2 = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, extra fingers, "
           "extra limbs, cartoon, anime, blood, gore, modern clothes, glasses, 21st century equipment, modern camouflage, "
           "kevlar, night vision, assault rifle, headlines")
NEG_ICE = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, people, boats, ships, "
           "distorted, cartoon, anime, flags, fences, houses, lighthouse")
P = [
 ("L11_01", "32.0–40.4", NEG, "1898, the snowy summit of a mountain pass on the border between Alaska and Canada, a Canadian mounted policeman in a red tunic, a fur cap and a heavy buffalo-fur coat inspecting huge piles of sacks, crates and supplies of gold seekers, bearded men in wool coats and fur hats waiting in a long line, tents and a small wooden hut, falling snow, cold grey light"),
 ("L11_02", "40.4–46.4", NEG, "1898, an endless single-file line of gold seekers climbing a very steep snow-covered mountain slope up to a pass, each man bent under a heavy pack on his back, steps cut into the ice, piles of supplies at the bottom, grey sky, snow blowing from the ridge, epic scale, seen from below"),
 ("L11_03", "46.4–51.0", NEG, "1898, exhausted gold seekers in a snowstorm in the mountains giving up, one man sitting on a sack with his head in his hands, another turning back, abandoned sleds, sacks and a broken wooden crate half buried in snow, bleak cold light, despair"),
 ("L11_04", "56.5–60.0", NEG, "1900, the long sandy beach of Nome in Alaska crowded with hundreds of gold miners in wool shirts, suspenders and slouch hats washing sand in wooden rocker boxes and sluices at the edge of the grey sea, white canvas tents all along the shore, wooden shacks, grey northern light"),
 ("L11_05", "90.8–95.6", NEG_WW2, "May 1943, the battle of Attu in the Aleutian Islands, American soldiers of World War II in olive drab parkas and steel helmets with rifles advancing up a steep snowy mountain slope in thick fog and wind, rocky tundra, grey cold light, grim mood, no blood"),
 ("L11_06", "155.4–162.6", NEG_ICE, "Two rocky islands in the middle of a frozen strait in deep winter, a large steep island on the left and a smaller one on the right, a wide white plain of sea ice with pressure ridges between them, no people, pale pink low winter sun near the horizon, cold blue shadows, silence"),
]
with open("PROMPTS_TEIL11.txt", "w") as f:
    for n, tm, ng, p in P:
        f.write(f"{n}  ({tm} s)\nPROMPT: {p}{SUF}\nNEGATIVE: {ng}\n\n")
with open("BILDER_TEIL11.md", "w") as f:
    f.write("# Teil 11 – Bilder\n\n")
    for n, tm, ng, p in P:
        f.write(f"- **{n}** ({tm} s): {p}\n")
    f.write("\nWiederverwendet: L10_02 (Seward mit Eisblock) 8.3–13.9 s\n")
