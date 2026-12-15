#!/bin/bash
set -eu
for part in AGR-04 LMP-01; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x475 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x255 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part.jpg
done
convert review/Draw.png review/Scion.png -resize 780x -append -quality 84 review/BenchStudy.jpg

convert review/Context.png -gravity center -crop 872x832+0+0 +repage -quality 85 review/Context.jpg
convert review/Scale.png -quality 85 review/Scale.jpg
convert review/Clue.png review/Unlit.png -resize 786x -append -quality 84 review/Light.jpg
convert review/LOD{0,1,2}.png +append -resize 1450x -quality 85 review/LOD.jpg
convert out/atlas/BaseColor.png out/atlas/ORM.png -resize 900x -append -quality 84 review/Materials.jpg
