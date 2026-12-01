# Reproduction and provenance

The main evidence is `results/C2/linear_verified/` and `results/C2/physical/`.
Earlier `linear/`, `linear_resource_audit/`, `profile/` and `profile_allocation_audit/`
are preserved attempts/verification, **not additional independent samples**.
Four synthetic families, two target gravities, three nested source prefixes.
No reporting seed namespace was generated or used.

Use Python 3.11 and a virtual environment, then `python -m pip install -r requirements.lock`.
The exact machine used Python 3.11.1; see environment.json for all imported versions.
Gymnasium was installed into ignored `.deps/`; its source hash is in the physical
manifest. Runtime libraries are third-party, not redistributed as project source.

Run from the repository root. On this machine the working interpreter was
`/usr/local/bin/python3`; the generic `python3` shim had an SSL problem. Replace that
absolute executable with your venv's Python. `scripts/charge.py` sets one numerical
thread and appends to the ledger. It never resets the cumulative budget.

```sh
python scripts/charge.py verify_reproduction python -m unittest discover -s tests -v
python scripts/charge.py verify_saved_results python scripts/verify_results.py
```

The second command checks archived evidence and costs. It does not collect fresh
scientific conditions. Checkpoints are locally generated pickle files; restoring
them reproduces numerical behavior, with explicitly measured buffer-sharing changes.

To reproduce the exact development experiment into a **new** output folder:

```sh
python scripts/charge.py reproduce_profile python -m sda.runner --profile --output results/reproduction_profile
python scripts/charge.py reproduce_linear python -m sda.runner --audit --verified --output results/reproduction_linear
python scripts/charge.py reproduce_physical python -c 'from sda.physical import run; run("results/reproduction_physical")'
```

Recheck the conservative gate using the new profile and the cumulative ledger before
the full command. Existing output folders cause an error instead of overwriting data.
These are archival reproduction commands, not authorization for C3/C4 or new seeds.
If the budget would be exceeded, stop. Linux users should change the lock path in
charge.py from `/private/tmp/...` to their shared `/tmp/...` (no estimator changes).
The local result verifier addresses original archived paths; compare new CSVs by
scientific columns, excluding implementation-dependent heap/checkpoint byte sizes.

`scripts/analyze.py` generates all descriptive tables and exploratory plots from saved
CSV. `scripts/check_physical_plot.py` makes the explicitly scaled physical cost plot
and saves its plotted coordinates. No plots depict a trained streaming candidate.
The analytic memory and geometry figures are labeled as such. Linear panels have
separate y scales (symlog, linear below .01); the dotted line is the .05 material
margin. Do not compare apparent line height across different panels.

Source/protocol history: initial prospective freeze was local commit `77e0af4`,
physical adapter freeze `e59fc03`, numerical allocation correction `10d921e`.
These are provenance identifiers for the local execution history, not public release
identifiers. `provenance/source_versions/` contains the relevant exact source snapshots.
Public artifacts redact machine-specific home/workspace prefixes in logs; numeric
results and source/config contents are unchanged. Original logs and Git history remain
in the isolated local workspace. `artifact_manifest.json` hashes the public package;
per-run manifests retain the source hashes actually used at execution.
