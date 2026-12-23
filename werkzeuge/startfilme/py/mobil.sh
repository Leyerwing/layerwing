#!/bin/bash
# Fassungen für Handys: aus dem großen Film den Ausschnitt nehmen, den das Handy zeigt.  mobil.sh spiel,fluegel,buehne,schluss
# Braucht ffmpeg mit libx265 und libx264 und die fertigen Filme in images/film
cd "${LW_FILM:-$(dirname "$0")/../../../images/film}" || exit 1
h(){ ffmpeg -v error -y -i "$1" -vf "$2,format=yuv420p10le" -an -c:v libx265 -preset medium -crf $4 -x265-params "keyint=120:min-keyint=60:bframes=4:aq-mode=3:log-level=error:colorprim=bt709:transfer=bt709:colormatrix=bt709" -tag:v hvc1 -movflags +faststart -map_metadata -1 "$3" && ls -la "$3" | awk '{printf "%s %.2f MB\n",$9,$5/1e6}'; }
a(){ ffmpeg -v error -y -i "$1" -vf "$2,format=yuv420p" -an -c:v libx264 -profile:v high -preset slow -crf $4 -g 120 -bf 2 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart -map_metadata -1 "$3" && ls -la "$3" | awk '{printf "%s %.2f MB\n",$9,$5/1e6}'; }
for n in ${1//,/ }; do case $n in
 spiel) h spiel-2560.mp4 "crop=2304:1440:128:0,scale=1296:810:flags=lanczos" spiel-mobil-1296.mp4 25; a spiel-2560.mp4 "crop=2304:1440:128:0,scale=1080:676:flags=lanczos" spiel-mobil-1080-avc.mp4 24;;
 fluegel) h fluegel-2560.mp4 "scale=1600:900:flags=lanczos" fluegel-1600.mp4 22;;
 buehne) h buehne-1920.mp4 "crop=1600:1200:160:0,scale=1296:972:flags=lanczos" buehne-mobil-1296.mp4 24; a buehne-1920.mp4 "crop=1600:1200:160:0,scale=1080:810:flags=lanczos" buehne-mobil-1080-avc.mp4 23;;
 schluss) h schluss-2560.mp4 "crop=1440:1440:1086:0,scale=1296:1296:flags=lanczos" schluss-mobil-1296.mp4 24; a schluss-2560.mp4 "crop=1440:1440:1086:0,scale=1080:1080:flags=lanczos" schluss-mobil-1080-avc.mp4 23;;
esac; done
