"""Leonardo prompts for the thumbnail -> PROMPTS_KAPAK.txt"""
SUF = ", realistic oil painting, cinematic composition, muted natural colors, dramatic natural light, fine brushwork, highly detailed"
NEG = ("text, letters, words, numbers, watermark, logo, signature, modern buildings, cars, distorted faces, asymmetrical eyes, "
       "extra fingers, extra limbs, cartoon, anime, modern clothes, modern suit, necktie, glasses, beard on Andrew Johnson, "
       "helmets, modern weapons, blood, gore, lampshade, electric lamp, light bulb, headlines, flags, crown, "
       "modern map, satellite image, globe, blurry faces, duplicate faces, third person, cropped heads")
TSAR = ("Tsar Alexander II of Russia in 1867, 49 years old, balding with a high forehead, short brown hair at the sides, "
        "thick brown mustache joined to long bushy sideburns, chin shaved, dark green Russian imperial general's uniform "
        "with a high gold-embroidered collar, gold epaulettes and a pale blue sash")
JOHN = ("US President Andrew Johnson in 1867, 58 years old, completely clean-shaven, dark hair combed straight back, "
        "heavy dark eyebrows, deep-set eyes, firm mouth, black frock coat, white high shirt collar and a black silk cravat")
MAP = "a large antique hand-drawn parchment map of Alaska, the Bering Strait and the edge of Russia, Alaska painted in strong red"
P = [
 ("K_01", f"Two men facing each other like opponents. On the left side a chest-up portrait of {TSAR}, proud cold gaze turned "
          f"to the right. On the right side a chest-up portrait of {JOHN}, stern determined gaze turned to the left. "
          f"Behind them in the middle {MAP}, lit by warm candlelight, clearly visible between the two men. "
          "Dark vignette, warm red light on the left man, cold blue light on the right man, high contrast, "
          "empty dark space at the top center"),
 ("K_02", f"Dramatic close-up of two faces filling the left and right thirds of the image. Left: {TSAR}, serious face, "
          f"lit from the left with red light. Right: {JOHN}, serious face, lit from the right with cold blue light. "
          f"Between them in the background {MAP}, glowing, slightly out of focus. Dark background, intense mood, "
          "strong contrast, both faces sharp and detailed"),
 ("K_03", f"A historic confrontation in 1867. On the left {TSAR}, standing, chest-up, looking towards the viewer with "
          f"arms crossed. On the right {JOHN}, standing, chest-up, looking towards the viewer. Behind both men "
          f"{MAP}, huge, filling the whole background like a wall, worn edges, sea painted in faded blue. "
          "Golden dramatic light, dark edges, high contrast, epic historical poster mood"),
]
with open("PROMPTS_KAPAK.txt", "w") as f:
    f.write("Leonardo: Format 16:9 (z.B. 1472x832), danach auf 1280x720 skalieren\n\n")
    for n, p in P:
        f.write(f"{n}\nPROMPT: {p}{SUF}\nNEGATIVE: {NEG}\n\n")
for n, p in P:
    print(f"**{n}**\n```\n{p}{SUF}\n```\n")
print(f"**NEGATIVE**\n```\n{NEG}\n```")
