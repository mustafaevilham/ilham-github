import json
T = json.load(open('final/intro.json'))['T']
FILM = 515.283
END = 8.0
subs = json.load(open('subs/subs.json'))
def ts(t):
    t=max(0,t); h=int(t//3600); m=int(t%3600//60); s=t%60
    return f'{h}:{m:02d}:{s:05.2f}'
hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Open Sans SemiBold,50,&H00FFFFFF,&H00FFFFFF,&H50101010,&H96000000,0,0,0,0,100,100,0.5,0,1,2.8,1.6,2,220,220,64,1
Style: Title,Cinzel,98,&H00E8F4FF,&H00FFFFFF,&H64000000,&HB4000000,1,0,0,0,100,100,6,0,1,2.5,5,5,120,120,0,1
Style: Why,Cinzel,170,&H0090D8FF,&H00FFFFFF,&H64000000,&HB4000000,1,0,0,0,100,100,10,0,1,3,6,5,120,120,0,1
Style: End,Cormorant Garamond SemiBold,84,&H00F2F7FF,&H00FFFFFF,&H5A000000,&HA0000000,0,1,0,0,100,100,1,0,1,2,3,5,180,180,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ev = []
ev.append((0.9, 7.7, 'Title', r'{\fad(500,700)\blur1.2\t(0,6800,\fscx106\fscy106)}EVERYONE HATED HIM...'))
ev.append((9.1, 15.9, 'Title', r'{\fad(500,700)\blur1.2\t(0,6800,\fscx106\fscy106)}...BUT GOD LOVED HIM!'))
ev.append((16.9, T - 0.05, 'Why', r'{\fad(250,500)\blur1.5\fscx130\fscy130\t(0,350,\fscx100\fscy100)}WHY?'))
for a, b, txt in subs:
    ev.append((a + T, b + T, 'Sub', r'{\fad(120,160)}' + txt))
e0 = T + FILM + 0.6
ev.append((e0, e0 + END - 0.8, 'End', r'{\fad(1200,900)\blur0.8}If you want to do good to people,\Ndo it in secret!'))
with open('final/film.ass', 'w') as f:
    f.write(hdr)
    for a, b, st, tx in ev:
        f.write(f'Dialogue: 0,{ts(a)},{ts(b)},{st},,0,0,0,,{tx}\n')
print(len(ev), 'events; total', T + FILM + END)
