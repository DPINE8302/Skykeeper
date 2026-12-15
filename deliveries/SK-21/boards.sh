#!/bin/bash
set -eu
for part in "$@"; do
 convert \( review/$part-beauty.png review/$part-wire.png -resize x480 +append \) \( review/$part-front.png review/$part-side.png review/$part-rear.png -resize x286 +append \) -background '#30353a' -gravity center -append -quality 85 review/$part.jpg
done

