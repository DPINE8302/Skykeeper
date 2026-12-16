# RF-03 · The current terrain reference

Use [the live Skykeeper atlas](https://dpine8302.github.io/Skykeeper/#atlas) as the shared terrain reference. CORE publishes map changes through GitHub Pages. Every change must update the same hub, including the interactive review, measurements, source links and downloads. Use the latest published terrain for placement and context. Older imagery belongs in Git history. Only the opt-in slope comparison uses an earlier surface.

[Watershed 9](https://github.com/DPINE8302/Skykeeper/commit/b93fbf3c78ab791d1440f6a33e4d54b570c986fb) supplies the four source grids. The current Unity study and the public blueprint have identical terrain hashes and 39 shared site IDs. The artwork tab is a composition reference. Architectural elevations are separate from the ground beneath each entrance. Publication does not sign off final building integration.

## Publish the next revision

1. Commit the tested terrain grids, survey tables and Unity authoring source to GitHub. Record the commit, ordered view IDs, camera modes and SHA-256 of every public capture. Keep Unity caches, standalone builds, logs, personal data and private notes outside Pages.
2. In an isolated Pages checkout fetch the terrain history with `git fetch origin work/RF-03`. Update the current and comparison pins, version, capture source and layout in `tools/export_terrain.py`. Use Python 3, NumPy and cwebp. The W9 command is `python3 tools/export_terrain.py CURRENT_CAPTURE_DIRECTORY` with the matching capture record and its PNGs. The allowlist limits published files to the current captures, reports, grids and comparison delta. The committed site works without local capture files.
3. Publish only current views in `docs/watershed/views.json`. Move superseded web frames out of Pages. Update the source pins, file names, cache keys, descriptions, metrics, import checks and tests together. Keep shared IDs stable. Test with the actual Unity importer and saved scene. A push to the Unity branch alone does not change the public snapshot.
4. Run `python3 -m unittest discover -s tools`. Serve `docs` over HTTP. Verify the atlas, Unity layers, slope comparison, river, tiles, surveys and site links on desktop and mobile. Check the hashes of individual downloads and developer packs. Review the public diff and publish through the existing Atlas workflow on main. Check the live deployment and share the hub with links to the relevant views.

## Watershed 9 verification

Unity 6000.7.0f1 verified the saved scene, terrain collider, site anchors and 96 doors against the new blueprint. The 93 Play Mode captures preserve their 1600 × 900 dimensions as WebP files. The contact survey does not establish visual quality at every position. Bridge decks, piers, cave geometry, final collision and game performance still need integration review.

The four current grids span 8192 × 4608 m at 2049 × 2049 vertices. The painted overlay uses its original northwestern 8000 m crop. Browser checks covered desktop and mobile, light and dark themes, current contours and exposed beds, split and magnified slopes, search, direct links, building navigation, all 952 river sections and all 144 tiles. Both web and Unity use the southwest to northeast diagonal.
