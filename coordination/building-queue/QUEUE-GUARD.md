# Offline image queue guard

`queue_guard.py` is a local, Python 3.11+ standard-library check. It is deliberately **not** a dispatcher, scheduler, persistent state service, asset browser, or publisher. It has no GitHub or OneDrive client. None of its commands modifies a queue, creates work IDs, saves a lease, starts an agent, updates Pages, or runs Blender.

From the repository root:

```sh
python3 coordination/building-queue/queue_guard.py validate-status docs/data/building-queue-status.json
python3 -B -m unittest discover -s tools -p test_building_queue.py -v
```

The checked Pages file is `docs/data/building-queue-status.json` and the existing Atlas workflow remains its only deployment route. Do not add a second endpoint or deployment. A parse/schema/transition failure exits with status 2, without updating any files.

## Standby and safe manual fallback

Until the Director actually supplies the approved Asset Sheet, confirms the workspace is ready, **and explicitly releases production**, keep all three gates false or accurately recorded, the public phase `HOLD`, workers `NOT_STARTED`, and no fictional IDs or progress. A sheet or workspace alone is not release. Do not use locally invented IDs, task examples, archived IDs, estimated room counts, or synthetic tests as production data. The local `hold-preview` command prints the exact empty contract for review only.

After an actual release, the operator may select a **private local** copy of the approved manifest and metadata to check. Use a current read of the authoritative ledger and its expected revision. A conflict means reload before retrying; do not force overwrite or replay stale evidence. Recover or retry expired/failed items one at a time under explicitly authorized ownership. The helper does not acquire a real lock or save a transition. A simulated result must not be published as actual history. Only actual independently verified production and separately reviewed/sanitized Git changes may update the published report. When a trusted source, authorized worker, file readback, or review is unavailable, retain the current honest state and mark the blocker in the approved workflow rather than infer completion.

```sh
python3 coordination/building-queue/queue_guard.py hold-preview
python3 coordination/building-queue/queue_guard.py validate-ledger /private/approved-ledger.json
python3 coordination/building-queue/queue_guard.py simulate /private/approved-ledger.json /private/local-event.json
python3 coordination/building-queue/queue_guard.py simulate /private/approved-ledger.json /private/local-event.json --project-status
python3 coordination/building-queue/queue_guard.py project-status /private/approved-ledger.json
python3 coordination/building-queue/queue_guard.py verify-file /explicit/local/artifact.blend --sha256 EXPECTED_LOWERCASE_SHA256
```

These paths are placeholders for operator-selected local files. Run them only after the actual file and provenance are known. `verify-file` prints byte count, SHA-256 and `sha256Verified`, **not** a filename or a structural reopen. It compares bytes to a supplied expected digest; it does not prove OneDrive upload/download, Unity import, renders, Blender open, geometry, or player route. Actual original and downloaded SHA comparison, reopening with Blender, independent art comparison, and walking/collision/door/precise room checks must happen separately before their evidence is entered.

## Metadata schema

Private input is strict JSON, with schema version `1` and project `Skykeeper`.

| Record | Required fields |
| --- | --- |
| Ledger | `schemaVersion`, `project`, nonnegative `revision`, UTC `updatedAt` (or null for empty HOLD), `production`, `images`, and `events` map of event ID to content fingerprint |
| Production | `state`: `HOLD`, `READY` or `ACTIVE`; `gates.directorSheet`, `gates.workspace`, `gates.directorRelease`, all booleans |
| Image | Director-supplied `id`, approved public `title`, `kind`: `BUILDINGS` or `MASTER_LANDMARK`, numeric `priority`, `state`, `buildings`, `lease` (or null), `lastWorker` (or null), and `reasonCode` (or null) |
| Building | Director-supplied `id`, approved public `name`, `kind`: `BUILDING`, `SMALL_LANDMARK`, or `MASTER_LANDMARK`, approved `roomIds`, `minCandidateRevision` (starts at 1), `checkpoint` (or null), and `review` (or null) |
| Lease | `id`, fixed `worker`, UTC `expiresAt` |
| Checkpoint | positive `candidateRevision`; matching lowercase 64-hex `sha256` and `readbackSha256`; positive `bytes`; `opened:true` from actual reopen; checked `roomIds`, and unique `renderSha256` hashes, empty if none |
| Review | exact current `candidateRevision`, `sha256`, booleans `art` and `enterable`, checked `roomIds`, independent `reviewer` and UTC `at` |

