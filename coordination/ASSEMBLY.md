# Building and room assembly

Alise plans one shared read-only kit per accessible workspace. Use this after asset production with the existing pilot, fit and Unity gates. A plan never authorizes a dispatch. The [download schedule](https://dpine8302.github.io/Skykeeper/assembly.csv) groups up to ten buildings with overlapping recipes. It lists every room, purpose, full inputs, first fetch and last use. Quantities are placements, not downloads. Site-wide scenery stays in its site pass.

1. Select only ready buildings. Resolve missing foundation, roof, placement and room-specific dependencies with CORE. Pin exact releases including linked textures, materials, scripts and .meta files. Use approved sources only. Run the private plan below. Allocate one downloader per shared volume. Separate machines need independent copies. Never synchronize the entire library.
2. Fetch each missing file by verified SHA-256 once. Validate bytes before use. Expose the pinned paths read-only. Preserve GUIDs and paths even when two files share bytes. One owner per scene or prefab. Alise tracks active readers and reserved next uses, including simultaneous reviews. Count the kit once plus all private scratch copies, import caches, exports, staging and readbacks. Check actual free bytes before each dispatch.
3. Build the shell and individual room prefabs as distinct work units. Reuse linked modules. Vary the facade, roofline, approach, wear, occupation, furnishings, lighting and story clue to suit the address. Preserve narrative function and planned door, circulation and dimensions. Compare neighboring buildings at player height. Edit instances or create a versioned variant for unique geometry. Never edit the shared master in place.
4. Upload only changed sources, assemblies, variants, previews, QA and the complete pinned dependency manifest to private OneDrive. Verify each changed file immediately, reconstruct with only the manifest and exact versions, then reopen and check references. Test entry, every room, exit and reload in Unity. Record independent room and building decisions. Keep shared content in a common Unity dependency group and check the actual build for duplication.
5. Clear verified disposable outputs after readback. Last use is an eviction candidate only. Require zero active readers, no pending verification or next reservation and unchanged hash. Carry matching references directly to the next ready group when capacity permits. Discard an idle kit after the last group. If storage tightens, evict unused verified inputs first, shorten the next group and remeasure. Never delete an authoritative or unverified file, OneDrive content or a synced path. If a transfer fails, retry that file only.

## Run in the cloud workspace

Generate a public planning CSV with `python3 tools/assembly_plan.py`. For real dispatch use `python3 tools/assembly_plan.py --private pinned.json > staging.json` outside Git, with the script path adjusted to the checkout. Check exit status before using output. Keep both manifests private. The input structure below is deliberately incomplete so a missing pin blocks staging.

```json
{
  "ready": ["L-02"],
  "free_bytes": 19000000000,
  "reserve_bytes": 1500000000,
  "additional": {"L-02": []},
  "assets": {
    "WAL-01": {
      "revision": "v001",
      "verified": true,
      "files": {"Models/wall.fbx": {"sha256": "replace with actual digest", "bytes": 12345}}
    }
  }
}
```

Alise builds this snapshot from the private registry and receipts for each reachable volume. List all eligible addresses in priority order. Include every recipe ID and flatten the complete dependency list for each address into additional, including custom room additions. Include all required files per pinned revision. Separate incompatible revisions into different plans. Reserve the measured peak for the entire group excluding the shared input bytes. Count any extra physical copies needed for independent import paths. The conservative planner keeps 15 GB available after staging and reserved work. Replan after each group or version change. Small groups are valid. Never waive the 15 GB dispatch check.

The first_use and last_use lists identify unique file digests within that planned group. Resolve digests through the private manifest. A verified cache hit skips the fetch. Check the actual last reader before eviction regardless of planned order. The tool cannot see remote storage or verify the truth of the input receipts. Record actual fetched bytes, hits, retries and peak usage in the next checkpoint.
