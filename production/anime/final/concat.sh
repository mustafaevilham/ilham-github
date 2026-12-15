cd /tmp/claude-0/s/320426019505/scratchpad
ffmpeg -v error -y -i final/intro_v.mp4 -i anime_film_full.mp4 -i final/end_v.mp4 -i final/intro_a.wav -i final/end_a.wav \
 -filter_complex "[0:v]fps=120,setsar=1[v0];[1:v]fps=120,setsar=1[v1];[2:v]fps=120,setsar=1[v2];[v0][v1][v2]concat=n=3:v=1:a=0,ass=final/film.ass[v];\
[3:a]aresample=48000,aformat=channel_layouts=stereo[a0];[1:a]aresample=48000,aformat=channel_layouts=stereo[a1];[4:a]aresample=48000,aformat=channel_layouts=stereo[a2];\
[a0][a1][a2]concat=n=3:v=0:a=1,loudnorm=I=-15:TP=-1.5:LRA=11[a]" \
 -map "[v]" -map "[a]" -c:v libx264 -preset medium -crf 24 -maxrate 6500k -bufsize 13M -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
 /home/user/ilham-github/production/preview/The_Friend_of_God_anime.mp4
