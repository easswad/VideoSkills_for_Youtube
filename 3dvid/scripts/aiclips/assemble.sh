#!/usr/bin/env bash
# Join AI clips into a 1440x2560 / 30 fps silent picture track, cut to the voice's line starts.
# usage: assemble.sh out/clips cuts.txt out/picture.mp4
# cuts.txt: one line per shot "shotNN duration_seconds" (from voice/lines.json line starts).
set -euo pipefail
CLIPS=$1; CUTS=$2; OUT=$3; TMP=$(mktemp -d)
i=0
while read -r id dur; do
  [ -z "$id" ] && continue
  [[ "$id" =~ ^[0-9]{1,3}$ ]] || { echo "bad shot id '$id' (digits only)" >&2; exit 1; }
  [[ "$dur" =~ ^[0-9]+(\.[0-9]+)?$ ]] || { echo "bad duration '$dur' for shot $id" >&2; exit 1; }
  src="$CLIPS/shot$id.mp4"
  [ -f "$src" ] || { echo "missing clip $src" >&2; exit 1; }
  # trim to the cut, loop-hold the last frame if the clip is shorter, upscale, 30 fps
  ffmpeg -nostdin -v error -y -i "$src" -vf "fps=30,tpad=stop_mode=clone:stop_duration=$dur,trim=0:$dur,setpts=PTS-STARTPTS,scale=1440:2560:force_original_aspect_ratio=increase:flags=lanczos,crop=1440:2560,format=yuv420p" \
    -an -c:v libx264 -crf 16 -preset medium "$TMP/$(printf %03d $i).mp4"
  echo "file '$TMP/$(printf %03d $i).mp4'" >> "$TMP/list.txt"; i=$((i+1))
done < "$CUTS"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/list.txt" -c copy "$OUT"
echo "picture track: $OUT ($i shots)"
