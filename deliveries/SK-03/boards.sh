#!/bin/bash
set -eu
cd "$(dirname "$0")"
for part in AGR-01 AGR-02 AGR-03; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x554 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x376 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part.jpg
done
convert review/LOD{0,1,2}.png +append -resize 1610x -quality 82 review/LOD.jpg
convert review/transfer-{0,73,87}.png +append -resize 1450x -quality 84 review/Transfer.jpg
convert review/turn-{0,1,2}.png +append -resize 1450x -quality 84 review/Press-motion.jpg
for name in Scale Workshop Perspective;do convert review/$name.png -resize '1300x>' -quality 86 review/$name.jpg;done
convert review/door-pass.png -quality 84 review/Door.jpg
convert review/harvest.png -quality 85 review/Harvest.jpg
convert out/atlas/BaseColor.png out/atlas/ORM.png -resize 1000x -append -quality 86 review/Materials.jpg

