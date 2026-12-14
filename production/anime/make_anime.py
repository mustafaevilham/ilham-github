"""Build the anime film: narration timing -> shot plan -> Blender renders of 3D anime
characters over the location pictures (anime/shots.py) -> edit with transitions, flashback
treatment, background music and narration.

usage: python make_anime.py VOICE_DIR WORK_DIR OUT.mp4 --blender-python PY
          [--scenes 1-17] [--music MUSIC.wav] [--res 1920x1080] [--fps 120]

VOICE_DIR: s01.wav ... s17.wav (one narration file per scene)
"""
import argparse, hashlib, json, os, re, subprocess, sys, time

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flow')
ANIME = os.path.dirname(os.path.abspath(__file__))
ANIME_VERSION = 1
SCENE_SHOTS = {1: (1, 3), 2: (4, 5), 3: (6, 7), 4: (8, 10), 5: (11, 13), 6: (14, 16), 7: (17, 19),
               8: (20, 22), 9: (23, 25), 10: (26, 28), 11: (29, 31), 12: (32, 35), 13: (36, 39),
               14: (40, 42), 15: (43, 47), 16: (48, 53), 17: (54, 60)}
MEMORY = {31, 34, 35, 36, 37, 38, 39, 41, 42, 44, 49, 50, 51, 52}
NIGHT = {34, 35, 36, 38, 42, 51, 52}
# camera move per shot (chosen to suit the picture); default cycles through the list
MOVES = {1: 'push_in', 2: 'push_in', 3: 'pan_right', 4: 'push_in', 5: 'push_in', 6: 'pan_right',
         7: 'push_in', 8: 'pull_out', 9: 'push_in', 10: 'pan_left', 11: 'pan_right', 12: 'push_in',
         13: 'push_in', 14: 'push_in', 15: 'pull_out', 16: 'push_in', 17: 'pan_right', 18: 'push_in',
         19: 'push_in', 20: 'push_in', 21: 'pan_left', 22: 'push_in', 29: 'push_in', 43: 'rise',
         45: 'pull_out', 47: 'rise', 53: 'push_in', 60: 'pull_out'}
# shots where the narrator is on screen and speaking: his mouth follows the narration
TALK = {1, 2, 3, 4, 54, 55, 57, 58, 59}
CYCLE = ['push_in', 'pan_right', 'pull_out', 'pan_left', 'orbit']
LEAD, GAP = 0.6, 0.9          # silence before the first line / between scenes (seconds)
XF, XF_MEM, XF_WHITE = 0.45, 0.9, 1.2


def run(cmd, **kw):
    print('+', ' '.join(map(str, cmd))[:300], flush=True)
    subprocess.run(cmd, check=True, **kw)


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                          '-of', 'csv=p=0', p]).decode())


def md_times():
    md = open(os.path.join(HERE, '..', 'image_prompts_3d.md'), encoding='utf-8').read()
    t = {}
    for m in re.finditer(r'\*\*(\d\d) · (\d+):(\d\d)–(\d+):(\d\d)', md):
        n, a1, a2, b1, b2 = map(int, m.groups())
        t[n] = (b1 * 60 + b2) - (a1 * 60 + a2)
    return t


def shot_hash(n):
    """changes when the code that draws shot n changes (shots.py function source + libs)."""
    import inspect
    sys.path.insert(0, ANIME)
    h = hashlib.sha1()
    # stage.py/shotkit.py are left out on purpose: a change there that moves a shot is
    # caught by deleting that shot's json (see the walkable check)
    for f in ('acting.py', 'character.py', 'props.py', 'cast.py', 'toon.py', 'compose.py', 'scene.py'):
        h.update(open(os.path.join(ANIME, f), 'rb').read())
    src = open(os.path.join(ANIME, 'shots.py')).read()
    m = re.search(rf'@shot\({n}\)\n(.*?)(?=\n@shot\(|\Z)', src, re.S)
    h.update((m.group(1) if m else src).encode())
    return h.hexdigest()[:12]


