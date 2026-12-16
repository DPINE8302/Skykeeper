# One final reviewer · Skykeeper

**Environment production only.** [Win owns characters separately](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7759986133). Never assign, build, render, fit or review characters, clothing for characters, rigs or wearable equipment. Exclude CHR-01 through CHR-12 from all queues and signoffs. Ignore figures on mixed reference sheets. Preserve earlier files.

Alise keeps production moving. Keep six makers while production work remains. At final review, preserve the handoff and free one slot for **Mira**. Maintain one independent QA session. If blocked, report the staffing gap and keep the queue open. Never impersonate Mira. Makers run their own checks and fix assigned defects. CORE supplies native runs and records integration decisions. Win alone authorizes release.

## Fix until verified

1. Mira checks in on [#91](https://github.com/DPINE8302/Skykeeper/issues/91) with `ACK · Mira · session ID`. Follow [render review](RENDERS.md) for each of the 492 assets, 96 buildings and 316 rooms. No self-approval. Recheck missing images, repeated layouts, material consistency, silhouette, scale, collision and accessibility. A changed model needs a fresh render and Unity evidence.
2. Reconcile all 904 IDs, fits, sites, routes, regions and the rift with CORE. Freeze a candidate after the campaign, content audit and beta checks. CORE records RC revision as the lowercase SHA-256 of the exact archived build. Keep binaries, logs containing personal data and private links off GitHub.
3. Mira opens each finding on #91 and links the maker order. Include owner, severity, ID or location, reproduction, expected and observed results and a measurable retest. Alise recalls the responsible maker for a focused patch. Preserve the previous build. A maker reports ready for retest and never closes their own finding.
4. CORE reruns the original case and adjacent dependencies on a new build. Mira checks evidence, records RETEST only on success or repeats OPEN with the same defect ID on failure. Unverified findings stay open. Escalate repeated failures to CORE for root-cause review. Keep iterating without a retry cutoff or silent waiver.
5. After the last fix, require two distinct clean runs on the same candidate. FULL follows a fresh save from storm through sunrise, including every transition, puzzle, input mode, sound and cinematic cue. REGRESSION uses returning saves, alternate routes, backtracking, interrupted loads, every prior defect and native performance traces. Check frame pacing and memory on target Mac hardware. Record PC status separately. Missing evidence or any failure resets the sequence. A new candidate repeats both runs.
6. CORE checks the logs and runs `python3 tools/finalqa.py docs/progress.json` against a fresh generated snapshot. Record FINALQA only for that exact RC hash after the check passes. Run the check again before Win’s release decision. No automated publication.

## Report format

One new project-team comment per event on #91. First line uses one of the following forms. Replace SHA256 with the actual 64 lowercase hex digits. Second line must start with `Evidence · ` followed by a public-safe proof reference. Attach the details below. Never edit history to erase a failure.

    MIRA OPEN D-001 SHA256
    MIRA RETEST D-001 SHA256
    MIRA CLEAN FULL SHA256
    MIRA CLEAN REGRESSION SHA256

The dashboard replays team reports. An invalid record appears as LOG-commentID and must be corrected. A shared GitHub account cannot independently prove who used it. CORE checks session records and native evidence before signoff.
