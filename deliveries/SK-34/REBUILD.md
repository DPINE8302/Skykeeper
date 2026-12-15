# Rebuild a working copy • SK-34
Work in a duplicate extracted folder; the commands replace its outputs. Blender 4.3.2, Python 3 with NumPy, Pillow, SciPy, Matplotlib and, for the optional local diagnostic camera, a Linux C compiler and FFmpeg with DejaVu Sans. No add-on, paid service, network or live level data.

~~~bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 source/atlas.py
run () { blender -b --factory-startup -t 1 --python-exit-code 1 -P "$1" -- "${@:2}"; }
for id in BRG-04 BRG-07; do
  run source/build.py "$id"
  run source/check.py "$id"
  run source/reopen.py "$id"
done
run source/fit.py
python3 source/plates.py

for id in BRG-04 BRG-07; do
  run source/render.py "$id" hero 1184 8
  run source/render.py "$id" front,rear,side,soffit,detail,wire 976 5
done
run source/context.py BRG-04 context,reader,terminal,top 1200 7

mkdir -p qa_local
cc -O3 -shared -fPIC source/walk.c -lm -o qa_local/walk.so
python3 source/walk.py qa_local
~~~

The render stages need EEVEE support and a working graphics context. Camera study output is qa_local/Bench-path.mp4. Keep the two archive models as separate masters; creating three instances in the fixture does not change either source. Compare measured coordinates and topology rather than byte hashes of a later Blender rebuild. Archived hashes apply to the provided bytes only.
