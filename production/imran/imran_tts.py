import json, base64, urllib.request, os, sys, time, wave
key = open('/tmp/claude-0/s/320426019505/scratchpad/.gemini_key').read().strip()
OUT = '/tmp/claude-0/s/320426019505/scratchpad/imran/vo'
I, M = 'imran', 'mommy'
LINES = [(1, I, 'Huh?', 'curious, surprised'), (2, I, 'Your turn!', 'playful, excited'), (3, I, 'Hello?', 'curious, quiet'),
 (4, I, 'Mommy, look what I found!', 'thrilled'), (5, M, 'Easy, sweetheart.', 'gentle, warm, caring'),
 (6, I, 'Where are you?', 'searching, playful'), (7, I, 'Hi, Dino!', 'delighted, giggly'), (8, I, 'Copy me!', 'playful'),
 (9, I, 'Hungry? Come on!', 'cheerful'), (10, M, 'Wait!', 'surprised, laughing'), (11, I, 'There you go.', 'sweet, proud'),
 (12, M, 'Imran? What was that?', 'curious, amused'), (13, I, 'Be a teddy bear.', 'whispering, playful'),
 (14, M, 'A new toy?', 'curious, smiling'), (15, M, 'Bless you, little one!', 'warm, laughing'),
 (16, M, 'My lucky star.', 'loving, tender'), (17, I, 'Bye-bye, Dino!', 'giggly'), (18, I, 'A butterfly!', 'amazed'),
 (19, I, 'Dino?', 'worried, calling'), (20, I, "Mommy, I can't find Dino!", 'worried, close to tears'),
 (21, I, "That's big!", 'amazed'), (22, M, 'Look. Little ones, too.', 'soft, reassuring'),
 (23, I, 'There you are!', 'overjoyed'), (24, M, "I'm right here.", 'calm, reassuring'), (25, I, 'His mommy!', 'amazed, happy'),
 (26, I, 'Wow!', 'amazed'), (27, I, "This one's for you.", 'sweet, giving'), (28, I, 'Bye, Dino!', 'sad but brave'),
 (29, I, 'I miss him.', 'sad, quiet'), (30, I, 'Another one?', 'surprised'), (31, I, 'One... two?!', 'excited, amazed')]
VOICE = {I: 'Leda', M: 'Sulafat'}
WHO = {I: 'a cheerful two-year-old little boy', M: 'a young loving mother'}
for n, who, text, mood in LINES:
    p = f'{OUT}/{n:02d}.wav'
    if os.path.exists(p):
        continue
    prompt = f'Say it as {WHO[who]}, {mood}: {text}'
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE[who]}}}}}
    MODELS = ["gemini-3.8-flash-lite-tts", "gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts", "gemini-2.5-pro-preview-tts"]
    for attempt in range(400):
        model = MODELS[attempt % len(MODELS)]
        try:
            req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                                         data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key})
            r = json.load(urllib.request.urlopen(req, timeout=120))
            d = base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data'])
            with wave.open(p, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(d)
            print('ok', n, flush=True); break
        except Exception as e:
            print('retry', n, str(e)[:120], flush=True); time.sleep(30)
