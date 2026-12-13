# "Vali amaki" — 3D rasm promptlari (ketma-ketlikda)

**Qanday ishlatiladi**
- Har bir kadrda 2 ta prompt bor:
  - **IMAGE** — rasm yaratish uchun (Midjourney, Leonardo, Flux, DALL·E va boshqalar).
  - **MOTION** — shu rasmni videoga aylantirish uchun (Kling, Runway, Veo, Hailuo/MiniMax va boshqalar).
- Qahramonlar har bir promptda **to'liq, bir xil so'zlar bilan** qayta yozilgan. Shuning uchun ular kadrdan kadrga bir xil chiqadi.
- Iloji bo'lsa, birinchi chiqqan yaxshi qahramon rasmini keyingi kadrlarda "character reference" (`--cref` va shunga o'xshash) qilib bering.
- Hamma kadrlar 16:9. Vaqtlar tayyor 9:00 lik inglizcha diktor ovoziga moslangan.
- Jami 60 ta kadr, har biri o'rtacha 9 soniya.

---

## 1. Umumiy uslub (har bir IMAGE promptining oxiriga qo'shiladi)

```
STYLE: 3D animated feature film still, stylized 3D anime look, soft toon shading with subtle
painterly textures, expressive large eyes, detailed fabric and skin, cinematic volumetric lighting,
shallow depth of field, rich warm color grading, 19th-century Central Asian (Uzbek) village setting,
highly detailed, 8k, 16:9 aspect ratio --ar 16:9
```

