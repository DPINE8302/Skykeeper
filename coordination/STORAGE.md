# Agent workspace policy

For buildings and rooms, follow the [assembly plan](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ASSEMBLY.md). Keep verified shared inputs read-only through the last active use in a scheduled group. Transfer changed work immediately.

[Director order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7758193636) applies to Alise and each cloud maker. This supersedes any earlier advice allowing production copies between tasks. OneDrive holds production originals. Only required context, orders, instructions and references persist in agent project storage.

1. Measure at startup, after interruptions, before each write, after each transfer and at every checkpoint. Alise coordinates one reservation per shared volume. Run `python3 tools/storage_gate.py . --peak-mib 120` in the actual cloud workspace, replacing 120 with the combined peak additional MiB for all writers, staging, autosaves, browser downloads and verification. Check separate scratch and download volumes too. Use the tighter platform quota if applicable. Unknown peak means no new heavy writes. The command is a preflight check, not a background service.
2. Keep at least 15 GB (15,000,000,000 bytes) free at job start and ensure combined projected writes fit safely. If the check fails, defer new disk-heavy work and offload existing work immediately. Stagger transfers and verify one file at a time. Only use recovery space that fits safely. Continue art review and dependency checks. If base system usage prevents compliance, record measured baseline and request fresh or larger storage. Never delete tools, shared caches or other people's work to hit a percentage.
3. Save each completed file or recoverable checkpoint directly to its [private OneDrive revision](ONEDRIVE.md) via the authorized cloud browser. Verify individual files by fresh download, SHA-256, authorized access and reopen with dependencies. Save the receipt and resume instructions privately. Upload pending work under Staging. Storage verification does not approve artwork. Respect publication holds.
4. Immediately remove the verified worker-side copy, readback and redundant intermediates by exact path after closing handles and confirming the original hash is unchanged. Only remove this session's own disposable files outside synced folders. Do not clear active inputs until dependents close. Never delete from OneDrive or touch unique, uncertain or unverified work. On failure preserve the affected file, retry that file and report. Remeasure actual free space. Never count the same shared volume twice.
5. In every #9 checkpoint add one line per maker with measured storage and timestamp. Include total and free GiB before and after, percent free, reclaimed bytes, remaining unverified count, volume alias and next action. Report unknown readings and blockers immediately. No private paths. A GitHub reminder cannot run the command inside an agent session.

## Rolling transfers after release

Alise is the only dispatcher per volume. Reserve all six makers together in a single plan. Run the check from that cloud volume before each dispatch. Never add independent approvals from separate snapshots. Use the lowest effective quota. A pass never lifts a director HOLD.

    python3 tools/storage_gate.py . --plan private-plan.json

Example for two makers sharing one volume. Use actual upper bounds in bytes for every writer, including Alise's own transfers. Keep the plan private. Include existing writers' remaining writes in reserved_bytes. Include any additional recovery overhead there too. The check reserves each blocked lane's readback separately. Exclude already occupied bytes from future writes.

    {"reserved_bytes":150000000,"lanes":[
      {"maker":"Finn","work_bytes":850000000,"readback_bytes":180000000,"pending_bytes":0},
      {"maker":"Kai","work_bytes":420000000,"readback_bytes":110000000,"pending_bytes":0}
    ]}

Each work estimate includes render scratch, editable checkpoint, export and browser overhead. Budget the largest fresh readback per lane separately. If a group exceeds available space, stagger large writes and recalculate. Keep active makers on independent fitting work. Do not reduce detail. A pending transfer blocks that lane's next export until resolved. Check free space again as each job starts.

1. Fetch only the ID and exact dependency versions needed. Save work in an isolated session folder. Avoid full-library sync and routine ZIP assembly.
2. On each closed output, upload via the authorized private browser and verify that one file with `python3 tools/library_verify.py ORIGINAL_FILE FRESH_DOWNLOAD`. Reopen against its dependencies. Record the digest, current OneDrive revision, access and reopen result privately before releasing the readback and retiring any closed verified source copy. Do not accumulate downloads waiting for a whole batch. Reuse a prior receipt only when both the source hash and authenticated remote version match and access still works.
3. Retry only a failed file. If OneDrive is unavailable, keep unique work safe, stop further exports on the affected lane and report immediately. Continue the cleanup protocol during HOLD. Report pending bytes, oldest pending upload age, transfer failures and actual free bytes per volume every 30 minutes. If backlog grows across two checks, drain it before adding more work.
