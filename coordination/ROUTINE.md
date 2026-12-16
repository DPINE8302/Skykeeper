# Cloud shift checklist

**Environment production only.** [Win owns characters separately](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7759986133). Never assign, build, render, fit or review characters, clothing for characters, rigs or wearable equipment. Exclude CHR-01 through CHR-12 from all queues and signoffs. Ignore figures on mixed reference sheets. Preserve earlier files.

For buildings and rooms, follow the [assembly plan](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ASSEMBLY.md). Keep verified shared inputs read-only through the last active use in a scheduled group. Transfer changed work immediately.

Follow the [image and Unity review](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/REFERENCE.md) for all 492 IDs. Open both actual images before modeling. Correct mismatches on that item while other makers continue.

**Check [#9](https://github.com/DPINE8302/Skykeeper/issues/9) before any work or refill.** The production-hold label or an unreleased director HOLD overrides all dispatch and restart instructions. Halt all sessions safely. Only checkpoint, private OneDrive verification, cleanup and recovery reporting may proceed. Follow the [stop order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758392079). Require both CORE RELEASE after verified recovery and removal of the label. Resume from verified work and inspect a first sample per lane before scaling.

[Director reset](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758249213) covers only the 12 issue revisions in coordination/world/reset508.json. Never reuse them. New orders and fresh branches required for all 24 rebuilds.

**Cloud storage override** · Keep ≥15 GB free before starting jobs and ensure projected writes fit safely. Run the [workspace check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) before production writes. Offload each file immediately and remove verified agent-side copies. Keep only context, orders, instructions and references between tasks.

**Every delivery** follows https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ONEDRIVE.md · Upload individually accessible files. ZIP-only work remains unverified. Check the private registry before dispatch and update it after readback.

The active roster is Finn, Theo, Aster, Kai, Fern and Sol. Aster starts on #483. Use SK-number, batch, maker and exact IDs in every title. Keep retired assignments historical. Verify each worker with a fresh ACK and actual changed output or a measured operation. After 30 minutes of silence check the process, saved work and claim before restarting. Report lost slots immediately. Never duplicate an active claim.

Before repeating a family, compare its first item to the Atlas, FUR-07 craftsmanship and actual player scale. Check silhouette, credible joints and supports, non-repeating grain aligned with construction, readable material edges, sides and underside. Inspect a neutral view and gameplay-distance view. Record defects, revision and retest. Respect #483 owner clearance before uploading or publishing. Switch to independent tasks while waiting.

Alise owns the shift. Each maker measures their own session. Start every batch here, repeat every 30 minutes during production, and check again before large writes, after interruptions and before handoff. Read #9 and the assigned issue first. Never infer free space from another session.

1. **Check capacity.** Measure free workspace space and estimate peak additional space for simultaneous renders, exports, ZIPs and downloaded verification copies. Reserve room for recovery. If capacity is uncertain or insufficient, pause affected large writes, stagger jobs, and continue independent safe tasks. Report blocked IDs and the next action immediately. Never lower delivery quality to fit.
2. **Checkpoint each ID.** Save the editable revision and record the order, branch, commit, completed IDs, missing outputs, verification state and next action. Use UPDATE · Name · SK-NN on the owning issue. Keep private recovery paths, production files and links out of public GitHub.
3. **Upload immediately.** Follow [the individual file procedure](ONEDRIVE.md) for every file and checkpoint. Verify fresh readback SHA-256, access, reopen and private receipt.
4. **Release storage immediately.** Apply [the storage policy](STORAGE.md) to verified session copies after each file. Report actual before and after readings.
5. **Resume precisely.** Reconcile last checkpoint with Git, the private manifest and running processes. Do not duplicate a live job. Restart only interrupted or missing renders and failed transfers. Reconcile checked IDs, gallery entries and verified archives separately. Continue independent work while dependent items queue for CORE in #8.
6. **Refill immediately.** Maintain six maker sessions as described in [the dispatch instructions](cloud-lead.md). Reserve the next eligible task and a separate fallback before each handoff. Switch on a blocker without abandoning the current save or duplicating another claim. All 492 assets take priority, then buildings and rooms. Keep maker checks during production. Reserve a dedicated Mira slot for the final review phase. Check #91 before any session change.

## Alise’s recurring report

Post a new comment on #9 each round. Reminders can repeat after 90 minutes of missed checkpoints while activity continues. Start with the exact header below. Keep the first line free of extra text. Include each active lane on a separate line. Unknown measurements must be labeled unknown.

    CHECKPOINT · Alise
    Batch NN · Bangkok time · active lanes · Mira status
    Name · session state · SK-NN · next reserved ID · fallback · volume alias · free/total GiB before/after · % free · reclaimed bytes · unverified count · measured peak need · last verified ID · SHA/readback state · missing IDs · next step · blocker

GitHub is scheduled to check every 15 minutes for this header while the team has recent activity. An overdue reminder remains open until the next checkpoint. A reminder cannot inspect storage, restart a session or verify an upload. Keep checking on schedule even if Actions is delayed.

During production-hold, every scheduled check requests cleanup evidence even if the team is silent. Keep production stopped until every worker reports zero remaining Skykeeper working files and zero unverified files, each volume has ≥15 GB free at job start with space for projected writes and CORE explicitly releases the hold. A checkpoint alone never releases it.
