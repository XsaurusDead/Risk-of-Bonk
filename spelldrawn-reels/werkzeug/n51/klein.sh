#!/bin/bash
# klein.sh <nr>_<p>: kleine Vorschau für die Übersichtsseite, erst fertig rechnen, dann umbenennen
q=out/$1.mp4; z=seite/v/$1
[ -f "$q" ] && [ -f "out/$1_cover.jpg" ] || exit 0
[ "$z.mp4" -nt "$q" ] && [ -f "$z.jpg" ] && exit 0
ffprobe -v error "$q" >/dev/null 2>&1 || exit 0
nice ffmpeg -v error -y -i "$q" -vf scale=360:640 -c:v libx264 -crf 33 -preset veryfast -threads 1 -pix_fmt yuv420p -c:a aac -b:a 96k -movflags +faststart "$z.neu.mp4" && ffmpeg -v error -y -i "out/$1_cover.jpg" -vf scale=360:-1 -q:v 4 "$z.jpg" && mv "$z.neu.mp4" "$z.mp4" && touch "$z.mp4"
