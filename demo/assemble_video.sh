#!/usr/bin/env bash
# Assemble the Long Tail demo video: render narration (Edge TTS, Gemini fallback),
# then join the 8 slides with their narration segments. Output: demo_video.mp4
# Run from ~/workspace/longtail-agent/demo. Requires network egress for TTS.
set -u
cd "$(dirname "$0")"
LOG=assemble.log
echo "=== assemble started $(date -u +%FT%TZ) ===" | tee "$LOG"

TTS_DIR=tts
mkdir -p "$TTS_DIR" segments
export GEMINI_API_KEY=$(grep GEMINI_API_KEY ~/.gemini/keys.env 2>/dev/null | cut -d= -f2)

render_one() {
  local id="$1" text="$2"
  local mp3="$TTS_DIR/p$id.mp3" wav="$TTS_DIR/p$id.wav"
  [ -s "$mp3" ] && { echo "p$id already rendered"; return 0; }
  # Edge TTS, 3 attempts
  for a in 1 2 3; do
    ~/workspace/edge-tts-venv/bin/python ~/workspace/edge_tts_ws.py "$text" en-US-AriaNeural "$mp3" 2>/dev/null
    [ -s "$mp3" ] && { echo "p$id via Edge TTS (attempt $a)"; return 0; }
    sleep 8
  done
  # Gemini TTS fallback, 2 attempts
  for a in 1 2; do
    ~/workspace/tools/bin/gemini-api tts "$text" --voice Kore \
      --style "calm, confident demo narration" --out "$wav" >/dev/null 2>&1
    if [ -s "$wav" ]; then
      ffmpeg -v error -y -i "$wav" -codec:a libmp3lame -q:a 4 "$mp3" && rm -f "$wav"
      [ -s "$mp3" ] && { echo "p$id via Gemini TTS (attempt $a)"; return 0; }
    fi
    sleep 10
  done
  echo "p$id FAILED to render" | tee -a "$LOG"
  return 1
}

fail=0
while IFS='|' read -r id text; do
  render_one "${id#P}" "$text" || fail=1
done < "$TTS_DIR/paras.txt"
[ "$fail" -eq 1 ] && { echo "NARRATION FAILED — see log" | tee -a "$LOG"; exit 1; }

# Durations
declare -a DUR
total=0
for i in 1 2 3 4 5 6 7; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$TTS_DIR/p$i.mp3")
  DUR[$i]=$(python3 -c "print(round(float('$d') + 0.4, 2))")
  total=$(python3 -c "print(round($total + ${DUR[$i]}, 2))")
done
# End card: silent 3s hold after narration ends (no audio replay)
DUR[8]=3.0
total=$(python3 -c "print(round($total + ${DUR[8]}, 2))")
echo "segment durations: ${DUR[*]}  total ~${total}s" | tee -a "$LOG"
python3 -c "import sys; sys.exit(0 if $total <= 180 else 1)" || { echo "TOTAL $total > 180s — too long" | tee -a "$LOG"; exit 1; }

# Build segments: slides 1-7 with p1..p7 audio; slide 8 reuses p7 audio + silence tail
SLIDES=(s1_pain s2_command s3_layers s4_memo s5_figures s6_security s7_risk s8_endcard)
for f in "${SLIDES[@]}"; do
  [ -f "slides/$f.png" ] || { echo "MISSING SLIDE slides/$f.png" | tee -a "$LOG"; exit 1; }
done
for i in 1 2 3 4 5 6 7; do
  ffmpeg -v error -y -loop 1 -framerate 30 -t "${DUR[$i]}" -i "slides/${SLIDES[$((i-1))]}.png" -i "$TTS_DIR/p$i.mp3" \
    -filter_complex "[1:a]apad,atrim=0:${DUR[$i]}[a]" -map 0:v -map "[a]" -t "${DUR[$i]}" \
    -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -ar 48000 -ac 2 -b:a 128k "segments/seg$i.mp4" \
    || { echo "SEGMENT $i FAILED" | tee -a "$LOG"; exit 1; }
done
ffmpeg -v error -y -loop 1 -framerate 30 -t "${DUR[8]}" -i slides/s8_endcard.png \
  -f lavfi -t "${DUR[8]}" -i anullsrc=r=48000:cl=stereo \
  -map 0:v -map 1:a -t "${DUR[8]}" \
  -c:v libx264 -pix_fmt yuv420p -r 30 -c:a aac -ar 48000 -ac 2 -b:a 128k segments/seg8.mp4 \
  || { echo "SEGMENT 8 FAILED" | tee -a "$LOG"; exit 1; }

printf "file 'seg1.mp4'\nfile 'seg2.mp4'\nfile 'seg3.mp4'\nfile 'seg4.mp4'\nfile 'seg5.mp4'\nfile 'seg6.mp4'\nfile 'seg7.mp4'\nfile 'seg8.mp4'\n" > segments/list.txt
ffmpeg -v error -y -f concat -safe 0 -i segments/list.txt -c copy demo_video.mp4
ffprobe -v error -show_entries format=duration,size -of default=nw=1 demo_video.mp4 | tee -a "$LOG"
echo "=== assemble done: demo_video.mp4 ===" | tee -a "$LOG"
