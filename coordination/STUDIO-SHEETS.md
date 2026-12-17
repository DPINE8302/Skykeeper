# Alise building and landmark sheet production

**Current Director standard:** Read the [Studio art gate](STUDIO-ART-GATE.md) before every geometry or material pass and again at visual review. Mechanical QA or a verified upload is not visual acceptance.

Open the [live sheet desk](https://dpine8302.github.io/Skykeeper/#alise). The seven master landmarks each have their own full-resolution studio image and order. Across the remaining sheets there are 100 building rows and 32 smaller landmarks. Four building rows are proposed variants and require placement review. Seven building rows point back to the corresponding master and reuse its verified files.

## Alise dispatch

1. Read the latest direction in #9. Honor production or scoped holds. Match an available Finn, Theo, Aster, Kai, Fern or Sol to a real Astra 6.3 Ultra session. Verify model, reasoning mode, Blender tools, private OneDrive access and 15 GB free before claim. Retain the Director’s building-only scope: architecture and furnished, enterable interiors. Do not author terrain, scenes or Unity placement.
2. Verify the existing private Buildings and Landmarks destination with an authenticated upload, readback and native reopen. Record current shared free space, then apply `studio-workspace-verified` to #9 using the existing authorized GitHub identity. The director has authorized production after this check. Reconcile current orders and private receipts. Finish or checkpoint occupied slots before transition. Assign at most six active sheets, one per eligible maker, and no duplicate IDs or branches. Start with ST-01–ST-06 and place ST-07 into the first released slot. Begin the local-landmark and building queue after all seven masters have completed readback and handoff. Pull the next ready sheet once the producer’s slot is released at immutable staging, subject to the existing scope, dependency, art and storage holds.
3. Open the sheet, copy its execution prompt into the assigned session, and use the corresponding labeled GitHub issue. The checkbox order is the modeling order. Use `work/ST-NN` for public coordination and approved preview evidence. Keep editable sources in private OneDrive.
4. Require a real ACK with worker, session, model, branch and the first inspection. Record concrete progress per subject and verify the final result for every row. Posts on public GitHub omit private links, credentials, and private recipient details.
5. Release the producer’s slot after all rows on the sheet have an immutable staged revision, a dependency manifest and QA status. After recording the handoff, the producer starts work on the next eligible signed sheet without waiting for OneDrive. Alise owns uploads, retries, readback, receipts and verified scratch cleanup independently. Do not mark delivery until the loose files match SHA-256 after authenticated download and the exact native reopens; only then remove inactive, regenerable duplicate scratch. Preserve shared dependencies, canonical sources and OneDrive originals. CORE alone records Unity approval.

## Live status

The sheet desk reads public coordination issues bearing the `studio-sheet` label. Keep `Sheet: ST-NN` and `Worker: CallSign` on their own lines. Check `Worker acknowledged this sheet` once a real session replies. Check each subject, then `Cloud receipt verified`, then `Scratch cleared after readback` only when the evidence exists. The site shows these reports separately from CORE / Unity signoff. The polling view follows a deployed snapshot. The owning issue has the latest state.

Use the approved grey studio turnaround for material, silhouette, openings and interior intent. Use Watershed 9 for world anchors and dimensions. Treat unshown architecture as a design question. Preserve native editable files, loose mesh exports, textures, render comparisons, revisions and dependency manifests in private OneDrive. Follow [ONEDRIVE.md](ONEDRIVE.md), [STORAGE.md](STORAGE.md), [ROUTINE.md](ROUTINE.md), and [ASSEMBLY.md](ASSEMBLY.md).

## Unattended refill and recovery

The repository has a 15-minute refill schedule. While #9’s automatic-refill pause is in effect, keep it paused and handle eligible handoffs manually. It opens the next eligible issue for the same released worker, up to the six-sheet limit. It waits for all seven master handoffs before opening ordinary orders. Refill stops on a production hold, duplicate sheet claim, overlapping owners, stale storage check or less than 15 GB free on the shared volume. A reservation still requires a live session ACK and the shared-volume preflight before production. GitHub Actions schedules the queue. Alise and the already-running Astra sessions execute the work.

Each order checks off `Sheet QA reviewed` after a matched exterior and interior comparison for every row, followed by readable private delivery and clean reopen. Include individual renders in OneDrive and record their count. For approved public-safe previews, add each exact deployed relative file as `Render preview: building-queue/evidence/filename.webp` or use an existing `renders/` file; the selected order links only matching files present on the site. The public reference images do not count as 3D production renders. Update `Renders delivered`, `API calls`, `Reported cost USD`, `Cloud free GB` and `Storage check UTC` in the issue body. Use measured facts from the current session and storage check. Use Unknown where a provider did not expose metering. Totals add known values and show reported receipt coverage.

During OneDrive outages preserve unverified source and the checkpoint, retry missing files after reconciliation and mark the owning issue blocked. At a stale session check, Alise recovers the same sheet from the verified checkpoint or explicitly transfers ownership after confirming the previous maker stopped. The scheduler does not double-claim or purge files. Keep the 15 GB reserve on the **shared** cloud workspace and coordinate projected peak scratch across all six makers before each starts. Keep pinned shared inputs until the final verified consumer releases them. For the current storage planner, a lane with nonzero `pending_bytes` is intentionally excluded as a producer. When a maker is working on a new sheet while Alise transfers its prior staged sheet, keep that maker’s only lane eligible (`pending_bytes: 0`) and put the outstanding old readback and browser temporary peak in `reserved_bytes` under the same shared-volume lock. Include new work and its readback separately in the eligible lane. Do not double-count staged bytes already reflected in measured free space. Recheck both concurrent budgets before starting more writes.

## Art gate and metering

Apply the [Director's studio art gate](STUDIO-ART-GATE.md) to every new building and landmark. Record `Art review: Revision requested`, `Art review: Revisit later` or `Art review: Accepted` in the owning order as appropriate. Acceptance needs independent visual evidence for the exact revision. A verified delivery remains recorded if its art is scheduled for a later pass. Keep moving on available sheets and preserve verified OneDrive versions.

Keep one current metering block in the owning GitHub issue body. Update it at each checkpoint and handoff. Values are cumulative for that order, including earlier retries; never add checkpoint snapshots together. Use Unknown for unavailable metrics. Zero requires measurement.

```text
API calls: Unknown
API responses: Unknown
API errors: Unknown
Input tokens: Unknown
Output tokens: Unknown
Agent working seconds: Unknown
Work started UTC: Unknown
Reported through UTC: Unknown
Estimated API cost USD: Unknown
Reported cost USD: Unknown
```

Use UTC `YYYY-MM-DDTHH:MM:SSZ` for the two timestamps. The dashboard calculates elapsed wall time between them. Agent time is independently reported active work, so it is not inferred from wall time. Count requests, returned responses and errors from the actual session log and post a public-safe summary of the outcomes in the issue thread. Keep raw requests, responses, account information and secret-bearing logs private. For an API estimate, document the actual model, unit rates, token categories and rate source in the issue. Use a distinct provider-reported cost field when available. The [existing Runtime & cost view](https://dpine8302.github.io/Skykeeper/#usage) shows only the known portions of active and completed order totals and coverage. The historical forecast remains a separate scenario.

If one documented API rate schedule covers the entire order, the desk can compute an estimate when the issue also reports `Cached input tokens`, `Input USD per million`, `Cached input USD per million` when cached usage is nonzero, `Output USD per million`, and an HTTPS `API rate source`. Input tokens include cached input tokens. For mixed models, calculate the total separately from the actual per-model usage and put the documented result in `Estimated API cost USD`. This estimate covers token charges only. Meter other charges from the provider when available.