Use UTC timestamps like `2026-12-16T11:00:00Z`. Asset and room IDs in committed status must be Director supplied, stable, unique, and case-sensitive uppercase letters/digits/hyphen/underscore. Rooms are evidence inside their known building; they are not work tickets. Each ordinary reference image stays with one of six reserved worker slots. After an authorized release, the master can lease only its own separate landmarks, one image at a time. Claims pick the lowest declared priority, then image ID for a stable tie-break; blocked finished records cannot manufacture staffing. A small landmark on an ordinary reference image stays in that image and ordinary counts. The seven master landmarks stay separate. Never count placements by adding master landmarks to ordinary-image/building totals. Future intended counts come from actual approved input, not guessed legacy totals.

Only the explicitly reviewed public display names, status and counts are projected. An optional `verificationLink` is accepted only after verification, as a single Pages-relative file directly under `renders/` or `building-queue/evidence/`, without query, fragment, encoded characters, absolute URL, traversal, or directory ancestors. Only standard safe public failure codes are projected; unknown private codes become `OTHER_BLOCKER`. `privateMeta` may exist on a ledger/image/building in the private local copy and is **never serialized** to Pages. Do not store credentials, session data or signed access links in source control in the first place. Paths, artifact filenames, OneDrive links, source hashes, raw notes, room IDs, event and lease identifiers, and credentials are not fields in the public projection.

## Event preview protocol

Every event supplies `type`, a stable unique `eventId`, `expectedRevision`, UTC `at`, `actor`, and approved `imageId`. Role labels in local metadata are attestations, **not identity authentication**. UTC and independent reviewer roles must be truthful. A previously accepted exact event is a no-op; reusing that event ID with a changed payload is rejected. New events must use the current exact ledger revision. Changing a checkpoint's revision or digest invalidates prior review. An explicit expiry before retry prevents handoff to a second worker while the original lease remains.

| Event type | Extra fields and guard |
| --- | --- |
| `CLAIM` | `leaseId`, `expiresAt`; owned lane, next priority, at most a four-hour lease and a single active image |
| `RENEW` | exact `leaseId`, new future `expiresAt`; only current owner on an unexpired lease |
| `CHECKPOINT` | exact `leaseId`, assigned `buildingId`, `expectedPreviousSha256` (null on first checkpoint), and all checkpoint evidence fields above |
| `SUBMIT` | exact `leaseId`, `expectedImageDigest`; every current building and all declared rooms must have checkpoints |
| `REVIEW_BUILDING` | `buildingId`, exact `candidateRevision`, `expectedDigest`, `art`, `enterable`, checked `roomIds`; allowed reviewer must differ from the producing owner |
| `COMPLETE_IMAGE` | `expectedImageDigest`; independent completion only once every building, required room, art check and byte-verified reopened readback belongs to the same revision |
| `FAIL` | `leaseId`, `reasonCode`; owned active lease closes honestly |
| `REJECT` | `reasonCode`, `expectedImageDigest`; independent rejection |
| `EXPIRE` | matching `leaseId` and demonstrably expired deadline; CORE or Director only |
| `RETRY` | no extra fields; CORE or Director, after failure/rejection. A rejected candidate needs a newer actual revision, not a replay |

`simulate` exposes the digest of the current image candidate set when all of its building checkpoints exist. The digest is bound to the Director's image ID, the sorted building IDs, each candidate revision/SHA and declared rooms. Use the returned digest with a fresh ledger revision for compare-and-swap checks; it is not a substitute for selected file verification. The helper never hides authentication or transfer failures behind fictitious provider states.

## Acceptance tested here

Local CLI round trips, exact staged HOLD status, strict JSON, false release gates, priority/one-owner leases, duplicate event/digest/revision conflict, recovery, wrong peer/partial room/failed art refusal, master lane separation, private field redaction and byte hashing were checked using synthetic input where production evidence would be required. The temporary test fixtures exercise the same command paths without an external network, service writes, schedules, hidden source paths or real production.
