# bash sheet.sh "0,30,60" [columns] [scale] : quick stills of the scene without captions -> sheet.png
rm -rf pv; mkdir pv; node prev.js "$1" pv ${3:-0.4} && montage pv/*.png -tile ${2:-4}x -geometry +4+4 -background '#303' sheet.png