**Salbiy prompt** (qo'llab-quvvatlasa): `stickman, 2D flat, photorealistic, text, watermark, extra fingers, deformed hands, modern clothes, cars, electricity poles`

## 2. Qahramonlar (Character bible)

Bu tavsiflar promptlarga so'zma-so'z qo'yilgan. O'zgartirsangiz, hamma joyda bir xil o'zgartiring.

| ID | Tavsif (inglizcha, promptdagi kabi) |
|---|---|
| **NARRATOR** | a 45-year-old storyteller man, olive skin, warm brown eyes, short neat dark beard with grey streaks at the chin, black embroidered Uzbek doppi skullcap, dark green quilted chapan robe over a white collarless shirt |
| **WALI** | a 70-year-old tall thin slightly hunched man named Wali, weathered tanned skin with deep wrinkles, deep-set grey eyes under bushy grey eyebrows, long unkempt grey beard, dirty off-white cotton turban, faded brown patched chapan robe tied with a rope belt, worn leather boots |
| **IMAM** | a 60-year-old village imam, round kind face, neatly trimmed white beard, small round gold-rimmed spectacles, clean white turban, long dark-blue robe, amber prayer beads in his hand |
| **SHEPHERD** | a 12-year-old thin shepherd boy, sun-tanned skin, curly black hair under a red-and-black embroidered doppi skullcap, big dark eyes, beige linen shirt, brown wool vest, leather sandals, wooden shepherd's crook |
| **DERVISH** | a very old blind dervish, about 85, bent back, snow-white long beard, milky white unseeing eyes, gentle face with a faint soft glow, tall pointed beige felt cap, patched multicolored wool cloak, long gnarled wooden staff |
| **TRAVELER_1** | a 35-year-old traveler, short black beard, grey turban, dusty grey travel coat |
| **TRAVELER_2** | a 28-year-old traveler, thin mustache, brown fur hat, dusty olive travel coat |
| **MUROD** | a 10-year-old mischievous boy, short black hair, orange shirt, dark trousers |
| **ROSE_BOY** | a 6-year-old boy with round rosy cheeks, short black hair, big curious eyes, green tunic |
| **WIDOW** | a 40-year-old poor widow, brown headscarf, patched dark-red dress, tired kind face |
| **YUSUF** | a 11-year-old orphan boy, thin, neat black hair, patched blue shirt (as an adult: 25-year-old scholar, short beard, white turban, holding books) |
| **LATIFA** | a 50-year-old woman, white headscarf, faded blue dress, kind wrinkled face |

**Joylar**
- **STUDY**: cozy evening study room, wooden desk, brass oil lamp with a warm glow, shelves of old leather books, a window with dark blue night outside.
- **VILLAGE**: mud-brick houses with flat roofs, carved wooden doors, tall poplar trees, dusty lanes, snowy mountains in the distance.
- **WALI_HOUSE**: a small crooked mud-brick house at the edge of the village, its wooden door hanging loose on one hinge, one window with broken wooden shutters, a little bare yard.

---

## 3. Kadrlar

### S01 — Diktor kirish so'zi (0:00–0:36)

**01 · 0:00–0:12**
- IMAGE: `NARRATOR — a 45-year-old storyteller man, olive skin, warm brown eyes, short neat dark beard with grey streaks at the chin, black embroidered Uzbek doppi skullcap, dark green quilted chapan robe over a white collarless shirt — sits in a wooden armchair in a cozy evening study room, wooden desk, brass oil lamp with a warm glow, shelves of old leather books, a window with dark blue night outside. He looks directly at the camera with a warm welcoming smile, hands resting together. Medium shot. + STYLE`
- MOTION: `Slow push-in toward the man. He nods gently, smiles and begins to speak to the camera, small natural hand gestures, lamp flame flickering softly.`

**02 · 0:12–0:24**
- IMAGE: `Same NARRATOR (same description) leaning slightly forward in the armchair, one hand raised with index finger up as if sharing an important thought, serious thoughtful expression, lamp light on his face, bookshelves blurred behind. Close-up. + STYLE`
- MOTION: `He speaks thoughtfully, raises his finger, slight head tilt, slow camera drift to the right, lamp flame flickers.`

**03 · 0:24–0:36**
- IMAGE: `Same NARRATOR holding an old brass balance scale on the desk in front of him, the two pans perfectly level, warm lamp light, he looks at the scale with calm wisdom. Medium close-up. + STYLE`
- MOTION: `The scale pans sway gently and settle perfectly level, the man speaks softly, camera slowly orbits a few degrees.`

### S02 — Diktor, chiroq (0:36–1:03)

**04 · 0:36–0:50**
- IMAGE: `Same NARRATOR sitting at the desk, an old worn leather notebook closed in front of him, he rests one hand on it, looking at the camera with a mysterious gentle expression, brass oil lamp beside him. Medium shot. + STYLE`
- MOTION: `He taps the notebook lightly and speaks, slight smile, camera slowly pushes in.`

**05 · 0:50–1:03** (oq rangga o'tish)
- IMAGE: `Extreme close-up of the brass oil lamp flame on the desk, warm golden glow filling the frame, NARRATOR's face softly out of focus behind it. + STYLE`
- MOTION: `Camera pushes slowly into the lamp flame until the frame fills with bright warm white light (transition).`

### S03 — Qishloq tongi (1:03–1:24)

**06 · 1:03–1:12**
- IMAGE: `Wide establishing shot at dawn of a 19th-century Uzbek village, mud-brick houses with flat roofs, tall poplar trees, smoke rising from chimneys, snowy mountains glowing pink in the distance, soft morning mist. + STYLE`
- MOTION: `Slow aerial drift forward over the village, smoke rising, mist moving, birds flying across the sky.`

**07 · 1:12–1:24**
- IMAGE: `WALI_HOUSE — a small crooked mud-brick house at the edge of the village, its wooden door hanging loose on one hinge, one window with broken wooden shutters, a little bare yard — lonely in morning light, no people, a dry tree beside it. Medium-wide shot. + STYLE`
- MOTION: `Slow dolly toward the house, the loose door creaks and swings slightly in the wind, dust and dry leaves blow across the yard.`

### S04 — Vali ko'chada (1:24–1:48)

**08 · 1:24–1:32**
- IMAGE: `WALI — a 70-year-old tall thin slightly hunched man named Wali, weathered tanned skin with deep wrinkles, deep-set grey eyes under bushy grey eyebrows, long unkempt grey beard, dirty off-white cotton turban, faded brown patched chapan robe tied with a rope belt, worn leather boots — stepping out of his crooked house door, frowning, carrying a cloth sack. Medium shot. + STYLE`
- MOTION: `Wali steps out, pulls the loose door closed, adjusts the sack on his shoulder and starts walking, grumpy expression.`

**09 · 1:32–1:40**
- IMAGE: `Same WALI walking down a dusty village lane between mud-brick houses; on both sides villagers close wooden window shutters, a mother in a headscarf pulls two children inside a doorway. Wide shot from behind Wali. + STYLE`
- MOTION: `Wali walks forward slowly, shutters slam closed one after another, the mother hurries her children inside, dust in the air.`

**10 · 1:40–1:48**
- IMAGE: `Two village women in headscarves whispering to each other behind a half-open carved door, glancing suspiciously at WALI (same description) walking past in the background, out of focus. Close-up on the women. + STYLE`
- MOTION: `Women whisper and glance sideways, one shakes her head, Wali passes in the blurred background.`

### S05 — Bolalar va tosh (1:48–2:08)

**11 · 1:48–1:56**
- IMAGE: `A group of village children laughing and pointing at WALI (same description) in the lane, MUROD — a 10-year-old mischievous boy, short black hair, orange shirt, dark trousers — in front making a mocking face. Medium-wide shot. + STYLE`
- MOTION: `Children laugh, point and pull faces, Murod sticks his tongue out, Wali stops and turns toward them.`

**12 · 1:56–2:02**
- IMAGE: `WALI (same description) bending down and picking up a stone from the dusty ground, angry frowning face, children in the background starting to run away. Low-angle shot. + STYLE`
- MOTION: `Wali bends, grabs a stone and lifts it slowly above his head; the children scream and scatter in all directions.`

**13 · 2:02–2:08**
- IMAGE: `Close-up of WALI's weathered hand holding a stone, slowly lowering it, his face behind it softening into sadness, empty lane. + STYLE`
- MOTION: `The hand lowers, fingers open, the stone drops quietly to the ground; Wali sighs and looks down.`

### S06 — Bozor va masjid (2:08–2:38)

**14 · 2:08–2:16**
- IMAGE: `A colorful 19th-century Uzbek bazaar with fruit stalls, melons, bread, cloth awnings; several women in headscarves turning away into a side street as WALI (same description) approaches carrying a sack. Wide shot. + STYLE`
- MOTION: `Market bustle, women turn and quickly walk into the side street, Wali keeps walking with his head down.`

**15 · 2:16–2:26**
- IMAGE: `Interior of a village mosque with carved wooden columns and carpets, rows of men sitting in prayer, and WALI (same description) sitting completely alone in the very last row, a wide empty gap between him and the others. Wide shot from behind. + STYLE`
- MOTION: `Men in front bow in prayer together, Wali bows alone at the back, soft dusty light beams from high windows.`

**16 · 2:26–2:38**
- IMAGE: `Close-up of WALI (same description) sitting alone on the mosque carpet, eyes lowered, hands open in quiet prayer, gentle light on his face. + STYLE`
- MOTION: `Wali whispers a prayer, eyes closed, a tiny peaceful movement of his lips, slow push-in.`

### S07 — Cho'pon bola topadi (2:38–3:11)

**17 · 2:38–2:48**
- IMAGE: `SHEPHERD — a 12-year-old thin shepherd boy, sun-tanned skin, curly black hair under a red-and-black embroidered doppi skullcap, big dark eyes, beige linen shirt, brown wool vest, leather sandals, wooden shepherd's crook — driving a flock of white sheep along a dirt path past WALI_HOUSE in early morning. Wide shot. + STYLE`
- MOTION: `Sheep walk past, the boy walks with his crook, then slows down and looks at the house.`

**18 · 2:48–2:56**
- IMAGE: `Same SHEPHERD standing at the open crooked wooden door of WALI_HOUSE, peering into the dark silent room, worried face, morning light behind him. Over-the-shoulder shot. + STYLE`
- MOTION: `The boy hesitates, then slowly pushes the door open further and steps inside.`

**19 · 2:56–3:11**
- IMAGE: `Inside a poor bare room, WALI (same description) lying peacefully on a red prayer rug, one hand open palm-up as if still in prayer, the other hand on his chest, a gentle smile on his face, eyes closed, soft light from a small window. SHEPHERD standing in the doorway shocked. + STYLE`
- MOTION: `Dust floats in a beam of light, very slow push-in toward Wali's peaceful smiling face, the boy covers his mouth.`

### S08 — Qishloqning sovuq javobi (3:11–3:36)

**20 · 3:11–3:19**
- IMAGE: `SHEPHERD (same description) running fast into the village square, shouting, villagers turning their heads. Dynamic wide shot. + STYLE`
- MOTION: `The boy runs toward the camera waving his arms and shouting, villagers turn around.`

**21 · 3:19–3:27**
- IMAGE: `A group of village men in turbans and chapans standing in the square, indifferent faces, one shrugging, one turning away, cold grey morning light. Medium shot. + STYLE`
- MOTION: `One man shrugs, another waves his hand dismissively and walks away, the rest go back to their work.`

**22 · 3:27–3:36**
- IMAGE: `Two village men laughing and joking together by a wall, one making a scary ghost gesture with raised hands, SHEPHERD (same description) watching them sadly. + STYLE`
- MOTION: `The men laugh and mimic a ghost, the boy lowers his head sadly.`

### S09 — Imom va kafan (3:36–4:01)

**23 · 3:36–3:45**
- IMAGE: `IMAM — a 60-year-old village imam, round kind face, neatly trimmed white beard, small round gold-rimmed spectacles, clean white turban, long dark-blue robe, amber prayer beads in his hand — walking alone toward WALI_HOUSE, sad determined face. Medium-wide shot. + STYLE`
- MOTION: `The imam walks along the empty lane toward the house, prayer beads moving in his hand.`

**24 · 3:45–3:53**
- IMAGE: `Same IMAM at a cloth merchant's stall, paying with coins from his own purse for a folded white burial shroud, the merchant handing it over. Close-up on hands and cloth. + STYLE`
- MOTION: `The imam counts coins into the merchant's palm and takes the white cloth carefully.`

**25 · 3:53–4:01**
- IMAGE: `IMAM (same description) at the door of WALI_HOUSE talking with TRAVELER_1 — a 35-year-old traveler, short black beard, grey turban, dusty grey travel coat — and TRAVELER_2 — a 28-year-old traveler, thin mustache, brown fur hat, dusty olive travel coat — who nod in agreement. + STYLE`
- MOTION: `The imam explains with a gentle gesture, both travelers nod, put down their bags and follow him inside.`

### S10 — Janoza (4:01–4:25)

**26 · 4:01–4:10**
- IMAGE: `A small village cemetery on a hillside with old stone tombstones, a tiny group at an open grave: IMAM, SHEPHERD, TRAVELER_1, TRAVELER_2 (same descriptions) and two other men, standing in a line for the funeral prayer, the large village visible far below, grey overcast sky. Wide shot. + STYLE`
- MOTION: `Wind moves the grass and robes, the small group raises hands for prayer, camera slowly pulls back to show how empty the cemetery is.`

**27 · 4:10–4:18**
- IMAGE: `The body wrapped in a white shroud being lowered into the grave by TRAVELER_1 and TRAVELER_2 (same descriptions) with ropes, the IMAM watching. Medium shot. + STYLE`
- MOTION: `The men slowly lower the shroud into the grave with ropes, careful respectful movement.`

**28 · 4:18–4:25**
- IMAGE: `IMAM (same description) with a wooden shovel throwing earth into the grave, sad face, SHEPHERD standing beside him with lowered head. + STYLE`
- MOTION: `The imam lifts a shovel of earth and lets it fall into the grave, dust drifting in the wind.`

### S11 — Ko'zi ojiz darvesh (4:25–4:52)

**29 · 4:25–4:35**
- IMAGE: `From the far side of the cemetery, DERVISH — a very old blind dervish, about 85, bent back, snow-white long beard, milky white unseeing eyes, gentle face with a faint soft glow, tall pointed beige felt cap, patched multicolored wool cloak, long gnarled wooden staff — slowly walking toward the grave through mist, soft light around him. Wide shot. + STYLE`
- MOTION: `The old man walks slowly, leaning on his staff, mist swirling, the mourners turn their heads toward him.`

**30 · 4:35–4:44**
- IMAGE: `Close-up of the DERVISH's face (same description), milky blind eyes, peaceful expression, soft glow on his white beard. + STYLE`
- MOTION: `He lifts his face slightly, beard moving in the wind, gentle breathing, slow push-in.`

**31 · 4:44–4:52**
- IMAGE: `Memory scene in warm sepia tones: WALI (same description) sitting on a mat beside the DERVISH (same description) in a small poor hut, sharing bread and tea, both smiling. + STYLE`
- MOTION: `Wali breaks bread and gives half to the dervish, they talk and smile, warm flickering candle light.`

### S12 — Daftar va xotiralar (4:52–5:30)

**32 · 4:52–5:01**
- IMAGE: `DERVISH (same description) holding out an old worn leather notebook with both hands to the IMAM (same description) at the graveside, the imam reaching for it. Medium two-shot. + STYLE`
- MOTION: `The dervish holds out the notebook, the imam takes it gently with both hands.`

**33 · 5:01–5:10**
- IMAGE: `IMAM (same description) opening the worn notebook, close-up of yellowed pages with handwritten Arabic-script lines, his spectacles reflecting the page. + STYLE`
- MOTION: `The imam opens the notebook, pages flutter in the wind, he adjusts his spectacles and begins to read.`

**34 · 5:10–5:20**
- IMAGE: `Night memory: WALI (same description) quietly placing sacks of flour, rice and sugar at the door of a poor house, the WIDOW — a 40-year-old poor widow, brown headscarf, patched dark-red dress, tired kind face — asleep inside behind a small lit window. Moonlit blue tones. + STYLE`
- MOTION: `Wali places the sacks gently, looks around, and disappears into the dark lane.`

**35 · 5:20–5:30**
- IMAGE: `Night memory: WALI (same description) kneeling and sliding a small folded letter and gold coins under a door; inside, YUSUF — a 11-year-old orphan boy, thin, neat black hair, patched blue shirt — studying a book by candle light. + STYLE`
- MOTION: `The coins and letter slide under the door, Wali stands and walks away; inside, Yusuf looks up surprised.`

### S13 — Yashirin yaxshiliklar (5:30–6:09)

**36 · 5:30–5:40**
- IMAGE: `Night: WALI (same description) on a ladder fixing the roof of the WIDOW's mud-brick house with a hammer, moonlight, snow beginning to fall. + STYLE`
- MOTION: `Wali hammers quietly, places a wooden beam, snowflakes fall, he glances around to make sure no one sees.`

**37 · 5:40–5:48**
- IMAGE: `Morning: the WIDOW (same description) and her two small children looking up at their repaired roof in amazement, an old hammer lying near the wall. + STYLE`
- MOTION: `The widow picks up the old hammer, looks around confused, then smiles; the children hug her.`

**38 · 5:48–5:57**
- IMAGE: `Night: WALI's weathered hand placing a small leather purse of coins on a windowsill of a house; inside a worried father holding a feverish son. + STYLE`
- MOTION: `The hand places the purse and withdraws into shadow; the father notices it and opens it in surprise.`

**39 · 5:57–6:09**
- IMAGE: `Early morning: LATIFA — a 50-year-old woman, white headscarf, faded blue dress, kind wrinkled face — finding a brown-and-white cow tied at her wooden gate with a small paper note on the rope, she raises her hands to the sky in prayer. + STYLE`
- MOTION: `Latifa reads the note, raises her hands in thankful prayer, the cow moves its head and moos softly.`

### S14 — Tosh haqidagi sahifa (6:09–6:41)

**40 · 6:09–6:18**
- IMAGE: `IMAM (same description) reading the notebook at the graveside, his face turning pale, knees weakening, TRAVELER_1 (same description) holding his arm to steady him. + STYLE`
- MOTION: `The imam's hands tremble, he staggers slightly, the traveler steadies him.`

**41 · 6:18–6:28**
- IMAGE: `Memory: MUROD (same description) throwing a stone in a village lane, WALI (same description) flinching, a small cut on his left forehead bleeding. + STYLE`
- MOTION: `The stone flies, Wali flinches and touches his forehead, sees blood on his fingers; Murod runs away.`

**42 · 6:28–6:41**
- IMAGE: `Memory, night: WALI (same description) with a small bandage on his left forehead, sitting on his prayer rug in his poor room, hands raised in thankful prayer, a tear on his cheek but a peaceful face, a single oil lamp. + STYLE`
- MOTION: `Wali raises his hands, closes his eyes, a tear rolls down, then a gentle peaceful smile; lamp flickers.`

### S15 — Darveshning so'zi (6:41–7:26)

**43 · 6:41–6:51**
- IMAGE: `DERVISH (same description) lifting his face toward the sky at the graveside, a ray of light breaking through the clouds onto him, mourners silent around him. Low-angle shot. + STYLE`
- MOTION: `Clouds part slowly, light falls on the dervish, he raises his face and begins to speak.`

**44 · 6:51–7:01**
- IMAGE: `Memory: WALI (same description) leaving a round flatbread (non) wrapped in cloth at the door of the DERVISH's hut at dawn. + STYLE`
- MOTION: `Wali places the bread, knocks softly twice, and walks away before the door opens.`

**45 · 7:01–7:11**
- IMAGE: `DERVISH (same description) turning and walking away slowly along the cemetery path into the misty distance, mourners watching him go. Wide shot from behind. + STYLE`
- MOTION: `The old man walks away leaning on his staff until he disappears into the mist.`

**46 · 7:11–7:18**
- IMAGE: `Many villagers now gathered at the cemetery gate: the WIDOW, LATIFA and the adult YUSUF — a 25-year-old scholar, short beard, white turban, holding books — (same descriptions), all with tears in their eyes. + STYLE`
- MOTION: `Realization spreads across their faces, the widow covers her mouth, Yusuf clutches his books, tears fall.`

**47 · 7:18–7:26**
- IMAGE: `The whole village crowded around the grave weeping, men with heads bowed, women in headscarves crying, MUROD (same description) in front looking ashamed. Wide shot, golden afternoon light. + STYLE`
- MOTION: `People cry and hug each other, Murod drops to his knees by the grave, slow camera rise above the crowd.`

### S16 — Atirgul (7:26–8:17)

**48 · 7:26–7:36**
- IMAGE: `IMAM (same description) turning to the very last page of the notebook, close-up of the handwritten page with a small dried rose petal pressed between the pages. + STYLE`
- MOTION: `The imam turns the last page slowly, a dry petal slides slightly, he reads with trembling lips.`

**49 · 7:36–7:46**
- IMAGE: `Memory, late afternoon: ROSE_BOY — a 6-year-old boy with round rosy cheeks, short black hair, big curious eyes, green tunic — standing in front of WALI (same description) sitting on a bench outside WALI_HOUSE, the boy looking up innocently and asking a question. + STYLE`
- MOTION: `The boy tilts his head and asks something, Wali looks surprised, his lips tremble, eyes fill with tears.`

**50 · 7:46–7:56**
- IMAGE: `Close-up of WALI's face (same description), eyes wet with tears, trying to hold back crying, warm sunset light. + STYLE`
- MOTION: `Wali swallows, a tear rolls down his cheek, he looks away and nods gently.`

**51 · 7:56–8:06**
- IMAGE: `Night: a small red rose lying on the threshold of WALI_HOUSE's crooked wooden door, moonlight, ROSE_BOY (same description) running away happily in the background. + STYLE`
- MOTION: `The boy runs off into the dark, the rose petals tremble slightly in the breeze, slow push-in on the rose.`

**52 · 8:06–8:12**
- IMAGE: `WALI (same description) opening his door at night and seeing the red rose, picking it up gently with both hands, deeply moved, moonlight on his face. + STYLE`
- MOTION: `Wali kneels, picks up the rose, smells it, closes his eyes and smiles through tears.`

**53 · 8:12–8:17**
- IMAGE: `Close-up of WALI's still hand on the prayer rug in the morning, holding a dried red rose, soft golden light. + STYLE`
- MOTION: `Very slow push-in, dust particles float in a light beam, a single petal moves slightly.`

### S17 — Diktor xulosasi (8:17–9:00)

**54 · 8:17–8:27**
- IMAGE: `NARRATOR (same description as frame 01) back in the evening study, closing the old worn notebook softly, thoughtful moved expression, brass oil lamp glowing. Medium shot. + STYLE`
- MOTION: `He closes the notebook slowly, pauses, looks up at the camera and begins to speak.`

**55 · 8:27–8:36**
- IMAGE: `NARRATOR (same description) holding up one finger, looking at the camera, calm serious expression, lamp light. Close-up. Lesson 1: do not judge. + STYLE`
- MOTION: `He raises one finger and speaks calmly, slight nod.`

**56 · 8:36–8:44**
- IMAGE: `Illustrative scene: a man in a chapan knocking on a carved wooden door of an old friend's house, the door beginning to open, warm light spilling out. + STYLE`
- MOTION: `He knocks, the door opens, two men look at each other and then embrace warmly.`

**57 · 8:44–8:50**
- IMAGE: `NARRATOR (same description) holding up two fingers, gentle smile, lamp light. Close-up. Lesson 2. + STYLE`
- MOTION: `He raises two fingers, speaks warmly, gestures toward the camera with an open palm.`

**58 · 8:50–8:56**
- IMAGE: `NARRATOR (same description) with three fingers raised, then hands together in prayer, eyes lowered, peaceful expression. Lesson 3: pray for those who are gone. + STYLE`
- MOTION: `He raises three fingers, then brings his hands together and lowers his eyes in a short prayer.`

**59 · 8:56–8:58**
- IMAGE: `NARRATOR (same description) placing his right hand on his chest and bowing his head slightly in farewell, warm smile. + STYLE`
- MOTION: `Hand on heart, a gentle bow, he smiles at the camera.`

**60 · 8:58–9:00**
- IMAGE: `The brass oil lamp on the desk, the dried red rose lying next to the closed notebook, warm glow, empty study. + STYLE`
- MOTION: `The lamp flame slowly dims, the frame fades to black.`

---

**Maslahat:** Avval 01, 08, 17, 23, 29 va 49-kadrlarni yarating. Ularda asosiy qahramonlar (diktor, Vali, cho'pon, imom, darvesh, atirgul bola) birinchi marta yaqindan ko'rinadi. Shu rasmlar boshqa kadrlar uchun qahramon namunasi (character reference) bo'ladi.

---

## 4. Flow uchun: har bir kadrga qaysi Ingredient rasmlar qo'shiladi

Qahramonlar: `production/characters/` (C01 diktor, C02 Vali, C03 cho'pon, C04 imom, C05 darvesh, C06 atirgul bola, C07 Murod, C08 beva, C09 Yusuf, C10 Latifa, C11 sayyohlar).
Joylar: `production/locations/` (L1 xona, L2 qishloq, L3 Vali uyi, L4 Vali xonasi, L5 masjid, L6 bozor, L7 qabriston, L8 darvesh kulbasi, L9 tungi ko'cha).

Flow'da 3 tagacha ingredient qo'yiladi: avval qahramon(lar), keyin joy.

| Kadr | Ingredientlar | Kadr | Ingredientlar |
|---|---|---|---|
| 01–05 | C01 + L1 | 31 | C02 + C05 + L8 |
| 06 | L2 | 32–33 | C05 + C04 + L7 |
| 07 | L3 | 34 | C02 + C08 + L9 |
| 08 | C02 + L3 | 35 | C02 + C09 + L9 |
| 09–10 | C02 + L2 | 36 | C02 + L9 |
| 11 | C02 + C07 + L2 | 37 | C08 + L2 |
| 12–13 | C02 + L2 | 38 | C02 + L9 |
| 14 | C02 + L6 | 39 | C10 + L2 |
| 15–16 | C02 + L5 | 40 | C04 + C11 + L7 |
| 17 | C03 + L3 | 41 | C02 + C07 + L2 |
| 18 | C03 + L3 | 42 | C02 + L4 |
| 19 | C02 + C03 + L4 | 43 | C05 + L7 |
| 20–22 | C03 + L2 | 44 | C02 + L8 |
| 23 | C04 + L2 | 45 | C05 + L7 |
| 24 | C04 + L6 | 46 | C08 + C10 + C09 |
| 25 | C04 + C11 + L3 | 47 | C07 + L7 |
| 26 | C04 + C03 + L7 | 48 | C04 + L7 |
| 27 | C11 + C04 + L7 | 49–50 | C02 + C06 + L3 |
| 28 | C04 + C03 + L7 | 51 | C06 + L3 |
| 29–30 | C05 + L7 | 52–53 | C02 + L3 / L4 |
| | | 54–60 | C01 + L1 (56: L2) |
