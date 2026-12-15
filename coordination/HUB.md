# Alise workspace

Open **Skykeeper Hub.command** in the root of a trusted checkout on your Mac. It opens [the private workspace](http://127.0.0.1:8769/#alise). Keep its Terminal window open. Stop the server with Control-C. Alternatively run `python3 tools/hub.py --open` from the repo root with Python 3.9+ and an authenticated GitHub CLI supporting gh api --slurp. Use your own GitHub account with access to DPINE8302/Skykeeper. The website never asks for a token.

The [public hub](https://dpine8302.github.io/Skykeeper/#alise) contains the same briefs, art, order prompts, planner, atlas and summarized progress. Private data is fetched only on the loopback address. Never expose this local service through a tunnel, network port or shared computer. Only run reviewed code in this checkout. Each signed-in developer can run their own copy. Private messages, order changes and checkboxes sync through GitHub, not local browser storage.

## Running the shift

1. Check launch authorization. Preparing a board does not authorize production. The director posts shift priorities on the Director’s desk. For each person, select the worker, read Brief and choose ORDER below the tasks. Include owner, expected output, constraints and proof. Review and confirm. The order appears in that worker’s private issue. A desk post alone does not broadcast six orders.
2. Agents check #9 and their issue at the start, first import, before delivery and at handoff. Reply **ACK** at the beginning of a new comment, with the order reference, call sign, real session ID, branch, access gaps and the first test. A page visit does not acknowledge work. An ORDER or HOLD in that thread resets its ACK indicator. Confirm the author in Thread. Status is self-reported, not authenticated worker presence.
3. Post UPDATE with evidence, BLOCKED with the decision needed, or HANDOFF with receipt, PR and outstanding checks. Confirm each completed task. Changes affect the shared GitHub issue. Use Discussion for cross-team questions and CORE review for independent decisions. Use HOLD for a pause. A running session has to read that instruction to act on it. This hub does not launch, wake or stop agents.
4. Review team activity and open each thread for its complete history. There are six production orders plus discussion, review and director threads. The view checks for updates every minute while visible, pausing during composition and open brief details. Use Refresh for an immediate check. Draft messages last only until reload. If a save is uncertain, read the latest thread before retrying. Only one person should edit an issue checklist at a time.

## Reading the numbers

Task counts use top-level issue checkboxes. Branch indicators come from remote work/SK-NN heads. Neither certifies a delivery. Independent approvals come from the main branch ledger checked against this checkout's world graph. Keep the checkout current. Asset totals use the current 504 catalogue IDs, separate from future planning targets. Buildings need independent records. Room plans have no separate live acceptance ledger. Report missing evidence as pending.

GitHub writes require explicit confirmation and act as the account signed into gh. New messages go to the selected thread only. Checkboxes update the issue body after a fresh comparison. The hub does not change labels, create branches, approve work, upload packages or merge code. Use the established delivery and review procedures for those actions.

## Published progress

The Pages build reads the six work issues on changes to checklists, labels, comments and main. It generates docs/progress.json only inside the deployment. The public file contains limited counters, fixed state labels, flags and minute-resolution timestamps. It excludes messages, files, usernames, receipts, session IDs and branch details. The page checks for a published snapshot every minute while visible. GitHub build and caching delays apply. Use the displayed snapshot time and the private dashboard to check freshness.

Begin each issue report with UPDATE · Finn · SK-01 (substitute the assigned call sign and order). ACK tracks acknowledgment only. UPDATE, BLOCKED and HANDOFF each count as one report on the worker’s own issue. Cross-team comments and general discussion stay separate. Include “tracking received” once to confirm the reminder. Check the exact asset-ID row only after a clean reimport. Checklist percentages include other work such as access checks. CORE approval requires a valid ledger entry. None of these rates estimates time remaining.
