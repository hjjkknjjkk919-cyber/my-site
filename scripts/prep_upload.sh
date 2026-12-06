#!/usr/bin/env bash
# Копия ролика для загрузки: без метаданных (теги, encoder, даты, главы), ≤ 50 МБ.
# Использование: scripts/prep_upload.sh <in.mp4> <out.mp4>
set -euo pipefail
ffmpeg -v error -y -i "$1" -map 0:v:0 -map 0:a:0 -map_metadata -1 -map_chapters -1 \
  -c:v libx264 -crf 25 -preset medium -pix_fmt yuv420p -c:a aac -b:a 160k \
  -fflags +bitexact -flags:v +bitexact -flags:a +bitexact -movflags +faststart "$2"
ffprobe -v error -show_entries format_tags:stream_tags -of compact "$2" | grep -v "handler_name\|vendor_id\|language" || true
