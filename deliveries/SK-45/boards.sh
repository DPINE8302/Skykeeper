#!/bin/bash
set -eu
for part in "$@"; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x480 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x286 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part-detail.jpg
done


if [[ -f review/Scale.png ]]; then
 for f in Scale Entry Basin Boot Hook; do
  convert review/$f.png -sampling-factor 4:2:0 -quality 88 review/$f.jpg
 done
 convert out/atlas/BaseColor.png out/atlas/ORM.png -resize '720x720>' +append -quality 86 review/Materials.jpg
fi
if [[ -f review/Walk03.png ]]; then
 convert \( review/Walk01.png review/Walk02.png +append \) \( review/Walk03.png review/Walk04.png +append \) -append -quality 84 review/Walk.jpg
fi

