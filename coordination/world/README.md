# From cloud delivery to a playable continent

[Interactive plan](https://dpine8302.github.io/Skykeeper/#pipeline) · [Integration decisions](https://github.com/DPINE8302/Skykeeper/issues/8) · [Cloud delivery](../batch-01/README.md)

## Working agreement

One integration lead owns the Unity project, shared prefabs, world placement and accepted.json. The six cloud producers own independent source files. Until a lead is named in #8, proposals can be reviewed and queued but nobody should merge or approve on behalf of another person. Maintain separate branches and isolated scenes. Use one scene writer per site. Preserve Unity .meta GUIDs when updating prefabs. Keep large sources in the exchange and code, manifests, recipes and review evidence in private Git. The public atlas contains plans only.

At shift start read #7, #8 and the assigned issue. Check the branch head and blocked dependencies. Post the ID, owner, intended revision, consumer, expected evidence and stop condition. At shift end give the PR, receipt, tested environment, defects and a precise next action. No reply means pending. Never widen scope to fill an idle slot. A failed asset returns to its producer with a reproduction case and a new revision. Keep the last good version available.

## 1 · Morning intake

1. Inventory #1–6 independently. Reconcile source commit, actual delivered IDs, missing IDs, provenance, manifest, storage location and readback. Reject mismatched archives. A draft or session artifact needs transfer to Incoming and verification. Review generators before execution.
2. Reopen each GLB in a clean scene. Check linked dependencies, measured XYZ, scale, neutral transforms, origin, handedness, normals, tangents, UV channels, material IDs, textures, LOD counts, collision and moving pivots. Save import logs. Reject placeholder planes and unexplained deviations.
3. In an isolated Unity URP scene establish SCALE with a metre reference, asymmetric +Z marker, actual player capsule and camera, neutral and sunset lighting, material swatches and a 1.5 × 2.4 m passage. Use the project's tested import path. If GLB import is unavailable, document a conversion and verify the converted mesh. Compare a repeated bay seam, moving hinge, trunk, dock datum and moving optical axis at gameplay distance. Approve parts individually after engine review. Move reviewed candidates through Review, then promote only accepted revisions to Approved Assets.
4. Consumers are SK-01 → RF-02, SK-02 → L-02, SK-03 → L-03 and L3, SK-04 → B5, SK-05 → L1 and SK-06 → S2. Hold later-region work as reviewed prototypes. RF-01 can run in parallel with proxy geometry.

## 2 · Next six proposed packets

Release only after the first common fit review. Open a separate issue and branch per packet using the next free SK number and a new batch folder. Reuse approved IDs. For later GLB packages use the same receipt tool with --batch 02 on creation and readback, replacing 02 with the assigned batch. Keep code-only recipes in the PR.

| Packet | Output | Proof before assembly |
|---|---|---|
| A | WAL-03, WIN-01, FLR-01 | Window fills the bay, adjoining tiles are flush at floor zero |
| B | TRM-01, TRS-01, ROF-01, ROF-02, ROF-06, ROF-07 | Proposed cottage plinth and gable. Prove a supported span, closed ends, eaves and ridge in section. Request further structural IDs if needed |
| C | AGR-04, LMP-01 | Grafting bench, scion and lamp. Show a usable reach and readable clue without clipping |
| D | FUR-04, FUR-06, HOM-03, KIT-05 | Bed, trunk, pantry rack and pitcher with room clearances |
| E | FIT-L-02 assembly recipe | Fit outer bays, interior wall runs, openings, reveal depth, threshold, foundation and roof. Use identified proxies until dependencies land |
| F | L1 approach and vegetation study | Fit approved orchard kit to the surveyed path, camera and collision. Return slope, path and sightline findings |

## 3 · Assembly and acceptance

For each building use the site's local plan, doorXZ, y and yawIn. Align the local door to its world anchor. Reconcile wall order, foundation relief, roof section and interior openings before furnishing. Kit quantities cover listed modules only. Record missing structural, interaction, lighting and story dependencies in the fit review. Extend docs/data/assembly.json with approved extra catalogue IDs for a building or site through a reviewed public change. Never infer a complete roof or furnished room from a shell.

Assembly hierarchy per site is terrain, circulation, buildings, dressing, interactions, audio, lighting and streaming bounds. Keep each building root stable by ID. Use prefab variants for repeated pieces. Lock procedural seeds to the building ID, record overrides and reserve doors, room circulation, windows, puzzle lines, footpaths and skyline before scattering. Fit hero landmarks by hand. Validate every door from outside, walk all rooms, use the story object, exit, leave the streaming range and return. Test both travel directions, camera occlusion, collision, lighting transitions, saved state and fall recovery. Keep a route recording, defect list and engine measurements.

Finish L-02 first, then L-04 and L-05 at L1. Rebuild L-03 from the same interfaces with its own press, rooms and customs seal. Review RF-03 scale at orchard and rift. Expand after PILOT. Keep L5 accessible as a detour. Establish B5 early for the first crossing. Require RF-04 before expanding the remaining settlements. For each area confirm all local sites, character navigation, water and drainage, landmark silhouettes, story beat, traversal time, audio, day/night lighting, LOD transitions and memory on unload. Leave B5, M2 and R3 open.

Run every recorded road, including the S5 return glide, with the same player and ship state. Test checkpoint reloads from both sides of each transition. Include a fresh start, full campaign, skipped optional trail, return visit, final night and sunrise. Test real input and record frame times, memory peaks and streaming stalls on the target Mac with hardware, resolution, quality, build SHA and route. 60 FPS is a 16.67 ms target. Report median, p95 and p99 and document exceptions. Track PC separately. Require clean installation, save migration, accessible controls, no known progression blockers, creative review, recovery build and explicit release decision.

## 4 · Review ledger

Run `python3 tools/world.py SCALE FIT-L-02 L-02 L1 PILOT RF-04 WORLD RELEASE`. Include any ID such as WAL-02, L6-B5 or ZONE-L. Missing prerequisites block acceptance, while proxy studies can proceed. Catalogue entries outside required scopes remain optional until commissioned. The tool checks records, never geometry or review quality.

After an independent pass, copy the printed basis into accepted.json under the exact ID. Supply a named reviewer, immutable source revision or SHA, date and evidence link with test result. Example shape only:

```json
{"SCALE":{"reviewer":"REVIEWER","revision":"COMMIT","date":"YYYY-MM-DD","evidence":"PRIVATE-TEST-RECORD","basis":"PRINTED-HASH"}}
```

Run the command again and submit by PR referencing #8. Change the revision whenever the delivered content changes. A changed prerequisite, recipe or bound material invalidates dependent receipts. Remove stale approvals from the current ledger in the same PR, retain their history in Git and reopen affected work in #8. Roll back to the last approved manifest if a regression blocks play. Only integration records renewed approval after retest.

## Individual room reviews

Use the frozen room IDs in docs/data/rooms.json. For example, run `python3 tools/world.py L-02-RM-01 L-02`. After the fit and required modules pass, inspect the room in Unity. Record its reachable path from the door, lighting, purpose, actual furnishings, interaction, camera and collision results and return after reload. Sign the room separately in accepted.json using the regular evidence and basis fields. Every room must pass before the building review. The building still needs an independent exterior, entrance, full circulation and streaming test.
