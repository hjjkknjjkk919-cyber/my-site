#!/bin/bash
# Рендер сцен s2d09 по очереди в фоне: bash s9_queue.sh s9_rose:09 s9_cuts:11 …  (замок общий, поэтому ядра не перегружены)
cd "$(dirname "$0")"; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1
for v in "$@"; do m=${v%%:*}; n=${v##*:}; flock /tmp/s9_queue.lock python3 "$m.py" render > "out/s2d09/r$n.log" 2>&1; done
