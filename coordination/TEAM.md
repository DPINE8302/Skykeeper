# Skykeeper studio

**Environment production only.** [Win owns characters separately](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7759986133). Never assign, build, render, fit or review characters, clothing for characters, rigs or wearable equipment. Exclude CHR-01 through CHR-12 from all queues and signoffs. Ignore figures on mixed reference sheets. Preserve earlier files.

**Check [#9](https://github.com/DPINE8302/Skykeeper/issues/9) before any work or refill.** The production-hold label or an unreleased director HOLD overrides all dispatch and restart instructions. Halt all sessions safely. Only checkpoint, private OneDrive verification, cleanup and recovery reporting may proceed. Follow the [stop order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758392079). Require both CORE RELEASE after verified recovery and removal of the label. Resume from verified work and inspect a first sample per lane before scaling.

**Cloud storage override** · Keep ≥15 GB free before starting jobs and ensure projected writes fit safely. Run the [workspace check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) before production writes. Offload each file immediately and remove verified agent-side copies. Keep only context, orders, instructions and references between tasks.

**Every delivery** follows https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ONEDRIVE.md · Upload individually accessible files. ZIP-only work remains unverified. Check the private registry before dispatch and update it after readback.

**Director override · 16 December 2026** — [Order #9](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7756855878) supersedes all Pippa dispatch instructions. No new Pippa assignments until Win lifts the rejection. See `coordination/world/rejected.json` for original issue numbers and IDs. Exclude these versions from integration, reuse and approval. Only Pippa's room contributions are affected in #424. Alise records scoped permanent deletion receipts or blockers. Preserve other makers' work and earlier orders. Assign clean rebuilds to other makers under new numbered orders with the same IDs, starting with AGR-11 and LMP-02. Compare construction, grain scale and functional detail against FUR-07 before repeating. CORE verifies replacements in Unity.


[Standing dispatch](cloud-lead.md) · Six makers during production. Check #9 and reserve the next task and fallback before handoff. Report idle slots immediately.

Before each batch, every 30 minutes and after interruptions, follow https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ROUTINE.md · Measure free space, checkpoint IDs and verify private OneDrive download, SHA-256 and reopen. Preserve verified OneDrive originals. Resume missing work only. Report blockers and next action to Alise.


[Orders and shift handoff #9](https://github.com/DPINE8302/Skykeeper/issues/9) · [Design discussion #7](https://github.com/DPINE8302/Skykeeper/issues/7) · [Integration #8](https://github.com/DPINE8302/Skykeeper/issues/8) · [Launch desk](https://dpine8302.github.io/Skykeeper/#studio)

The director is the project owner. CORE is the local Codex role. Alise is the ChatGPT cloud coordinator. Names identify responsibilities. A role has an active worker only after a real session checks in. There is no background listener. Launch one session per order. If the coordinator is offline the director can dispatch directly.

## Local team

**Director · Project owner**

- [ ] Set the goal, order of priority and scope in #9. Identify what must wait.
- [ ] Decide conflicts that change the art direction, published dimensions, schedule or world layout.
- [ ] Review the playable result with CORE before releasing the next batch.

**CORE · Local Codex**

- [ ] Translate priorities into numbered orders with asset IDs, references, interfaces, consumer and evidence. Check that two workers cannot modify the same deliverable.
- [ ] Confirm the six check-ins. Reconcile each issue, source commit, private delivery receipt and exceptions against Alise’s summary.
- [ ] Run the [integration checks](world/README.md). Request a specific fix from the original owner or record a pass in #8 with evidence. Record each part separately.
- [ ] Report what works in-engine, what remains blocked and which decision the director needs to make. Only integrate changes within the director’s authorized scope.

## Cloud team

**Alise · ChatGPT cloud lead**

- [ ] Read #9 and the [batch instructions](batch-01/README.md). Give each session its own prompt from the launch desk.
- [ ] Record who actually checked in, including access to Git, storage and 3D tools. No double claims.
- [ ] Match Finn with Kai, coordinate the cottage clearance between Theo, Aster and Fern, and route Sol’s optical interface to CORE.
- [ ] Check that every completed box has evidence. Ask for missing information on its issue. Summarize the shift in #9 and flag incomplete uploads separately.

| Call sign | Work thread | First proof | Consumer |
|---|---|---|---|
| Finn | [Cutter #1](https://github.com/DPINE8302/Skykeeper/issues/1) | Hull at waterline | Kai and RF-02 |
| Theo | [Architecture #2](https://github.com/DPINE8302/Skykeeper/issues/2) | Walkable opening | L-02 |
| Pippa | [Workshop #3](https://github.com/DPINE8302/Skykeeper/issues/3) | Press sweep | L-03 |
| Kai | [Harbour #4](https://github.com/DPINE8302/Skykeeper/issues/4) | Three joined decks | B5 |
| Fern | [Vegetation #5](https://github.com/DPINE8302/Skykeeper/issues/5) | Tree clearance | L1 |
| Sol | [Optics #6](https://github.com/DPINE8302/Skykeeper/issues/6) | Mirror pivot | S2 |

## Giving and receiving orders

Start a new [work order](https://github.com/DPINE8302/Skykeeper/issues/new?template=order.md) for new scope. For a change to an active order, use the same issue. The director or delegated lead records which instruction it replaces. Mirror the decision in #9. A call sign alone cannot authorize a change. Confirm the issuer and stay within the approved scope.

Workers read #9 and their thread at claim, first import, before upload and at handoff. Reply with the action understood, branch, session and expected proof. On HOLD save work and stop the affected task. On conflicting instructions flag blocked and ask the director for a decision. If a session ends, the next worker reads the last pushed STATUS.md and explicitly takes over before editing. Never change a peer's branch or certify your own delivery.

### Copyable reports

- ORDER · issuer · UTC · ID · owner · goal · constraints · proof · supersedes
- ACK · call sign · session · UTC · ID · branch · first proof · access gaps
- UPDATE · ID · part · result · evidence · next action
- BLOCKED · ID · impact · attempted fix · decision needed · safe work remaining
- HANDOFF · ID · revision · PR · receipt · upload verification · defects · reviewer
- REVIEW · ID · revision · accept or return · evidence · next owner

## Workspace reports

Read [the hub guide](HUB.md). Start each report with ACK, UPDATE, BLOCKED or HANDOFF on its own assigned thread. Include the call sign, session, issue, evidence and next action. Read the director’s desk separately. Never infer authorization from the dashboard.

Read [Next work](world/NEXT.md) at handoff. Existing numbered work comes first. Scope studies are proposals, never automatic assignments.

All makers and Mira follow [individual renders and QA](RENDERS.md) before handoff.

[Final QA and retests](FINAL-QA.md) belong to Mira. GitHub issues and branches are public. Never include private storage links.
