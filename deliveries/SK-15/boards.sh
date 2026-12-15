#!/bin/bash
set -eu
for part in "$@"; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x480 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x286 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part.jpg
done
if [[ "$#" -eq 4 ]];then
 convert review/Half.png review/Open.png +append -resize 1260x -quality 85 review/Open.jpg
 for k in Scale Pantry Glaze Sleeping Mouth;do convert review/$k.png -quality 85 review/$k.jpg;done
 convert out/atlas/BaseColor.png out/atlas/ORM.png -resize '735x735>' +append -quality 85 review/Materials.jpg
fi
