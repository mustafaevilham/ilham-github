import json, re, subprocess
T = json.load(open('subs/texts.json'))
T['16'] = T['16'].replace('written one week before he died, the prayer leader read this.', 'written one week before he died:')
json.dump(T, open('subs/texts.json', 'w'), indent=1)
LEAD, GAP = 1.0, 3.0


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def gaps(p):
    o = subprocess.run(['ffmpeg', '-i', p, '-af', 'silencedetect=noise=-38dB:d=0.18', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([0-9.]+)', o)]
    en = [float(x) for x in re.findall(r'silence_end: ([0-9.]+)', o)]
    return list(zip(st, en + [dur(p)] * (len(st) - len(en))))


def chunks(text):
    out = []
    for s in re.split(r'(?<=[.?!:])\s+', text.strip()):
        if len(s) <= 84:
            out.append(s); continue
        parts, cur = [], ''
        for piece in re.split(r'(?<=,)\s+', s):
            if cur and len(cur) + len(piece) > 70:
                parts.append(cur); cur = piece
            else:
                cur = (cur + ' ' + piece).strip()
        parts.append(cur)
        out += parts
    return out


subs, t0 = [], 0.0
for s in range(1, 18):
    p = f'animeworkF/audio/s{s:02d}.wav'
    D = dur(p)
    g = gaps(p)
    sp0 = g[0][1] if g and g[0][0] < 0.05 else 0.0
    inner = [x for x in g if x[0] > sp0 + 0.2 and x[1] < D - 0.05]
    sp1 = g[-1][0] if g and g[-1][1] >= D - 0.05 else D
    inner = [x for x in inner if x[1] <= sp1]
    C = chunks(T[str(s)])
    L = [len(c) for c in C]
    cum = [sum(L[:i + 1]) / sum(L) for i in range(len(C))]
    exp = [sp0 + c * (sp1 - sp0) for c in cum[:-1]]
    N, M = len(exp), len(inner)
    # DP: choose N increasing gaps for N boundaries
    INF = 1e18
    best = [[INF] * (M + 1) for _ in range(N + 1)]
    back = [[-1] * (M + 1) for _ in range(N + 1)]
    for j in range(M + 1):
        best[0][j] = 0.0
    for i in range(1, N + 1):
        for j in range(i, M + 1):
            mid = (inner[j - 1][0] + inner[j - 1][1]) / 2
            c = (mid - exp[i - 1]) ** 2
            for k in range(i - 1, j):
                v = best[i - 1][k] + c
                if v < best[i][j]:
                    best[i][j], back[i][j] = v, k
    if N and M >= N:
        j = min(range(N, M + 1), key=lambda j: best[N][j])
        pick = []
        for i in range(N, 0, -1):
            pick.append(inner[j - 1]); j = back[i][j]
        pick.reverse()
    else:
        pick = [(e, e) for e in exp]
    starts = [sp0] + [x[1] for x in pick]
    ends = [x[0] for x in pick] + [sp1]
    for c, a, b in zip(C, starts, ends):
        subs.append((t0 + LEAD + a - 0.08, t0 + LEAD + b + 0.35, c))
    t0 += LEAD + D + GAP
# no overlaps
for i in range(len(subs) - 1):
    a, b, c = subs[i]
    subs[i] = (a, min(b, subs[i + 1][0] - 0.04), c)
json.dump(subs, open('subs/subs.json', 'w'), indent=0)
print(len(subs), 'lines, total', round(t0, 2))
for x in subs[:6] + subs[-4:]:
    print(round(x[0], 2), round(x[1], 2), x[2])
