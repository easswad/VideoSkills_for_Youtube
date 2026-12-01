#!/usr/bin/env bash
# Join finished clips with 0.3 s dissolves. All inputs must share size/fps (run finish_clip.sh first).
# usage: join_clips.sh out.mp4 clip1.mp4 clip2.mp4 [...]
set -euo pipefail
OUT="$1"; shift
XF=0.3
if [ "$#" -eq 1 ]; then cp "$1" "$OUT"; exit 0; fi
inputs=(); for f in "$@"; do inputs+=(-i "$f"); done
graph=""; prev="[0:v]"; offset=0
for ((i=1; i<$#; i++)); do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "${@:i:1}")
  offset=$(python3 -c "print(round($offset + $d - $XF, 3))")
  graph+="${prev}[$i:v]xfade=transition=fade:duration=${XF}:offset=${offset}[v$i];"
  prev="[v$i]"
done
ffmpeg -y -v error "${inputs[@]}" -filter_complex "${graph%;}" -map "$prev" \
  -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p -r 30 -movflags +faststart "$OUT"
echo "$OUT"
