# RF-03 · Terrain in the public atlas

CORE owns the Pages presentation on the Mac. Use [the atlas](https://dpine8302.github.io/Skykeeper/#atlas) as the single public review location for terrain changes. Store the comparison, captures for the web, survey data and interactive tools in this repository. Keep links to the exact Unity source commit. Publishing an inspection does not approve a production merge.

This change depends on [Watershed 9](https://github.com/DPINE8302/Skykeeper/commit/4c28745f08aeb3fcd35dea656eb447c3f265280b) and the 39 shared site IDs. Preserve the original illustrations and the Refresh 1.2 authoring pack. Keep Unity caches, builds, logs, private coordination and unapproved references out of Pages.

## Publish a revision

1. Commit the tested RF-03 grids, survey tables and Unity authoring source to GitHub. Record the commit, ordered view IDs, camera modes and SHA-256 of every public capture. Check the contact survey, site IDs and door links against the same survey revision.
2. In an isolated Pages checkout fetch the terrain history with `git fetch origin work/RF-03`. Use `tools/export_terrain.py` for the pinned W9 snapshot with Python 3, NumPy and cwebp. Run `python3 tools/export_terrain.py CURRENT_CAPTURE_DIRECTORY EARLIER_CAPTURE_DIRECTORY` with the corresponding capture records and PNGs. The allowlist limits exports to the named surveys, web frames and compressed terrain. Existing web files in GitHub work without the capture directories. Never copy whole local review trees into Pages.
3. When advancing the revision, update the source pins and layout in the exporter, camera descriptions in `docs/watershed/views.json`, the paired grid versions in `docs/relief.js`, summary numbers, links and tests together. Keep previous comparisons addressable. Bind new artwork only after public clearance. GitHub history preserves each published review. A push to the Unity branch alone does not change the public snapshot.
4. Run `python3 -m unittest discover -s tools`. Serve `docs` over HTTP. Check the site on desktop and mobile from the atlas through Unity views, slope comparison, river, tiles and surveys. Check old developer downloads and new raster hashes separately. Review the public diff. Publish through the existing Atlas workflow on main. Recheck the live links, hashes and snapshots.
5. Deliver [the hub](https://dpine8302.github.io/Skykeeper/#atlas) with deep links into the relevant view. Keep future map comparisons and evidence accessible here.

## Watershed 9 verification

The desktop and mobile browser checks exercised the version, contour and exposed bed controls, zoom and split map, river slider, tile lookup, building link, search and direct reload. The desktop sweep rendered 952 cuts and 144 tile details. Exported relief and water matched the RF-03 revision hashes. All three archived blueprint grids matched their original files. Play Mode produced 93 frames for this revision. The site adds 232 earlier frames as same-resolution WebP comparisons. A frame appears only for versions that have that capture ID.

The first layer is an illustration. Its northwestern 8000 m crop remains registered to the site plan. The slope and tile maps cover the full 8192 × 4608 m. Distinguish planned building elevations from the ground beneath each entrance. The cliff walls, bridge decks, cave geometry, final collision and game performance still require integration review.
