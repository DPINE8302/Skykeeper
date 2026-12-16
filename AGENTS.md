# Skykeeper macOS builds

**Environment production only.** [Win owns characters separately](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7759986133). Never assign, build, render, fit or review characters, clothing for characters, rigs or wearable equipment. Exclude CHR-01 through CHR-12 from all queues and signoffs. Ignore figures on mixed reference sheets. Preserve earlier files.

For buildings and rooms, follow the [assembly plan](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ASSEMBLY.md). Keep verified shared inputs read-only through the last active use in a scheduled group. Transfer changed work immediately.

Follow the [image and Unity review](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/REFERENCE.md) for all 492 IDs. Open both actual images before modeling. Correct mismatches on that item while other makers continue.

**Check [#9](https://github.com/DPINE8302/Skykeeper/issues/9) before any work or refill.** The production-hold label or an unreleased director HOLD overrides all dispatch and restart instructions. Halt all sessions safely. Only checkpoint, private OneDrive verification, cleanup and recovery reporting may proceed. Follow the [stop order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758392079). Require both CORE RELEASE after verified recovery and removal of the label. Resume from verified work and inspect a first sample per lane before scaling.

**Cloud storage override** · Keep ≥15 GB free before starting jobs and ensure projected writes fit safely. Run the [workspace check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) before production writes. Offload each file immediately and remove verified agent-side copies. Keep only context, orders, instructions and references between tasks.

**Every delivery** follows https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ONEDRIVE.md · Upload individually accessible files. ZIP-only work remains unverified. Check the private registry before dispatch and update it after readback.

**Director override · 16 December 2026** — [Order #9](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7756855878) supersedes all Pippa dispatch instructions. No new Pippa assignments until Win lifts the rejection. See `coordination/world/rejected.json` for original issue numbers and IDs. Exclude these versions from integration, reuse and approval. Only Pippa's room contributions are affected in #424. Alise records scoped permanent deletion receipts or blockers. Preserve other makers' work and earlier orders. Assign clean rebuilds to other makers under new numbered orders with the same IDs, starting with AGR-11 and LMP-02. Compare construction, grain scale and functional detail against FUR-07 before repeating. CORE verifies replacements in Unity.


Before each batch, every 30 minutes and after interruptions, follow https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md · Measure free space, checkpoint IDs and verify private OneDrive download, SHA-256 and reopen. Preserve verified OneDrive originals. Resume missing work only. Report blockers and next action to Alise.


Keep at most four Skykeeper macOS app bundles outside Trash across this workspace, temporary build folders, and installed copies. Check the count before and after creating or copying a standalone build. When at the limit, replace an existing build or move a superseded bundle to Trash before building another.

Reuse the current terrain review build path for successive terrain passes. Use Unity Play Mode for captures when a standalone build is unnecessary. Preserve Unity projects, assets, and captures when cleaning up app bundles.

## Local and cloud handoffs

Read README.md, coordination/work-orders.md and the relevant worklane before starting. Fetch origin, check open pull requests and use one shared branch per order named work/RF-NN. Record owner, environment, scope and dependencies in the lane file. Push the claim as the first commit. If someone has already claimed the order, coordinate with them before editing it. Never force push over another agent.

Use isolated checkouts. Keep Unity changes with matching metadata. Record test commands, evidence, unresolved risks and the next step in the same branch. Submit a pull request. One integrator reviews cross-lane changes. Work is only shared once pushed. A cloud test cannot establish native Mac performance.

Everything under docs/ is public. Keep secrets, personal information, private discussions, proprietary third-party files, production libraries and builds out of the site. Only put approved public references in docs/art. Keep private status notes out of GitHub. Use the same RF and site IDs in code and on the site.

## SK-01 through SK-06

For these six asset orders use coordination/batch-01/README.md and docs/briefs/SK-NN.md. The SK branch and deliveries/SK-NN/ record replace the RF branch and worklane for this batch only. Read the issue before claiming. GitHub issues and the site are public. Keep private storage details off GitHub.

## World integration

Read coordination/world/README.md before assembling deliveries. Record the consumer of each asset in its handoff. Only the integration lead updates coordination/world/accepted.json after independent review. Run python3 tools/world.py and python3 tools/test_world.py after dependency or review changes. When a revision changes, report downstream retests in #8.

## Team orders

Read coordination/TEAM.md and pinned issue #9 before taking a team order. Match the assigned call sign to the session and issue. Review changes at each checkpoint. The director owns scope, Alise coordinates cloud sessions and CORE handles local integration.

For all subsequent batches read coordination/HUB.md. Use one issue per order, include Batch NN, SK-NN and one call sign, and lead each deliverable checkbox with its exact inventory ID. Report in that order's own thread. The pinned #10 tracker is generated. Do not edit its body.
