import subprocess, json
W='animeworkF/shots'
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p]))
picks=[(11,0.30),(13,0.45),(14,0.45),(41,0.33),(19,0.45),(27,0.30),(29,0.55),(39,0.55),(48,0.16)]
L, X = 2.35, 0.15
inp, fl = [], []
for i,(s,f) in enumerate(picks):
    p=f'{W}/{s:02d}.mp4'; st=max(0.0, min(dur(p)-L-0.05, dur(p)*f))
    inp += ['-ss', f'{st:.3f}', '-t', f'{L:.3f}', '-i', p]
    zx = '1.0+0.06*t/%.2f' % L
    fl.append(f'[{i}:v]fps=60,scale=w=1920*({zx}):h=-1:eval=frame,crop=1920:1080,setsar=1,'
              f'eq=contrast=1.10:saturation=0.85:brightness=-0.03,format=yuv420p,setpts=PTS-STARTPTS[c{i}]')
last='c0'; off=0.0
for i in range(1,len(picks)):
    off += L - X
    fl.append(f'[{last}][c{i}]xfade=transition=fadewhite:duration={X}:offset={off:.3f}[x{i}]'); last=f'x{i}'
T = off + L
fl.append(f'[{last}]vignette=PI/4.5,drawbox=x=0:y=0:w=iw:h=118:color=black:t=fill,drawbox=x=0:y=ih-118:w=iw:h=118:color=black:t=fill,'
          f'fade=t=in:st=0:d=0.6,fade=t=out:st={T-0.7:.3f}:d=0.7[v]')
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fl),'-map','[v]','-r','60',
                '-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','final/intro_v.mp4'],check=True)
print('intro video', T)
# sound: music + low booms on the titles + whooshes before them
boom = "aevalsrc='0.9*sin(2*PI*(38+55*exp(-5*t))*t)*exp(-1.6*t)':s=48000:d=3.0"
whoosh = "anoisesrc=d=1.0:c=pink:a=0.6:r=48000,afade=t=in:d=0.85:curve=exp,afade=t=out:st=0.85:d=0.15,highpass=f=300,lowpass=f=5000"
hits=[1.0, 9.2, 17.0]
inp=['-ss','58','-t',f'{T+1:.2f}','-i','music/bg.mp3']
fl=[f'[0:a]aresample=48000,volume=0.75,afade=t=in:d=1.2,afade=t=out:st={T-1.3:.2f}:d=1.3[m]']
n=1
for k,h in enumerate(hits):
    fl.append(f'{boom},adelay={int(h*1000)}|{int(h*1000)},apad=whole_dur={T:.2f}[b{k}]')
    fl.append(f'{whoosh},adelay={int((h-0.95)*1000)},apad=whole_dur={T:.2f}[w{k}]')
mix='[m]'+''.join(f'[b{k}][w{k}]' for k in range(len(hits)))
fl.append(f'{mix}amix=inputs={1+2*len(hits)}:normalize=0:duration=first,atrim=0:{T:.3f},alimiter=limit=0.9[a]')
subprocess.run(['ffmpeg','-y','-v','error',*inp,'-filter_complex',';'.join(fl),'-map','[a]','-ac','2','-c:a','pcm_s16le','final/intro_a.wav'],check=True)
json.dump({'T':T,'hits':hits},open('final/intro.json','w'))
print('ok')
