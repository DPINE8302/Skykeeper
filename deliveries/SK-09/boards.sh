#!/bin/bash
set -eu
for part in AGR-04 LMP-01; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x475 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x255 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part.jpg
done
convert review/Draw.png review/Scion.png -resize 780x -append -quality 84 review/BenchStudy.jpg

