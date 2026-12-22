#!/bin/bash
# Части s2d02 для отправки: одни настройки у всех — потом склеиваются копией, без пересжатия.
#   bash enc_deliver.sh m02_katana m03_press          — обычное качество → out/s2d02/deliver/<имя>.mp4
#   B=0.72 bash enc_deliver.sh m05_gear …             — та же шапка потока, но меньше бит → out/s2d02/deliver/small/<имя>.mp4
# Сборка (build_s2d02.py) сама берёт small/, если он есть. Предел отправки файла — 400 МБ (замерено 22.12.2026).
D="$(cd "$(dirname "$0")" && pwd)/out/s2d02"; mkdir -p "$D/deliver/small"
one() {
  src="$D/v3/$1.mp4.v.mp4"; out="$D/deliver/$1"; z=()
  if [ -n "$B" ]; then [ -f "$src" ] && [ "$1" != m01_trap ] || src="$D/deliver/$1.mp4"; out="$D/deliver/small/$1"; z=(-x264-params "zones=0,1000000,b=$B"); fi
  ffmpeg -y -loglevel error -i "$src" -an -c:v libx264 -preset fast -refs 3 -crf 22.6 "${z[@]}" -pix_fmt yuv420p -video_track_timescale 15360 "$out.tmp.mp4" && mv "$out.tmp.mp4" "$out.mp4" && echo "$1 $(stat -c %s "$out.mp4")"
}
export -f one; export D B; printf '%s\n' "$@" | xargs -P "${P:-1}" -I{} bash -c 'one {}'
