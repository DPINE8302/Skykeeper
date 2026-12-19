# Skykeeper

[Overview](https://dpine8302.github.io/Skykeeper/) · [Activity](https://dpine8302.github.io/Skykeeper/#activity) · [Roadmap](https://dpine8302.github.io/Skykeeper/#pipeline) · [Art library](https://dpine8302.github.io/Skykeeper/#production) · [Work queue](https://dpine8302.github.io/Skykeeper/#alise-next)

[Alise production board](https://dpine8302.github.io/Skykeeper/#alise) · [Production and recovery runbook](coordination/building-queue/README.md) · The same board carries forward the existing asset inventory and adds the next building stage.

**[World atlas](https://dpine8302.github.io/Skykeeper/#atlas)** · [Unity views](https://dpine8302.github.io/Skykeeper/#terrain) · [Compare slopes](https://dpine8302.github.io/Skykeeper/#slopes) · [River sections](https://dpine8302.github.io/Skykeeper/#river) · [Tiles](https://dpine8302.github.io/Skykeeper/#tiles) · [Surveys and source](https://dpine8302.github.io/Skykeeper/#survey)

**Use the latest published terrain for all placement and map work.** The atlas currently uses RF-03 Watershed 9. [How to update the terrain review](coordination/terrain-atlas.md) · [Unity study](https://github.com/DPINE8302/Skykeeper/tree/b93fbf3c78ab791d1440f6a33e4d54b570c986fb/Unity) · [Integration status](https://github.com/DPINE8302/Skykeeper/pull/577)

**[Open the RF-03 Unity terrain](Unity/README.md)** · [Survey and limits](worklanes/02-world-geography/README.md) · [Ground audit](worklanes/02-world-geography/GroundSurvey.csv) · [144 tiles](terrain/tiles.csv) · [952 river sections](terrain/river_sections.csv) · [25 walks](worklanes/02-world-geography/WalkSurvey.csv) · [96 building sites](terrain/parcels.csv)

Watershed 9 follows the ice basin through the Crown terraces and orchard bends to a branching inlet. In Play Mode start with **V** for the regional views, **J** for the river, **U** to expose the bed and **Y** for tile coordinates and depth. **I** inspects the corrected slopes and west rim. **N** visits the high passes, **T** the town approaches and **F** walks at eye level.

[All batches and world totals · #10](https://github.com/DPINE8302/Skykeeper/issues/10) · [Inventory and orders](https://dpine8302.github.io/Skykeeper/#alise) · [Download inventory CSV](https://dpine8302.github.io/Skykeeper/progress.csv)

[![Alise batch progress, tasks and reports by agent](https://dpine8302.github.io/Skykeeper/progress.svg)](https://dpine8302.github.io/Skykeeper/#alise)

[Latest GitHub work threads](https://github.com/DPINE8302/Skykeeper/issues?q=is%3Aissue+SK-+in%3Atitle) · [Alise dashboard](https://dpine8302.github.io/Skykeeper/#alise) · [Deployment history](https://github.com/DPINE8302/Skykeeper/actions/workflows/atlas.yml)

The card shows the last published snapshot. GitHub may cache the image. Open the work threads for immediate updates.

[Open the world and production atlas](https://dpine8302.github.io/Skykeeper/) · [Work orders](coordination/work-orders.md) · [Team handoffs](worklanes)

The public website is served from `docs/` on `main`. Keep private notes outside that directory. Use one branch per work order. Local and cloud agents follow [AGENTS.md](AGENTS.md). A merge into main can publish changes. Check the public diff before merging.

Use `python3 -m http.server 8080 --directory docs` locally and open http://localhost:8080/. The atlas includes the proposed world, scene shots, buildings, parts, materials, story, delivery plan and downloadable technical data. The game still needs implementation and Unity validation.

[Start the six 3D orders](coordination/batch-01/README.md) · [Shared discussion](https://github.com/DPINE8302/Skykeeper/issues/7)

[World integration plan](coordination/world/README.md) · [Interactive assembly planner](https://dpine8302.github.io/Skykeeper/#pipeline) · [Review tracker](https://github.com/DPINE8302/Skykeeper/issues/8)

Start at [the studio desk](https://github.com/DPINE8302/Skykeeper/issues/9) · [Team and orders](coordination/TEAM.md) · [Alise’s lead prompt](coordination/cloud-lead.md)

[Alise workspace](coordination/HUB.md) · Open Skykeeper Hub.command for the private team dashboard.

Pages deploys through .github/workflows/atlas.yml. See coordination/HUB.md for the public progress schema and private reporting process.

[Next work](https://dpine8302.github.io/Skykeeper/#alise-next) · [Production handoff](coordination/world/NEXT.md) · [Download work briefs](https://dpine8302.github.io/Skykeeper/next-work.zip)
