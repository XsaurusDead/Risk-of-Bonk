# neuton.sh <nr>: neuen Ton (out/<nr>.wav) in die drei fertigen Fassungen setzen, Bild bleibt
cd /tmp/reelwerkstatt/n51;for n in "$@";do for p in i t y;do (ffmpeg -v error -y -i out/${n}_$p.mp4 -i out/$n.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart out/x_${n}_$p.mp4 && mv out/x_${n}_$p.mp4 out/${n}_$p.mp4) & done;wait;./pruef3.sh $n;done
