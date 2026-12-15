# Local rebuild • SK-22
Use a working copy. Commands overwrite derived sources and proof in that copy. Requires Blender 4.3.2, Python 3 with NumPy, Pillow, SciPy and Matplotlib; CC, FFmpeg and DejaVu Sans for the optional camera projection. Working directory is the extracted folder containing this file. No downloads or plugins are required by these scripts.

~~~sh
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 source/atlas.py
run () { blender -b --factory-startup -t 1 --python-exit-code 1 -P "$1" -- "${@:2}"; }
for id in AGR-09 AGR-10; do
  run source/build.py "$id"
  run source/check.py "$id"
  run source/reopen.py "$id"
done
run source/fit.py
python3 source/plates.py

for id in AGR-09 AGR-10; do
  run source/render.py "$id" hero 1328 10
  modes=front,rear,side,detail
  if [ "$id" = AGR-10 ]; then modes=$modes,invert; fi
  run source/render.py "$id" "$modes,wire" 1000 6
done

mkdir -p qa_local
cc -O3 -shared -fPIC source/walk.c -lm -o qa_local/walk.so
python3 source/walk.py qa_local
~~~

Use Bash and a supported EEVEE graphics context. A software rasterizer may take several minutes for the orchard. The independent C viewport helper targets Linux, like the cloud run. The projection in qa_local/Lane-path.mp4 is the nine-second camera study. No library or executable included. Compare rendered geometry rather than binary timestamps in regenerated exports.

To reproduce the orchard composition, supply Fern’s own SK-05 v001 TRE-02_LOD0.glb (SHA-256 22c8c306ed6715af321e07dad524a660b8c211338f717b4e8255c30a1bb5d1c7) as the first argument to source/context.py, or use the literal dash to omit the reference tree. It is deliberately not in this archive. Reuse the Bash helper above:

~~~sh
run source/context.py - context 1280 8
~~~

The additional optional angles visitor and detail can be requested with the comma-separated argument context,visitor,detail. The diagnostic path does not reference the tree.
