#!/bin/bash
# Video 11, from the recordings to the finished file.   make.sh STAGE BUILD_DIR FILM_DIR
#   get      the Navy films (get_film.py) and the speech model
#   voice    media/audio/01.mp3 ... 06.mp3: differences with the script, time of every word, shot list with its warnings, length, captions that are gone too soon
#   render   picture (about 17 minutes on 4 cores) with the sound program beside it
#   check    four moments of every shot (BUILD_DIR/look_*.jpg), flashes, black or frozen picture, cuts inside a shot, loudness of every sound
#   final    two passes, right HD colours, about 295 MB (about 18 minutes)
# DRAFT=1 before the command uses the stand-in recordings of data/draft.
set -e
E="$(cd "$(dirname "$0")" && pwd)"; V="$(dirname "$E")"; B="$(mkdir -p "$2" && cd "$2" && pwd)"; export FILM_DIR="$3" PYTHONDONTWRITEBYTECODE=1; cd "$E"
case "$1" in
get) python3 get_film.py "$3"; bash check/get_model.sh "$B/moonshine" ;;
voice)
  ls "$V/voiceover_parts/" | sed 's/ .*//' | xargs -P 2 -I{} sh -c 'python3 check/hear.py "$1/media/audio/$3.mp3" "$1/voiceover_parts/$3 "*.txt "$2/moonshine" > "$2/hear_$3.txt" 2>&1' _ "$V" "$B" {}
  cat "$B"/hear_0?.txt
  printf '1 2\n3 4\n5 6\n' | xargs -P 3 -L 1 python3 data/align.py "$B"
  python3 timeline11.py; python3 check/incuts.py "$E"; python3 check/flashall.py "$E" "$B" | grep -v '^  repaired'
  echo "captions that stay the shortest after they are written out:"; python3 check/hold.py "$E" | head -n 5 ;;
render) python3 audio11.py "$B" > "$B/audio.log" 2>&1 & python3 render11.py "$B" --jobs 4 > "$B/render.log" 2>&1; wait; tail -n 1 "$B/audio.log" "$B/render.log"; ls -l "$B/video11_silent.mp4" "$B/video11_mix.wav" ;;
check)
  python3 check/strip.py "$E" "$B" look_a 0 90 & python3 check/strip.py "$E" "$B" look_b 90 999 & wait
  python3 check/flash.py "$B/video11_silent.mp4" & python3 check/spots.py "$B/video11_silent.mp4" & wait
  python3 check/levels.py "$E" "$B" ;;
final)
  cd "$B"; O=Video11_Why_Sailors_Feared_the_Chief_final.mp4; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video11_silent.mp4); R=$(python3 -c "print(int(min(4200, 295*8*1000/$D - 192)))")
  F="zscale=matrixin=170m:rangein=limited:matrix=709:range=limited,format=yuv420p"; X="-c:v libx264 -preset slow -b:v ${R}k -maxrate 7500k -bufsize 12000k -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; echo "length $D s, $R kb/s, start $(date +%T)"
  ffmpeg -nostdin -v error -y -i video11_silent.mp4 -vf "$F" $X -pass 1 -passlogfile p11 -an -f mp4 /dev/null; echo "pass 1 done $(date +%T)"
  ffmpeg -nostdin -v error -y -i video11_silent.mp4 -i video11_mix.wav -map 0:v -map 1:a -vf "$F" $X -pass 2 -passlogfile p11 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$O"
  ls -l "$O"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,color_space,bit_rate -of compact "$O"; echo "done $(date +%T)" ;;
*) sed -n 2,8p "$0" ;;
esac
