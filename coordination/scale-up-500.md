# Skykeeper Refresh: production flow for 500+ accepted assets

**Prep only.** Planning target: **520 distinct, accepted game-ready assets**. This does not commission additional orders or launch agents. Existing SK-01–SK-06 and [world integration](world/README.md) stay in charge of the pilot. Keep the private repo as the authority for briefs, issue ownership, source code, recipes and receipts; keep bulky deliverables outside Git.

## World and output

One continuous floating continent, not six separate islands. Place work against a real gameplay consumer: rural rim ports, farming towns, the forest city, the central metropolis, internal rifts/caves and the snowy Crown. The same vessel sails on water and flies. Use bridges locally. The art target is high-quality stylized 3D, with useful scale, materials and silhouette at player height. No modern solar panel fields. Use optical or other mechanisms only when the commissioned function calls for them.

| Production category | Proposed accepted target |
| --- | ---: |
| Architecture and modular building parts | 170 |
| Interiors, furniture and everyday props | 100 |
| Trees, understory and plants | 90 |
| Terrain, geology and traversal pieces | 75 |
| Working harbor, pier, ship and maritime kit pieces | 65 |
| Bespoke landmarks, civic pieces and story props | 20 |
| **Total** | **520** |

Targets can move between lanes once a playable site gives evidence of what it needs. An accepted asset is one unique catalogue ID with an identifiable gameplay or assembly use and a current approved revision. Different export formats, recolors alone, LODs, collisions, previews, and old revisions do not add to the total. Assembled buildings, opens/closes tests, and region builds have separate milestones; a finished building is not inferred from a set of wall exports.

## First shift

1. **Access gate per worker.** On its own cloud session, verify repo read, assigned branch push and issue update without writing to main. Verify the 3D toolchain. Use the first-party OneDrive web UI in a Cloud/agent browser, not a plugin or Mac relay. Scope to Refresh Incoming and prove unique upload plus byte-identical readback. Alise's own Cloud Browser proved a small file round trip; worker sessions, large uploads and unattended approvals still need tests. If a worker cannot use OneDrive directly, retain a private candidate and receipt; Alise may transfer it from Cloud through the signed-in browser. Mark upload pending until readback. Do not share passwords, session tokens, or public links.
2. **Pilot through SK-01–SK-06.** Claim only assigned, unclaimed orders. Each producer finishes one representative piece through clean export/reimport before scaling. The integration lead sets shared units, axes, pivots, materials, sockets, collision defaults and Unity import settings. Use Ultra for independent production lanes and Persistent for standards, dependency review and integration. Names and assignments are set at kickoff, not in this draft.
3. **Prove fit.** Assemble a real port-to-inland pilot with at least one accessible building you can enter, traverse and leave. Judge building seams, architectural support, human scale, moving pivots, props, foliage and lighting with the actual game camera. Run the vessel from water to air and connect a controlled arrival to the inland route as the world pipeline accommodates it. A shot or browser sample is not a Unity acceptance test; mark unavailable engine validation pending.
4. **Ramp by need.** After common fit approval, release batches of roughly 10–20 related assets per lane. One owner per issue, one writer per shared scene, immutable revisions. Use focused preview sheets plus in-scene evidence. Pause the affected lane when recurring defects appear; fix the kit before copying the defect into more assets.

## Handoff and acceptance

- Git issue: asset IDs, owner, consumer, state, known defects and next decision. Add a source revision, preview, storage location, byte size, SHA-256 and review evidence to the private handoff. Keep this out of public `docs/`.
- OneDrive: `SKYKEEPER — Production Exchange / Skykeeper Refresh / 01 - Incoming` → Review → Approved Assets. Keep review builds separate. Do not overwrite an approved revision; retain the last good version. Do not publish or widen sharing.
- Package: editable source or reproducible generator, clean export, required textures/materials, previews, licence/provenance, dimensions, origin/orientation and moving pivots, collision/LOD where applicable, dependencies and test notes.
- Independent QA: verify archive/readback; clean import with no missing dependencies; test scale, repeat seams, materials and gameplay-camera readability; check collision, performance and interactions appropriate to the part. Put any named failures back in the issue. Only integration promotes the passing revision; track “made”, “verified delivered”, “Unity approved”, and “placed in a tested scene” separately.
- Building gate: walk the intended exterior-to-interior-to-exterior route under normal controls, verify doors/stairs, collision, usable spaces, dressing and light, then save/reload or re-enter as appropriate. Do not call an empty shell finished.

## Exact world deliverables and interruption recovery

**Finish 96 distinct building placements and 316 distinct enterable rooms.** Track these alongside, not inside, the 500+ accepted unique asset target (the 520 planning allocation above is a guide). Reconcile the building and room inventory with the current assembly data and region briefs before issuing new work; do not invent IDs, stretch room definitions, or duplicate geometry to hit the count. Keep stable BuildingID and RoomID (with its BuildingID), zone, required modules, owner, candidate revision, blockers, reviewer, and engine proof. Kits can be reused, but each counted building needs its own placement and test, and each counted room its own test. Record ownership and states in GitHub and only certified records in the accepted ledger.

- **Building accepted:** native Unity project placement, finished supported shell, exterior approach and interior connection appropriate to the brief, final materials, collision, lighting and correct access. No facades-only shells or blocked entrance counted. Test normal arrival, entry, circulation, exit and a re-entry after reload or streaming where applicable.
- **Room accepted:** reachable by normal gameplay, with an intended purpose and finished surfaces, lighting, furnishings/props as appropriate, and usable circulation and doors. Validate spawn/camera clearance, collision and authored interactions. Subdivided empty boxes, decorative doors, flythroughs and placeholder geometry do not count.
- **Shift resilience:** every worker checkpoints the current source/recipe revision, asset/order IDs, manifest, evidence, local or private delivery receipt, known failure and next exact action at handoff, blockers and after meaningful milestones. Check the GitHub claim before assigning; no two writers to one scene. If a worker stalls or dies, verify its last checkpoint and artifacts, give the same order to a replacement, and resume only the missing work. Don't overwrite candidates or double-count partially completed packages. Pause only the blocked lane; continue independent work. Re-test changed dependencies before promoting their consumers.
- **No false completion:** dashboard uses independently accepted `assets / target`, `buildings / 96`, and `rooms / 316`, plus the active/pending/failing work. Keep a signed-off first vertical slice and then release by zone; split rounds into capacity that can be independently reviewed. Native approval, site integration and verified uploads are different states.

**Launch status: HOLD.** Preparation only. Do not start sessions, claim production issues, upload real asset batches, merge this draft into main, or change the live queue until Win gives the explicit start.
