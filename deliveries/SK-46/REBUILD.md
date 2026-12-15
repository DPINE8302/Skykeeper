# Rebuild a working copy • SK-46
Keep the original archive immutable. Work inside an extracted copy. Blender 4.3.2, Python with NumPy, SciPy, Pillow and Matplotlib. Hardware or software EEVEE graphics context required for the stills, plus a Linux C compiler, FFmpeg and DejaVu Sans for the optional camera diagnostic. Nothing requires private credentials, paid assets or a live site.

~~~bash
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 source/grain.py
run () { blender -b --factory-startup -t 1 --python-exit-code 1 -P "$1" -- "${@:2}"; }
for id in QUA-05 QUA-10; do
  run source/build.py "$id"
  run source/check.py "$id"
  run source/reopen.py "$id"
  run source/render.py "$id" hero 888 8
  run source/render.py "$id" front,rear,side,detail,brass,wire 742 5
done
run source/fit.py
python3 source/plates.py
run source/context.py QUA-05 context,load 1104 7
run source/context.py QUA-05 mast,hand,top 1104 6
mkdir -p qa_local
cc -O3 -shared -fPIC source/walk.c -lm -o qa_local/walk.so
python3 source/walk.py qa_local
~~~

The optional camera writes qa_local/Cargo-path.mp4. For a separate native 1600 px studio output use hero 1280 6 instead. Local Blender builds may serialize slightly different bytes after regeneration. SHA256SUMS.txt covers the supplied originals.
