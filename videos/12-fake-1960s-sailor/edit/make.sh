#!/bin/bash
# Video 12, from the recordings to the finished file.   make.sh STAGE BUILD_DIR FILM_DIR SET_DIR
#   get      the films (get_film.py) and the speech model
#   set      the diner counter: textures, Blender pictures (54 pictures, about 90 minutes on 4 cores), plates. BLENDER_PY is a python that has the bpy module
#   voice    media/audio/01.mp3 ... 06.mp3: differences with the script, time of every word, shot list with its warnings, hidden cuts, flashes, slips that go too soon
#   render   picture (about 20 minutes on 4 cores) with the sound program beside it
#   check    four moments of every shot (BUILD_DIR/look_*.jpg), flashes, black or frozen picture, loudness of every sound
#   final    two passes, right HD colours, about 295 MB (about 18 minutes)
set -e
E="$(cd "$(dirname "$0")" && pwd)"; V="$(dirname "$E")"; B="$(mkdir -p "$2" && cd "$2" && pwd)"; export FILM_DIR="$3" SET_DIR="${4:-$E/set/plates}" PYTHONDONTWRITEBYTECODE=1; cd "$E"
case "$1" in
get) python3 get_film.py "$3"; bash check/get_model.sh "$B/moonshine" ;;
set) mkdir -p "$B/set/final"; python3 set/textures.py "$B/set" "$E/fonts"; (cd "$B" && THREADS=4 "${BLENDER_PY:-python3}" -B "$E/set/diner.py" "$E/set/jobs.json" set set/final); python3 set/plates.py "$B/set/final" "$SET_DIR" ;;
voice)
  for p in 1 2 3 4 5 6; do echo $p; done | xargs -P 2 -I{} sh -c 'python3 check/hear.py "$1/media/audio/0$3.mp3" "$1/voiceover_parts/0$3 "*.txt "$2/moonshine" > "$2/hear_0$3.txt" 2>&1' _ "$V" "$B" {}
  cat "$B"/hear_0?.txt; python3 data/align.py "$B"
  python3 timeline12.py; python3 check/incuts.py "$E"; python3 check/flashall.py "$E" "$B" | grep -v '^  repaired'; python3 check/hold.py "$E" | head -n 6 ;;
render) python3 audio12.py "$B" > "$B/audio.log" 2>&1 & python3 render12.py "$B" --jobs 4 > "$B/render.log" 2>&1; wait; tail -n 1 "$B/audio.log" "$B/render.log"; ls -l "$B/video12_silent.mp4" "$B/video12_mix.wav" ;;
check)
  python3 check/strip.py "$E" "$B" look_a 0 96 & python3 check/strip.py "$E" "$B" look_b 96 999 & wait
  python3 check/flash.py "$B/video12_silent.mp4" & python3 check/spots.py "$B/video12_silent.mp4" & wait
  python3 check/levels.py "$E" "$B" ;;
final)
  cd "$B"; O=Video12_9_Questions_Fake_Sailor_final.mp4; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video12_silent.mp4); R=$(python3 -c "print(int(min(4200, 295*8*1000/$D - 192)))")
  F="zscale=matrixin=170m:rangein=limited:matrix=709:range=limited,format=yuv420p"; X="-c:v libx264 -preset slow -b:v ${R}k -maxrate 7500k -bufsize 12000k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; echo "length $D s, $R kb/s, start $(date +%T)"
  ffmpeg -nostdin -v error -y -i video12_silent.mp4 -vf "$F" $X -pass 1 -passlogfile p12 -an -f mp4 /dev/null; echo "pass 1 done $(date +%T)"
  ffmpeg -nostdin -v error -y -i video12_silent.mp4 -i video12_mix.wav -map 0:v -map 1:a -vf "$F" $X -pass 2 -passlogfile p12 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"
  ls -l "$O"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,color_space,bit_rate -of compact "$O"; echo "done $(date +%T)" ;;
*) sed -n 2,9p "$0" ;;
esac
