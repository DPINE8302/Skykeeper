# Production queue and director handoff

[Open Next work](https://dpine8302.github.io/Skykeeper/#alise-next) · [Latest packet book](https://dpine8302.github.io/Skykeeper/next-work.zip) · [Tracker](https://github.com/DPINE8302/Skykeeper/issues/10)

## Alise at each handoff

1. Read the latest director instruction in #9 and the current worker thread. Existing work and already queued issues take priority. Confirm a restorable candidate, PR, tests, defects and handoff. Treat storage verification as a separate requirement. If a package cannot be recovered, restore it before replacing its session.
2. Compare the snapshot time against open orders and remote branches. Search every proposed ID in the live tracker and check the latest claims. Never issue the same work twice. The dashboard filters known assignments, but it can lag. A recommendation is neither a claim nor a new order number.
3. Filter Next work by lead and Parts. Check the proposed use, skill fit and interface. Before SCALE and common fit approval, keep work isolated. If an interface is unresolved, choose an independent study. No shared scene edits by cloud agents. Request a specialist if a character, rig, shader or audio task exceeds the lane's verified tools.
4. Copy the proposal into a new numbered order only within authorized scope. Use the [order format](../HUB.md). Keep the pilot tests, item-specific evidence and full asset sheet. Verify one sample before repeats. Report ACK, UPDATE, BLOCKED and HANDOFF in that order’s own issue. Regenerate the list after each assignment. Never use a KIT key as an SK number.
5. If a lane runs out of eligible work, first reassign compatible unclaimed assets under [six-slot dispatch](../cloud-lead.md). If none are available, use its maker checks brief. Reproduce defects, check consumers and submit isolated fixes against original IDs. Avoid making variants just to fill the shift. Return unreviewed work to CORE in #8.

## CORE at each integration cycle

Run `python3 tools/world.py SCALE FIT-L-02 L-02 PILOT SLICE WORLD CAMPAIGN AUDIT RC RELEASE SUPPORT`. Read #8 before acting. The Next work view lists unresolved dependencies, including recommended staging checks. A blank list still requires a real test. Use the private ledger for decisions. An assigned room stays in Inventory even when it drops out of new proposals.

| Milestone | Main evidence |
|---|---|
| SCALE | Representative imports, actual player gauge, URP swatches, authoring-axis conversion, B5 water and shore reconciliation |
| L-02 | Plinth and gable section, snapped windows and door, fully dressed rooms, independent room tests and re-entry |
| PILOT | Apple lane and L-03 comparison, recorded traversal at the rift, no repeated layout shortcuts |
| SLICE | Playable storm, Lantern loop, ship crossing, persisted light puzzle and optional detour |
| WORLD | All six regions plus the rift, 39 sites, 41 routes and contributions from each specialist |
| CAMPAIGN | Complete sequence, return trips, saves and optional content, no unreachable ending |
| BETA and AUDIT | Independent playtests, Mac evidence, accessibility, direction, sound, rights, asset and room reconciliation |
| RC and RELEASE | Clean install, recovery rehearsal and explicit director decision on the exact candidate |
| SUPPORT | Only after actual shipment. Reproduce, triage, regression test, authorize patches and preserve prior releases |

Separate playable tests from production activity. Do not wait for every decorative prop before testing controls and streaming. No stage authorizes a distribution, purchase or automatic merge.

## Regenerate privately

With repository access, run these from the repository root. The exporter reads GitHub and writes local planning files only.

```sh
python3 -m unittest discover -s tools
python3 tools/progress.py > /tmp/skykeeper-progress.json
python3 tools/queue_plan.py /tmp/skykeeper-progress.json /tmp/skykeeper-next-work.zip
```
