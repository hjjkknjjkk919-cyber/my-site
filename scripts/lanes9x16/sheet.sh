#!/bin/bash
# contact sheet via ffmpeg only: sheet.sh <prefix> <out.jpg> t1,t2,...  (6 per row, 200px tiles)
pre=$1; out=$2; IFS=, read -ra T <<< "$3"; n=${#T[@]}; ins=(); fc=""; lay=""; lbl=""
for k in "${!T[@]}"; do ins+=(-i "${pre}_${T[$k]}.png"); fc+="[$k:v]scale=200:356[v$k];"; lay+="${lay:+|}$(( (k%6)*200 ))_$(( (k/6)*356 ))"; lbl+="[v$k]"; done
ffmpeg -v error -y "${ins[@]}" -filter_complex "${fc}${lbl}xstack=inputs=$n:layout=$lay[o]" -map "[o]" -frames:v 1 -q:v 5 "$out"
