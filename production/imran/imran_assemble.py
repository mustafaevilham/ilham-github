import json, subprocess
S = '/tmp/claude-0/s/320426019505/scratchpad/imran'
segs = json.load(open(f'{S}/segs.json'))
X = 0.8
inp, fl = [], []
for k in range(len(segs)):
    inp += ['-i', f'{S}/clips/{k:02d}.mp4']
last = '0:v'
for k in range(1, len(segs)):
    off = segs[k][0] / 30
    fl.append(f'[{last}][{k}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{k}]')
    last = f'v{k}'
fl.append(f'[{last}]trim=0:540,setpts=PTS-STARTPTS,fade=t=in:d=1.0,fade=t=out:st=538.5:d=1.5,format=yuv420p[v]')
subprocess.run(['ffmpeg', '-y', '-v', 'error', *inp, '-i', f'{S}/soundtrack_n.wav', '-i', f'{S}/subs.srt',
                '-filter_complex', ';'.join(fl), '-map', '[v]', '-map', f'{len(segs)}:a', '-map', f'{len(segs)+1}:s',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-r', '30', '-c:a', 'aac', '-b:a', '192k',
                '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-movflags', '+faststart', '-t', '540',
                f'{S}/Baby_Imran_and_Dino.mp4'], check=True)
print('assembled')
