# Operator checklist: one image packet

Use only after the Director supplies the actual sheet/workspace and releases production. No IDs or totals below are inventory; placeholders are deliberately blank. Use a private record for any signed/private links, local paths, or actual archive filenames.

## Queue intake fields
| Field | Required meaning |
| --- | --- |
| Image ID and revision | One stable image job, exact reference revision or hash, no reused IDs |
| Kind | MASTER_LANDMARK or BUILDINGS; small landmarks can be listed within a BUILDINGS image |
| Building registry | All assigned buildings in this image, each its own world-stable ID; include rooms, visible site/facing constraints and reference |
| Slot and lease | One of six active slots and unique lease; coordinator records who may write it |
| Stage | Needs review / ready / active / QA / verified delivery / blocked as allowed by the published state schema |
| Progress proof | Real stage delta, exact private version/hash, and reviewed public-safe render only |
| Locality | Site, parent scene datum, axes and metres only when real source says so |
| Timing | UTC checkpoint; next action; diagnostic cause and who owns it if blocked |

## Private handoff record per image
1. Save one editable source per building (and per-building exterior, room proof, wireframe when requested, inventory/reuse provenance and QA).
2. For every source record **building ID**, relative destination, byte size, lowercase SHA-256, software/version, expected external dependencies, tested entrance/room/floor IDs, independent QA identity and outcome.
3. After browser upload, record authenticated fresh download location *privately*, read-back digest and cold-open result. Mark missing/blocked bytes explicitly. Only send approved public previews to the Hub; keep private source links in the private workspace.
4. Record image completeness and reconcile status, then clean only exact restorable job scratch. Restart only after space preflight.

## API checks after release
- Use a least-privilege authenticated GitHub session or the equivalent connected tool. Verify the repository and main revision before a write. The following public reads are safe and can be run in HOLD; they do not release a worker:

    gh api repos/DPINE8302/Skykeeper/git/ref/heads/main --jq '.object.sha'
    gh api repos/DPINE8302/Skykeeper/contents/docs/data/building-queue-status.json --jq '.sha'
    gh run list --repo DPINE8302/Skykeeper --workflow atlas.yml --limit 3
    curl --fail --silent --show-error https://dpine8302.github.io/Skykeeper/data/building-queue-status.json

- For an authorized issue, use the exact known number and revision. First GET repos/DPINE8302/Skykeeper/issues/NUMBER; mutate only after confirming it is the intended, active image record. Add/update a unique progress stage marker and verify by GET. Do not use the historical asset tracker issue as a worksheet. If no production issue has been authorized, only the sanitized status branch is appropriate.
- Before any status refresh, validate the candidate with the repository's queue validator and tests, compare IDs against the official sheet revision, and inspect the public diff. Commit only sanitized status and approved stills. No forced write to main; use a branch and review, check the accepted deployment's head SHA, and open the exact live page and evidence links.
- Keep private receipts beyond any public change, and never erase a checkpoint solely because GitHub accepted a request. A read on a fresh session and both file SHA-256 and reopen remain required.

## Local, non-mutating command line
Run from the repository root. Keep all examples or real private ledgers outside Git. Displaying a projection does NOT publish it or start an agent.

    python3 coordination/building-queue/queue_guard.py validate-status docs/data/building-queue-status.json
    python3 coordination/building-queue/queue_guard.py hold-preview
    python3 coordination/building-queue/queue_guard.py validate-ledger /private/local-ledger.json
    python3 coordination/building-queue/queue_guard.py simulate /private/local-ledger.json /private/event.json --project-status
    python3 coordination/building-queue/queue_guard.py project-status /private/local-ledger.json
    python3 coordination/building-queue/queue_guard.py verify-file /explicit/local/artifact.blend --sha256 EXPECTED_SHA256

The checksum action checks selected bytes only. It never opens Blender, checks room or render quality, or asserts that an upload succeeded. Have the relevant human/agent verify and record those separate evidence gates. The supplied CI/test fixture uses synthetic IDs only and is never production.
