#!/usr/bin/env bash
# Finish one raw Wan clip to the OpenArt sample spec: 720x1280, 30 fps, exactly 5 s, H.264.
# usage: finish_clip.sh in.mp4 out.mp4 [seconds=5]
set -euo pipefail
IN="$1"; OUT="$2"; DUR="${3:-5}"
ffmpeg -y -v error -i "$IN" -an -vf "\
scale=720:1280:force_original_aspect_ratio=increase:flags=lanczos,crop=720:1280,\
minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,\
tpad=stop_mode=clone:stop_duration=${DUR},trim=duration=${DUR},setpts=PTS-STARTPTS,format=yuv420p" \
  -r 30 -c:v libx264 -preset slow -crf 18 -movflags +faststart "$OUT"
echo "$OUT"
