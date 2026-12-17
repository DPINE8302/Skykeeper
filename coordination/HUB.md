# Alise workspace

Open **Skykeeper Hub.command** in the root of a trusted checkout on your Mac. It opens [the private workspace](http://127.0.0.1:8769/#alise). Keep its Terminal window open. Stop the server with Control-C. Alternatively run `python3 tools/hub.py --open` from the repo root with Python 3.9+ and an authenticated GitHub CLI supporting gh api --slurp. Use your own GitHub account with access to DPINE8302/Skykeeper. The website never asks for a token.

The [public hub](https://dpine8302.github.io/Skykeeper/#alise) contains the same briefs, art, order prompts, planner, atlas and summarized progress. Private data is fetched only on the loopback address. Never expose this local service through a tunnel, network port or shared computer. Only run reviewed code in this checkout. Each signed-in developer can run their own copy. Private messages, order changes and checkboxes sync through GitHub, not local browser storage.

## Running the shift

1. Check launch authorization. Preparing a board does not authorize production. The director posts shift priorities on the Director’s desk. For each person, select the worker, read Brief and choose ORDER below the tasks. Include owner, expected output, constraints and proof. Review and confirm. The order appears in that worker’s private issue. A desk post alone does not broadcast six orders.
2. Agents check #9 and their issue at the start, first import, before delivery and at handoff. Reply **ACK** at the beginning of a new comment, with the order reference, call sign, real session ID, branch, access gaps and the first test. A page visit does not acknowledge work. An ORDER or HOLD in that thread resets its ACK indicator. Confirm the author in Thread. Status is self-reported, not authenticated worker presence.
3. Post UPDATE with evidence, BLOCKED with the decision needed, or HANDOFF with receipt, PR and outstanding checks. Confirm each completed task. Changes affect the shared GitHub issue. Use Discussion for cross-team questions and CORE review for independent decisions. Use HOLD for a pause. A running session has to read that instruction to act on it. This hub does not launch, wake or stop agents.
4. Review team activity and open each thread for its complete history. Every recognized order has its own issue. Open Batches for all historical and queued work. The view checks for updates every minute while visible, pausing during composition and open brief details. Use Refresh for an immediate check. Draft messages last only until reload. If a save is uncertain, read the latest thread before retrying. Only one person should edit an issue checklist at a time.

## Reading the numbers

Task counts use top-level issue checkboxes. Branch indicators come from remote work/SK-NN heads. Neither certifies a delivery. Independent approvals come from the main branch ledger checked against this checkout's world graph. Keep the checkout current. Asset totals use the current 504 catalogue IDs, separate from future planning targets. Buildings need independent records. Every room has its own review ID in the same ledger. Report missing evidence as pending.

GitHub writes require explicit confirmation and act as the account signed into gh. New messages go to the selected thread only. Checkboxes update the issue body after a fresh comparison. The hub does not change labels, create branches, approve work, upload packages or merge code. Use the established delivery and review procedures for those actions.

## Published progress

The Pages build reads all recognized orders on changes to checklists, labels, comments and main. It regenerates docs/progress.json on each deployment. A static checkout includes a dated public preview snapshot for browsing, marked previewSnapshot. Use the current GitHub issue and director’s desk for assignment and release decisions. The public file contains public catalogue IDs and names, assigned call signs, issue numbers, limited counters, fixed state labels, flags and minute-resolution timestamps. It excludes messages, files, usernames, receipts, session IDs and branch details. The page checks for a published snapshot every minute while visible. GitHub build and caching delays apply. Use the displayed snapshot time and the private dashboard to check freshness.

Begin each issue report with UPDATE · Finn · SK-01 (substitute the assigned call sign and order). ACK tracks acknowledgment only. UPDATE, BLOCKED and HANDOFF each count as one report on the worker’s own issue. Cross-team comments and general discussion stay separate. Include “tracking received” once to confirm the reminder. Check the exact asset-ID row only after a clean reimport. Checklist percentages include other work such as access checks. CORE approval requires a valid ledger entry. None of these rates estimates time remaining.

## Automatic batch discovery

Use one GitHub issue per order. Example title — `Batch 03 · SK-13 · Theo · Cottage fit`. Include the SK number and a single call sign from the six-person roster in the title. Batch can also be a batch-03 label or “Batch 03” near the start of the issue body. Use a unique number per order and never reuse the six original issues. No code change is needed. New orders may appear queued before anyone begins production.

Use one top-level checkbox per commissioned ID, starting with the exact public catalogue ID. Examples only:

- [ ] WAL-03 · Reimport the shutter bay
- [ ] L-02 · Assemble the Orchard cottage
- [ ] L-02-RM-01 · Furnish the grafting bench room

Plain ID bullets assign scope but cannot mark work built. Use prose for dependencies and test proxies. Never paste a whole dependency list as ID bullets. Only explicitly checked IDs count as team-reported builds. Other checkboxes count toward task progress. Confirm the ID against the inventory before ticking. Unknown IDs require catalogue review. The highest batch number, then highest issue number, owns the current state of a repeated ID. Historical work remains in the batch view and earlier reports stay with their writer. Counts can decrease when work reopens or scope grows.

The [pinned GitHub tracker](https://github.com/DPINE8302/Skykeeper/issues/10), README image, published CSV and Alise website use the same generated snapshot. The local hub reads live threads. Catalogue, building and room IDs are distinct. A room never inherits approval from its building. Approval stays tied to the signed-off revision, even if a replacement is in progress. The current order's checkbox cannot approve a new revision.

For room IDs use docs/data/rooms.json. IDs match Alise’s production register at 593a5558e95e75e8a95c4cf02afbb123c04ea780. Keep the IDs stable when editing floor plans. New IDs outside the registered 916 need explicit catalogue changes. The published data excludes private issue titles, notes, test logs and evidence links.

## Shift evidence

#9 owns production-hold. Alise posts CHECKPOINT · Alise alone on the first line every 30 minutes, followed by actual volume and lane measurements from ROUTINE.md. Include each maker's primary issue, first changed ID, revision or measured operation, next step, upload backlog and blocker. Each maker posts ACK on their own issue then UPDATE, BLOCKED or HANDOFF with evidence. Reserve fallback issues without acknowledging until switched. The dashboard distinguishes acknowledgments from current-order reports. A checkpoint timestamp indicates receipt only. Verify storage, quality and delivery separately.


## Overview and sheet handoffs

The overview counts team-reported builds across assets, buildings and rooms. Select a stage to see its inventory. Remaining includes unassigned, rejected and other records outside build and review. Unity signoff is independent. Activity lists the latest change per order. Open Reports on a sheet for its issue. The loopback hub can preview and confirm updates and task edits on recognized, unique studio orders. Report comments are public. Never include private receipts, links or session secrets.

In Work queue, choose a sheet and download Context JSON. It includes the sheet, reference digest, current snapshot, instructions and issue links. Check #9 and the owning issue again before work. For a downloaded ST-34 packet, verify the sheet against the checkout with `python3 tools/sheet_context.py ST-34-context.json`. The tool checks the trusted local sheet and artwork. It does not authenticate assignment, issue status or other packet fields.

At handoff, follow [the studio procedure](STUDIO-SHEETS.md). Alise uses the authorized private OneDrive browser for individual files. To compare an independent download with staging, run `python3 tools/sheet_context.py ST-34-context.json --compare STAGED READBACK` with the two private directories. The check compares relative paths, sizes and SHA-256 values. Check manifest completeness and reopen native files separately. Keep receipts private. The tool never sends messages, uploads files or grants approval.

## Usage

Open [Runtime & cost](https://dpine8302.github.io/Skykeeper/#usage). The default Combined view adds the pre-studio GitHub activity spans to the distinct signed sheet windows and the balance of the [running checkpoint](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7773684458). The early spans include idle gaps. GitHub signals count reporting activity only. Studio sheets isolates the signed period. Shared contains continuations without a complete per-maker allocation. The 6-agent projection assumes six uninterrupted slots through the published snapshot. This scenario never enters the combined history.

Keep the checkpoint's ICT timestamp, pre-reset sheet-hours and combined hours fields on each update. The site calculates at the precision of published hours, so estimates can differ by a cent from underlying timings. Maker rows distribute rounding differences. CSV exports preserve seconds. The activity chart counts reporting events, sheet and revision endpoints and the latest checkpoint, grouped in Bangkok time. It never represents processor utilization. The projection omits the activity chart. The public JSON uses simulation.entries for the combined records and simulation.projection for the hypothetical run.

USD applies [Astra Standard API rates](https://developers.openai.com/api/docs/models/gpt-6.3-astra#pricing) of $8 input and $40 output per million to the project assumption of 120,000 input and 30,000 output tokens per agent-hour. Ultra identifies the studio session configuration. Fast, long-context and separate tool charges require additional evidence. THB uses the existing separate planning rates of ฿500 and ฿2,500 per million. These values never populate provider telemetry or invoices.

[Revision windows](runtime-windows.csv) transcribes the 61 qualifying UTC windows through the 17 Dec 20:05 ICT checkpoint on #9. Add new, explicitly timed intervals with their signed issue and sheet IDs. Omit excluded diagnostics. A revision is attributed only within the checkpoint balance, after the original signed window and without overlap on the same sheet. Its duration reduces the Shared remainder. Rounded seconds are used for the ledger. Revisions with uncertain ownership remain Shared.

The default [Combined](https://dpine8302.github.io/Skykeeper/#usage) view uses THB planning rates. [Studio sheets](https://dpine8302.github.io/Skykeeper/?scope=studio#usage) and [6-agent projection](https://dpine8302.github.io/Skykeeper/?scope=continuous#usage) can be linked separately. Set currency=USD for the Standard model. Each view shows its own ICT range. The earlier GitHub report span is only one part of the combined period. The projection ends at the snapshot time and assumes all slots ran through gaps.
