import soundfile as sf, re, os
from kokoro_onnx import Kokoro
M = '/tmp/claude-0/s/320426019505/scratchpad/models/kokoro/'
K = Kokoro(M + 'kokoro-v1.0.onnx', M + 'voices-v1.0.bin')
S = '/tmp/claude-0/s/320426019505/scratchpad/imran'
os.makedirs(f'{S}/vok', exist_ok=True)
srt = open(f'{S}/subs.srt').read()
items = re.findall(r'(\d+)\n[^\n]+\n(.+?)\n\n', srt + '\n\n', re.S)
MOMMY = {5, 10, 12, 14, 15, 16, 22, 24}
for n, text in items:
    n = int(n); text = text.replace('\n', ' ').replace('’', "'").replace('…', '...')
    voice, speed = ('af_heart', 0.95) if n in MOMMY else ('af_sky', 1.05)
    s, sr = K.create(text, voice=voice, speed=speed, lang='en-us')
    sf.write(f'{S}/vok/{n:02d}.wav', s, sr)
FX = [('imran_giggle', 'af_sky', 'Hehehe! Hahaha!', 1.1), ('imran_wow', 'af_sky', 'Wooow!', 0.9),
      ('mommy_laugh', 'af_heart', 'Ha ha ha.', 1.0), ('big_dino', 'am_michael', 'Hmmmmmm.', 0.7)]
for name, voice, text, sp in FX:
    p = f'{S}/fx/{name}.wav'
    if not os.path.exists(p):
        s, sr = K.create(text, voice=voice, speed=sp, lang='en-us'); sf.write(p, s, sr)
print('ok')
