# Edit for video 1

How the finished video is built from the voice files and images. Run from this folder.

0. `python3 voicefix.py BUILD` evens out the pauses in the voice (at least 0.4 s between sentences,
   0.8 s between paragraphs) without touching any words, and moves the word times to match.
1. `python3 graphics.py BUILD` makes the maps, title card, text cards and end screen.
   It needs Natural Earth 110m country outlines (public domain) in `BUILD/ne/`.
2. `python3 timeline.py BUILD` places every picture on the word it illustrates
   (word times come from `data/align_0N.json`, made by `data/align.py` with pocketsphinx),
   adds date stamps and chapter titles, and writes `../subtitles.en.srt` and `../chapters.txt`.
3. `python3 render.py BUILD` draws the frames (Ken Burns moves, dissolves, overlays) and encodes them.
4. `python3 audio.py BUILD` levels the six voice files to the same loudness and adds a soft synthesised
   boom on the title and chapter starts. No music.
5. Mux: `ffmpeg -i BUILD/video_only.mp4 -i BUILD/master.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart out.mp4`

To swap in a redone image, save it as `media/images/NN_KKK.jpg` and run steps 2 to 5 again.
Where an image is still missing, `timeline.py` shows a map or text card (`PLACEHOLDER`) or holds the picture before it.
