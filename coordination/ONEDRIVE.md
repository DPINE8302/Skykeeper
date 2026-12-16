# Skykeeper production library

**Environment production only.** [Win owns characters separately](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7759986133). Never assign, build, render, fit or review characters, clothing for characters, rigs or wearable equipment. Exclude CHR-01 through CHR-12 from all queues and signoffs. Ignore figures on mixed reference sheets. Preserve earlier files.

For buildings and rooms, follow the [assembly plan](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/ASSEMBLY.md). Keep verified shared inputs read-only through the last active use in a scheduled group. Transfer changed work immediately.

**Cloud storage override** · Keep ≥15 GB free before starting jobs and ensure projected writes fit safely. Run the [workspace check](https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STORAGE.md) before production writes. Offload each file immediately and remove verified agent-side copies. Keep only context, orders, instructions and references between tasks.

Alise owns the private OneDrive library and is the sole index publisher. Makers own their claimed revisions. CORE owns Unity integration. This policy supersedes ZIP-only instructions. GitHub tracks orders and approved public previews. Keep production data, private URLs and receipts in OneDrive. Use the authorized cloud browser only. Never sync a local mirror.

## Start here

In the existing private Skykeeper root, pin 00_Index. Upload the [catalog seed](world/library-seed.csv) once as Registry.csv. Merge by ID thereafter. Never overwrite live statuses with the seed. Add a Start Here document with links to Registry, Previews, History, Dependencies and migration exceptions. Use organization-approved existing permissions. Test browsing as an authorized reader. No anonymous links.

| Folder | Contents |
| --- | --- |
| 00_Index | Registry.csv, Files.csv, Dependencies.csv, History.csv, Migration.csv and Start Here |
| 01_Previews | One small current JPG per ID, grouped by category, in thumbnail view. Show ID and revision. Link to the matching version from Registry. |
| 10_Assets | Category / ID and readable name / v001 |
| 20_Buildings | Site / building ID and name / v001 |
| 30_Rooms | Site / parent ID / room ID and name / v001 |
| 40_Shared | Materials, textures, rigs and reusable dependencies under stable IDs and revisions |
| 50_World | Region / scene ID / revision, terrain, lighting, assemblies and integration reports |
| 90_Archives | Optional bulk backups by batch. Keep private. |

Find an ID or name in Registry. Open its current verified folder or its last Unity-approved revision. Browse individual files in Source, Models, Textures, Materials, Unity, Preview and QA. Use the OneDrive download action on a single file. To edit, claim the next version on the order, retrieve the editable source and pinned dependencies, and save changes in a new revision. Never overwrite released files. Use names like FUR-07_v002_BaseColor.png. Keep Unity paths, filenames and .meta pairs stable inside Unity. Preserve GUIDs across replacements. Include separate texture maps even when packed in Blender. Include individual prefabs, materials and sidecars when produced. Record missing Unity work as pending.

## Private records

- Registry has one row per ID. Keep the seed path stable. Fill verified and integrated revision links separately. Include owner, order, status, preview and date. Retain previous approved links during review.
- Files.csv has one row per file with ID, revision, relative path, private link, bytes, SHA-256, readback time, verifier and open result. Store each version's manifest alongside its payload. Record tool versions, scale, pivot, import settings and license in QA.
- Dependencies.csv records consumer ID, revision, required ID, exact revision, file or GUID, use and tested status. Query consumers before changing shared resources. Store unchanged shared files once. A revision may reference unchanged files through explicit immutable links. Never depend on an unversioned latest alias.
- Append to History.csv with timestamp, actor, ID, order, previous and new revision, changed files, reason, before/after previews, QA result and CORE decision. Log rollbacks by moving the index pointer to a verified prior release and retesting consumers.
- Migration.csv records each archive hash, member path, ID, revision, destination, verification and exception. Track unmapped files, missing sources, conflicts and quarantined items separately.

## Delivery and migration

1. Inventory existing storage first. Reconcile ID, ownership and hashes. Enforce the [director order](https://github.com/DPINE8302/Skykeeper/issues/9#issuecomment-7756855878) before migration. Never restore rejected versions. Isolate shared archives and preserve verified unrelated members before any scoped disposal. Escalate uncertain ownership. Keep other backups intact.
2. Pilot with FUR-07 if available. Verify a reader can find its preview, download one model and open its source with dependencies. Then process active work first and historical archives in small batches. Extract only safe regular members in isolated cloud staging. Reject traversal, links and excessive expansion. Deduplicate identical revisions by hash. Investigate conflicting bytes. Resume from Migration.csv.
3. Claim ID and revision. Upload loose files to the designated revision marked Staging. Compare each original with an independent fresh browser download. Use the verifier below or equivalent streamed SHA-256 with size. Check inherited access and open each file in its native tool. Check textures, references, prefab links and previews. Record unavailable tests as pending. Retry failed files only.
4. Publish Verified only after all required files and dependencies pass. Separate review states Archive only, Staging, Blocked, Verified, Changes requested, QA passed, Unity approved and Superseded. Compare identical camera angles and test in context. CORE tests imports and consumers before advancing the integrated pointer. Rejected originals never qualify.
5. Only after readback, accessibility, reopen and durable receipts, clear redundant session copies individually. Immediately retire verified agent-side working copies per STORAGE.md. Protect OneDrive sources and revisions. The scoped director deletion is a separate explicit order. Check free space before each batch, after interruptions and every 30 minutes. Report counts of archive-only, staged, verified, blocked and Unity-approved IDs, oldest unresolved ID and next action in #9. Keep private paths out of GitHub.

Run python3 tools/library_verify.py ORIGINAL READBACK on separate complete payload folders in cloud staging. Save successful output privately outside both folders. A matching byte inventory alone cannot certify usability or Unity approval.