def find_frame(folder, n):
    for k in range(n, 0, -1):
        for ext in ('png', 'jpg', 'jpeg', 'webp'):
            p = os.path.join(folder, f'{k:02d}.{ext}')
            if os.path.exists(p):
                return p
    raise SystemExit(f'no frame for shot {n}')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('voice'); ap.add_argument('work'); ap.add_argument('out')
    ap.add_argument('--blender-python', required=True)
    ap.add_argument('--scenes', default='1-17'); ap.add_argument('--music')
    ap.add_argument('--res', default='1920x1080'); ap.add_argument('--fps', type=int, default=120)
    ap.add_argument('--samples', type=int, default=1)
    ap.add_argument('--render-fps', type=int, default=60,
                    help='Blender frame rate; each frame is shown twice in the 120 fps film')
    ap.add_argument('--render-only-until', type=float, default=0,
                    help='unix time: stop rendering new shots after this (resume later)')
    ap.add_argument('--lead', type=float, default=LEAD, help='silence before each scene (s)')
    ap.add_argument('--gap', type=float, default=GAP, help='silence after each scene (s)')
    o = ap.parse_args()
    a, b = map(int, o.scenes.split('-'))
    scenes = list(range(a, b + 1))
    os.makedirs(o.work, exist_ok=True)
    aud_dir = os.path.join(o.work, 'audio'); os.makedirs(aud_dir, exist_ok=True)
    shot_dir = os.path.join(o.work, 'shots'); os.makedirs(shot_dir, exist_ok=True)

    # 1. narration: shorten very long pauses, measure each scene
    plan, t = [], 0.0
    parts = []
    for s in scenes:
        src = os.path.join(o.voice, f's{s:02d}.wav')
        dst = os.path.join(aud_dir, f's{s:02d}.wav')
        if not os.path.exists(dst):
            run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-af',
                 'silenceremove=stop_periods=-1:stop_duration=1.1:stop_threshold=-42dB:stop_silence=0.9,'
                 'aresample=48000', '-ac', '1', dst])
        d = o.lead + dur(dst) + o.gap
        parts.append((dst, d))
        lo, hi = SCENE_SHOTS[s]
        mt = md_times()
        w = [mt.get(n, 8) for n in range(lo, hi + 1)]
        for i, n in enumerate(range(lo, hi + 1)):
            plan.append({'shot': n, 'scene': s, 'len': d * w[i] / sum(w)})
        t += d
    # narration track with lead-in / gaps
    concat = os.path.join(aud_dir, 'list.txt')
    with open(concat, 'w') as f:
        for p, d in parts:
            f.write(f"file '{os.path.abspath(p)}'\n")
    inputs, fl = [], []
    for i, (p, d) in enumerate(parts):
        inputs += ['-i', p]
        fl.append(f'[{i}]adelay={int(o.lead * 1000)},apad,atrim=0:{d:.4f}[a{i}]')
    fl.append(''.join(f'[a{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[n]')
    narr = os.path.join(aud_dir, 'narration.wav')
    run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fl), '-map', '[n]',
         '-ar', '48000', narr])
    total = sum(d for _, d in parts)

    # transitions: decide the fade type into each shot
    for i, p in enumerate(plan):
        prev = plan[i - 1]['shot'] if i else None
        n = p['shot']
        if prev is None:
            p['xin'] = ('fade', 0)
        elif prev == 5 and n == 6:
            p['xin'] = ('fadewhite', XF_WHITE)
        elif (n in MEMORY) != (prev in MEMORY):
            p['xin'] = ('fadewhite', XF_MEM)           # entering / leaving a memory
        elif p['scene'] != plan[i - 1]['scene']:
            p['xin'] = ('fadeblack', XF_MEM)
        else:
            p['xin'] = ('fade', XF)
    # each shot is rendered long enough to cover the overlap with the next one
    for i, p in enumerate(plan):
        nx = plan[i + 1]['xin'][1] if i + 1 < len(plan) else 0
        p['render_len'] = p['len'] + nx
    json.dump(plan, open(os.path.join(o.work, 'plan.json'), 'w'), indent=1)

    # 2. render each shot (anime: 3D characters over the location picture), compose, encode
    t0 = 0.0
    for p in plan:
        p['start'] = t0
        t0 += p['len']
    for p in plan:
        n = p['shot']
        mp4 = os.path.join(shot_dir, f'{n:02d}.mp4')
        key = os.path.join(shot_dir, f'{n:02d}.json')
        talk = n in TALK
        a_start = round(p['start'] - p['xin'][1], 3) if talk else None
        spec = {'len': round(p['render_len'], 3), 'res': o.res, 'fps': o.render_fps,
                'talk': talk, 'a_start': a_start, 'v': ANIME_VERSION,
                'src': shot_hash(n)}
        if os.path.exists(mp4) and os.path.exists(key) and json.load(open(key)) == spec:
            continue
        fr = os.path.join(shot_dir, f'f{n:02d}')
        if os.path.isdir(fr):
            for f in os.listdir(fr):
                os.remove(os.path.join(fr, f))
        os.makedirs(fr, exist_ok=True)
        cmd = [o.blender_python, os.path.join(ANIME, 'render_shot.py'), str(n), fr,
               f"{spec['len']:.3f}", '--fps', str(o.render_fps), '--res', o.res,
               '--samples', str(o.samples)]
        if talk:
            cmd += ['--audio', narr, '--audio-start', str(max(0.0, a_start))]
        run(cmd, stdout=subprocess.DEVNULL)
        run([sys.executable, os.path.join(ANIME, 'compose.py'), fr, mp4])
        json.dump(spec, open(key, 'w'))
        for f in os.listdir(fr):
            os.remove(os.path.join(fr, f))
        os.rmdir(fr)
        print(f'shot {n:02d} done', flush=True)
        if o.render_only_until and time.time() > o.render_only_until:
            print('time budget used; stopping before the edit', flush=True)
            return

    # 3. edit: chain xfades, then mix narration + music
    inputs, fl = [], []
    for p in plan:
        inputs += ['-i', os.path.join(shot_dir, f"{p['shot']:02d}.mp4")]
    last, off = '0:v', 0.0
    for i in range(1, len(plan)):
        off += plan[i - 1]['len']
        kind, d = plan[i]['xin']
        lab = f'v{i}'
        fl.append(f'[{last}][{i}:v]xfade=transition={kind}:duration={d:.3f}:offset={off - 0:.3f}[{lab}]')
        last = lab
    fl.append(f'[{last}]fade=t=in:st=0:d=1.2,fade=t=out:st={total - 2.0:.3f}:d=2.0,'
              f'trim=0:{total:.3f},setpts=PTS-STARTPTS[v]')
    ai = len(plan)
    inputs += ['-i', narr]
    if o.music:
        inputs += ['-stream_loop', '-1', '-i', o.music]
        fl.append(f'[{ai + 1}:a]atrim=0:{total:.3f},volume=0.16,afade=t=in:d=3,'
                  f'afade=t=out:st={total - 4:.3f}:d=4[m]')
        fl.append(f'[{ai}:a]asplit=2[n1][n2]')
        fl.append(f'[m][n1]sidechaincompress=threshold=0.05:ratio=4:attack=20:release=400[md]')
        fl.append(f'[n2][md]amix=inputs=2:duration=first:normalize=0[a]')
    else:
        fl.append(f'[{ai}:a]anull[a]')
    run(['ffmpeg', '-y', '-v', 'error', *inputs, '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', '[a]',
         '-r', str(o.fps), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', o.out])
    print('done', o.out, f'{total:.1f}s')


if __name__ == '__main__':
    main()
