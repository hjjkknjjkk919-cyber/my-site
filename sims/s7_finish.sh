#!/bin/bash
# Готовая сцена s2d07: сжатие со звуком → без метаданных → плавность и щелчки.   bash s7_finish.sh 05 [02 03 …]
cd "$(dirname "$0")" || exit 1; bad=0
for n in "$@"; do
  python3 shrink.py out/s2d07/s${n}_master.mp4 out/s2d07/s${n}_small.mp4 out/s2d07/s${n}.wav && python3 clean_meta.py out/s2d07/s${n}_small.mp4 out/s2d07/s2d07_part${n}.mp4 && python3 motion_check.py out/s2d07/s2d07_part${n}.mp4 && python3 aac_check.py out/s2d07/s2d07_part${n}.mp4 out/s2d07/s${n}.wav || { echo "СЦЕНА $n: есть замечания"; bad=1; }
done
echo "ГОТОВО, замечаний: $bad"; exit $bad
