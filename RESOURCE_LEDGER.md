# Resource ledger — C0–C2

Authoritative cumulative local CPU includes failures, repeated verification, analysis
and a declared 120-second routine allowance (shells, source inspection, editing,
packaging and observer overhead outside separately metered children). Remote model/
search service compute is not measured local CPU. Scientific children are serialized
with an advisory portfolio lock; BLAS thread count is verified at one. No GPU or paid
cloud computation. An unrelated background market-data stream was observed and left
untouched; no other active portfolio scientific job remained before our profile.

**Charged CPU: 438.076138 / 1800 seconds. Remaining: 1361.923862.**

| Attempt | CPU seconds | Exit | Peak process RSS bytes |
|---|---:|---:|---:|
| routine_allowance | 120.000000 | allowance | not measured |
| dependency_install | 0.441118 | 1 | 43417600 |
| dependency_install_absolute | 0.638660 | 0 | 62816256 |
| fixtures | 0.132051 | 0 | 37617664 |
| profile | 6.475490 | 0 | 53559296 |
| linear_matrix | 76.424914 | 0 | 141852672 |
| verify_allocations | 0.255726 | 0 | 47644672 |
| verify_inventory_probe | 1.854038 | 0 | 26574848 |
| verify_resource_replay | 74.347654 | 0 | 175063040 |
| verify_allocation_sites | 6.233522 | 0 | 67518464 |
| verify_identity_probe | 0.321569 | 0 | 132136960 |
| verify_fixed_utilities | 0.145995 | 0 | 35422208 |
| verify_corrected_matrix | 72.532768 | 0 | 109985792 |
| pendulum_development | 22.900207 | 0 | 50348032 |
| report_analysis | 35.193033 | 0 | 144064512 |
| verify_results | 10.031350 | 1 | 90292224 |
| verify_final_fixtures | 0.134958 | 0 | 35192832 |
| verify_results_corrected_accounting | 8.740175 | 0 | 128057344 |
| verify_plot | 0.462586 | 0 | 71663616 |
| report_plot_scale | 0.468645 | 0 | 71794688 |
| report_write | 0.110298 | 1 | 45072384 |
| report_write_metadata_fix | 0.121436 | 0 | 45236224 |
| report_write_final | 0.109945 | 0 | 45056000 |

The 300-second reporting reserve is inside the cap. The preflight conservative bound
was 1,249.334359 <=1,800. Verification/report rows are allowed to use the reserve;
the final package does not spend unused budget on another hypothesis.

Original/replay traced allocation exceeded 128 MiB; corrected linear peak 27,552,438
bytes and physical peak 15,557,149 satisfy it. All observed process RSS <2 GiB.
Tracemalloc covers tracked allocations, not every native allocation; process RSS
provides a separate bound. Analysis plotting is reporting overhead, not learner scratch.

Source pretraining CPU/data/workspace per suite-budget is in linear_verified/spectra.json;
per-arm update/evaluation CPU and solver counts are in timings.json. These include
instrumentation overhead. Joint pretraining includes repeated source passes; no claim
of a single pass. Unique source/target transition counts and reused prefixes are in
the complete report. Persistent arrays, metadata, serialization and restored arrays
are separately recorded in memory.csv and checkpoint_memory.csv. Evaluator data,
truth and archived checkpoints are inaccessible through learner update APIs, and
are never reread by learners during the experiment.

Exact final bank inventories (four regimes; CPython object sizes are platform-specific):

| Method | Online array bytes | Restored array bytes | Reachable Python heap bytes | Serialized bank bytes |
|---|---:|---:|---:|---:|
| Independent | 1440 | 1440 | 3953 | 1980 |
| ModelBank | 1320 | 1320 | 3545 | 1762 |
| Prior | 1632 | 2208 | 4753 | 2854 |
| EmpiricalBayes | 1632 | 2208 | 4753 | 2854 |
| Pooled | 360 | 360 | 1508 | 625 |
| BaseOnly | 192 | 192 | 671 | 333 |
| PCA1 | 448 | 448 | 3421 | 1073 |
| PCA2 | 736 | 736 | 3709 | 1361 |
| PCA4 | 1408 | 1408 | 4381 | 2033 |
| Joint2 | 736 | 736 | 3709 | 1361 |
| LeeLS2 | 736 | 736 | 3709 | 1361 |
| OracleBasis | 736 | 736 | 3837 | 1361 |
| OraclePlant | 0 | 0 | 64 | 5 |
