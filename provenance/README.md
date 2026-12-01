# Source and publication provenance

`source_versions/index.json` gives full local commit/tree IDs, local timestamps
and SHA-256 hashes. Files beneath each revision are exact Git blobs, including
the prospective config/protocol and classical code. These local timestamps are
provenance, **not independent timestamped preregistration**. The public release
has its own Git history and commit identifier.

The primary corrected linear manifest matches all source blobs in `10d921e`;
`source_audit.json` records the check. Final linear code only adds a safe separate
output destination. The original freeze is `77e0af4`, and the physical contract
freeze is `e59fc03`.

The physical run recorded its upstream Gymnasium source/config checksums but did
not save the adapter's own source checksum. Its final adapter adds allocation
instrumentation and safe output-path controls to the frozen scientific rules.
Intermediate uncommitted diagnostic runner versions were not all snapshotted.
These are explicit provenance limitations. They do not create fresh independent
evidence or justify an exact execution-source claim beyond the recorded hashes.

Public logs/manifests replace machine-specific home prefixes. The transformation
record gives original and public hashes; all numeric data, source/config files,
checkpoints, failed logs and figures are retained. Dependencies, caches and private
Git metadata are excluded. Original logs/history remain in the isolated local
workspace. `../artifact_manifest.json` hashes every public file except itself and
Git internals. This export does not add a license to third-party source material.
