# Rebuild SK-40
Use an extracted working copy and keep the original immutable. The two models here are independent. Their images use no paid service, network, live scene or water. To repeat the optional cross-package integration checks, also extract SK-34-v001.zip from the previous order next to this directory as SK-34. Its exact BRG-07 GLBs are compared by digest. They are not duplicated in this delivery.

Needs Blender 4.3.2, Python 3 with NumPy, Pillow, SciPy and Matplotlib, an EEVEE-capable graphics context, and optionally a Linux C compiler, FFmpeg and DejaVu Sans for the camera study.

~~~bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 source/atlas.py
run () { blender -b --factory-startup -t 1 --python-exit-code 1 -P "$1" -- "${@:2}"; }
for id in BRG-11 BRG-12; do
  run source/build.py "$id"
  run source/check.py "$id"
  run source/reopen.py "$id"
  run source/render.py "$id" hero 1184 8
  run source/render.py "$id" front,rear,side,soffit,detail,wire 976 5
done
# Optional pairing with the previous order:
PREV=../SK-34/models
run source/fit.py "$PREV"
python3 source/plates.py
python3 source/underside.py
run source/context.py BRG-11 context,terminal,reader,top,side 1056 5 "$PREV"
mkdir -p qa_local
cc -O3 -shared -fPIC source/walk.c -lm -o qa_local/walk.so
python3 source/walk.py qa_local "$PREV"
~~~

Compare measured coordinates, topology and UV density on rebuild rather than expecting identical bytes from a new editing session. SHA256SUMS.txt applies only to the original archive contents. The optional camera writes qa_local/Reach-path.mp4. It is a geometry diagnostic, not a native playthrough.
