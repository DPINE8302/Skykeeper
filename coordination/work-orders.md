# Refresh work orders

This is the proposed production order. No implementation owner has been assigned. Use the [team plan](team-and-resources.md) to choose a lead and record the handoff in the corresponding [worklane](../worklanes).

| ID | Work | Lead lane | Evidence for review |
| --- | --- | --- | --- |
| RF-01 | Steer the cutter through the storm and into daylight | Flight & ship | Input-led run showing steering, camera handoff and recovery, with frame times from the target Mac |
| RF-02 | Sail, take off and land with the same vessel | Flight & ship | Continuous run across water and cloud with control and vessel state preserved |
| RF-03 | Check scale at the orchard and the rift | World & geography | Recorded traversal times, sightlines, door clearance and changes to L1–L4 and R2–R5 |
| RF-04 | Review the first playable slice | Integration & Mac QA | Combined playthrough, audio and art review, performance results and unresolved defects |

Prepare art, story and audio studies alongside RF-01. Use the flight results to guide terrain scale before expanding the towns.

## How to hand off an order

1. Record its ID, owner, status, dependencies, blueprint revision and affected site or asset IDs.
2. Link the branch or pull request. Keep code, tests, procedural recipes, lightweight manifests and required Unity metadata together.
3. For large assets, record the shared storage reference, revision, format, units and import settings. Add a checksum when exact file identity matters. Flag local-only files so another developer knows what is missing.
4. Record what was tested, where it ran, the result, remaining risks and the next decision. Mark acceptance separately from implementation.

## Storage boundary

Keep original meshes, texture libraries, audio masters, captures, generated bundles, local Unity caches and builds outside ordinary commits. The existing packed blueprint references support offline reconstruction. Reuse those payloads and review any new binary additions separately. Keep credentials and private access links out of handoffs.
