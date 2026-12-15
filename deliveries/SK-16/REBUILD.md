# Reproducing the orchard gate
Work in a fresh copy, not the immutable archive. Blender 4.3.2, Python + NumPy/SciPy/Pillow/Matplotlib, optional C compiler and ffmpeg for the simplified proof viewport. Original code and numerical textures only. Review the provided scripts before executing.

    mkdir -p maps models qa renders tmp
    python3 source/atlas.py
    for stage in build check reopen gauges; do
        blender -b --factory-startup -t 1 --python-exit-code 1 -P "source/$stage.py" -- AGR-12
    done
    python3 source/plates.py
    for shot in hero front rear side wire raised detail; do
        blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- AGR-12 "$shot" 1110 6
    done
    for shot in context operator; do
        blender -b --factory-startup -t 1 --python-exit-code 1 -P source/render.py -- AGR-12 "$shot" 1220 8
    done

Optional proof viewport, tested on Linux. No compiled binary supplied. The script imports GLB LOD0, captures the three timed model matrices and per-corner base UV/tint, then orthographically projects the actual triangles. It is deliberately not a capture of URP lighting.

    blender -b --factory-startup -t 1 --python-exit-code 1 -P source/motion_dump.py -- "$PWD/tmp/motion.npz"
    gcc -O3 -fPIC -shared source/project.c -o tmp/project.so -lm
    OPENBLAS_NUM_THREADS=1 python3 source/motion.py tmp
    ffprobe -v error -show_entries stream=width,height,r_frame_rate,nb_frames,duration -of json renders/AGR-12-motion.mp4

Blender export may report unavailable optional Draco compression or shared texture samplers. All delivered GLBs are uncompressed, include a single shared UV channel and have passed importer and animated checks. Hardware-dependent raster output, internal timestamps and rebuilt archive hashes may vary.
