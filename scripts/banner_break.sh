#!/usr/bin/env bash
# Рекламная пауза-вставка в готовый ролик без перерендера: в момент T кадр замирает (приглушён и размыт),
# поверх — баннер с хромакеем во всю ширину 1080, высота BH (по умолчанию 680), по центру, играет звук баннера; потом ролик продолжается.
# usage: scripts/banner_break.sh in.mp4 out.mp4 T banner.mp4
set -euo pipefail
IN="$1"; OUT="$2"; T="$3"; B="$4"
BD=$(ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 "$B")
# зелёные поля обрезаются (CROP=w:h:x:y контента), карточка растягивается на всю ширину 1080 и высоту BH
CROP="${CROP:-1884:841:18:93}"; BW=1080; BH="${BH:-680}"; BX=0; BY=$(( (1920-BH)/2 ))
ffmpeg -loglevel error -y -i "$IN" -i "$B" -filter_complex "
[0:v]trim=0:$T,setpts=PTS-STARTPTS[va];
[0:v]trim=start=$T,setpts=PTS-STARTPTS[vc];
[0:v]trim=start=$T:duration=0.04,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=$BD,trim=0:$BD,eq=brightness=-0.12:saturation=0.55,boxblur=6:1,fps=30[fr];
[1:v]fps=30,crop=$CROP,colorkey=0x00fd00:0.32:0.08,despill=type=green,scale=$BW:$BH,format=yuva420p[bn];
[fr][bn]overlay=$BX:$BY:shortest=1,format=yuv420p[vb];
[va][vb][vc]concat=n=3:v=1:a=0[v];
[0:a]atrim=0:$T,asetpts=PTS-STARTPTS[aa];
[0:a]atrim=start=$T,asetpts=PTS-STARTPTS[ac];
[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-2,apad,atrim=0:$BD[ab];
[aa]aresample=48000,aformat=channel_layouts=stereo[aa2];[ac]aresample=48000,aformat=channel_layouts=stereo[ac2];
[aa2][ab][ac2]concat=n=3:v=0:a=1,loudnorm=I=-14:TP=-2:LRA=11,alimiter=limit=0.79:level=false[a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 30 -c:a aac -b:a 192k -ar 48000 "$OUT"
