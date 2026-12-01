# C0–C2 feasibility results — exploratory, 2026-12-01

**Recommendation: STOP the proposed basis-refresh branch under this contract.**
The experiments support useful source transfer relative to identification from scratch,
but do not establish a material frozen-basis control failure. Simple source-aware full
identification and scalar physics explain the useful behavior without a new mechanism.
This is a bounded negative feasibility result, not a claim that changing representations
can never matter. No C3 update, rank growth, control-sensitive memory, MoE or C4 run occurred.

## Scope and independent units

Four independent development suites 310101–310104, with two related and two
misspecified suites; suite 4 includes two unrelated target perturbations. All source
budgets 50/100/200 per source, ranks 1/2/4, both goals, four target regimes, eight
visits and offsets 0/5/10/20/50/100 were retained. There are **14,976 linear evaluation
rows**, not 14,976 independent systems. Repeated budgets/visits/goals are nested;
profile/replay results are never counted as new units. Reporting namespaces untouched.

The supplied roadmap PDF was absent; the four provided Markdown documents were read
fully and preserved. The development freeze and source manifests predate outcomes.
The physical adapter was frozen before physical outcomes. The later identity-matrix
allocation repair changed no mathematical estimator or scientific protocol.

## Main linear outcomes

Below: source budget 200, goal 0, averages over four suites. Early means offsets 10/20
on first visits; return means offset 0 on second visits. J is dimensionless expected
30-step **true-plant** LQR cost including process noise and terminal cost. Normalized
excess is averaged per plant, not computed as a ratio of the aggregate means.

| Method | Early J | Early normalized excess | Return J | Return normalized excess |
|---|---:|---:|---:|---:|
| Independent | 5.952969797 | 0.026738589 | 5.803056754 | 0.000587922 |
| ModelBank | 5.952969797 | 0.026738589 | 5.803056754 | 0.000587922 |
| Prior | 5.929455413 | 0.022636675 | 5.803056857 | 0.000587986 |
| EmpiricalBayes | 5.805649119 | 0.001050937 | 5.802431305 | 0.000488338 |
| Pooled | 5.809627670 | 0.001757598 | 5.808432902 | 0.001548536 |
| BaseOnly | 5.809908511 | 0.001804311 | 5.809908511 | 0.001804311 |
| PCA1 | 5.809410589 | 0.001718629 | 5.808786857 | 0.001618188 |
| PCA2 | 5.810339143 | 0.001892871 | 5.809147562 | 0.001694346 |
| PCA4 | 5.817032972 | 0.003050962 | 5.808890590 | 0.001645263 |
| Joint2 | 5.809440209 | 0.001734763 | 5.808798605 | 0.001632580 |
| LeeLS2 | 5.810364567 | 0.001897276 | 5.809148753 | 0.001694557 |
| OracleBasis | 5.808049194 | 0.001496183 | 5.807624607 | 0.001427820 |
| OraclePlant | 5.799638120 | 0.000000000 | 5.799638120 | 0.000000000 |


All budgets/goals and per-suite outcomes are in [aggregate_summary.csv](../results/C2/aggregate_summary.csv)
and [suite_summary.csv](../results/C2/suite_summary.csv). The full paired development
differences and raw records are also retained; no p-values were calculated.

**Positive:** frozen PCA reduces early estimation burden relative to no-pretraining
independent full identification. Exact coefficient/statistics banks retain their
acquired controller costs on return: maximum absolute retention increment is 0
for PCA1/2/4, Joint2, LeeLS2, Independent and both prior banks on these deterministic
evaluations. Snapshot ModelBank differs only at floating roundoff (8.88e-16).

**Negative for C3:** the largest suite-averaged PCA2 disadvantage to the empirical-Bayes
full prior over all budgets, goals, early and return conditions is
0.005147801, below the predeclared .05 material
margin. Even the worst individual PCA2 regime/goal point in those windows is only
0.010580576 normalized excess. The base-only source mean is already below .009 in
those windows. A demand for dynamic representation updating is not demonstrated.

**Mixed:** representation error is real: maximum source-200 PCA2 target residual
is .297377610 in suite 4. It does not translate into material control harm at H=30
in these strongly stable, bounded-variation plants. Source PCA is noisy even in
related cases; source-200 maximum residuals are .072086556 and .071591859. More
rank can increase early coefficient variance. ModelBank has exact zero-shot recall,
but its weak-prior refit after new return feedback creates transients; exact full
statistics avoid losing past fitting evidence. Pooled costs can change on return
(maximum absolute increment magnitude .005777485) because one model serves distinct
plants; this is not proof of catastrophic forgetting in a correctly labeled bank.

## Maintained physical check

Gymnasium 1.2.2 Pendulum-v1 source and one-step observation law/clipping verified;
source gravities 7/9/11/13, development targets 8/12 with returns; opaque regime IDs.
Only observations (cos theta, sin theta, velocity) and actions reach estimators.
Known sine law and actuator constants are available equally to all arms; no target
gravity descriptor is supplied. Four thousand thirty-two paired rollout records,
eight reset conditions per evaluated model, three nested source budgets.

| Method | Early native cost | Return native cost |
|---|---:|---:|
| Independent | 0.176756657994 | 0.147652210373 |
| Prior | 0.147523882357 | 0.147517649671 |
| Pooled | 0.147845286921 | 0.147853727626 |
| BaseOnly | 0.147838797719 | 0.147838797719 |
| PCA1 | 0.147541842174 | 0.147540341126 |
| Physics | 0.147517541385 | 0.147517541385 |
| TrueParameter | 0.147517541385 | 0.147517541385 |


These are native 30-step costs near upright, source budget 200. Physics estimates
gravity to within 7.43e-07 after 5 or more samples,
and matches the true-parameter controller to numerical precision. The true-parameter
controller is **linearized LQR with clipping, not a nonlinear optimal oracle**.
PCA1 and source-centered full ridge also suffice in this easy family. Finite observed
torque clipping is reported, not omitted. No swing-up or hardware claim follows.
All physical records, maxima, clipping counts, trajectories, source errors, seeds and
source checksum are in [results/C2/physical](../results/C2/physical).

## Verification, failures and resource findings

Twelve numerical tests pass. Independent compact-Riccati/backward-policy-cost
reconstruction checks all 14976 saved costs; maximum relative
discrepancy 1.34e-15. There are
56 exact tape regeneration checks and
480 checkpoint continuation checks. Batch full and
coefficient fits agree with accumulated two-visit statistics. Ridge error, excitation,
rotation/translation, principal angles, loss of changed-span statistics, accumulated
projection loss and the nonzero control-gradient term have explicit fixtures.

Preserved failures: initial pip/SSL shim failure; original/replay scratch overshoot;
first restored-memory audit failure; optional metadata lookup during report assembly.
The allocation defect was localized to repeated
NumPy identity construction in this environment and fixed with an exactly equal
indexed construction. All original scientific result columns match the corrected
matrix exactly. Corrected linear peak traced allocation is 27,552,438
bytes, physical 15,557,149; both below 128 MiB. Original peak
317,282,191 bytes remains visible. All process RSS measurements are below 2 GiB.
The first physical symlog chart had an unhelpful return-panel autoscale; the checked
chart uses labeled linear zoom and saves plot coordinates. Data did not change.

Checkpoint serialization does not preserve shared backing buffers across distinct
NumPy views. Full-prior banks use 1,632 online array bytes but 2,208 after restore.
This is an accounting limitation, not numerical checkpoint failure; it is measured
and reported rather than hidden by a changed denominator.

Charged local CPU currently **438.076138 / 1,800 seconds**, including failed jobs,
verification replays, analysis and a 120-second routine allowance. Ledger remains
append-only through packaging; authoritative final total is [RESOURCE_LEDGER.md](../RESOURCE_LEDGER.md).
One scientific worker and one numerical thread; CPU only, no paid service. Remaining
budget is not permission for another research stage.

## Actual deployed state and pretraining

Representative final four-regime bank inventories (same array sizes across suites):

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


Array bytes are not total memory. Reachable heap counts Python objects/metadata once
and is distinct from process RSS, allocator overhead and serialized file size. Oracle
rows are unmatched evaluator diagnostics; their empty learner bank is not a zero-memory
deployable control solution. All offline source tapes, model estimates, SVD/ALS scratch,
pretraining CPU and target updates are separately recorded in spectra/timings.

Analytically, full snapshots use 24R numbers; rank-2 snapshots use 72+2R and are
smaller only at R>=4. If coefficients and exact stats are both cached, 72+7R is
smaller than 24R only at R>=5; at R=4, 800 vs 768 bytes. Our fixed-basis code stores
stats only, reconstructing coefficients: 72+5R=92 numbers=736 bytes vs full-stat
180 numbers=1,440 bytes. This is an established fixed-representation saving, not a
streaming contribution. ModelBank's current stats and retained prior make its measured
1,320 bytes larger than its 768-byte snapshots alone.

Unique linear acquired data: 4,800 source and 3,200 target transitions. Source-prefix
processing across all three budgets totals 8,400 transitions per source-fitting
procedure, with overlap explicitly shared. Each target-updating arm processes 9,600
target transitions across those budgets. Source data are never free for PCA alone.
Physical acquired data: 800 source and 400 target transitions; evaluation uses
120,960 simulator steps plus two source-contract check steps. Evaluation is not fed
back to training. Model/controller solve counts and per-arm timings include observer
work and should not be interpreted as production latency.

## Prior-art and scientific limitations

The [primary-source matrix](prior_art.md) documents shared identification, misspecified
basis control, incremental SVD, subspace tracking, priors and lifelong bases. ELLA
already updates a shared basis while retaining old coefficients. Transport and angle
identities are standard. Joint2/LeeLS2 are explicitly adapted references; they are
not faithful full algorithm reproductions and do not support a superiority claim
over published methods. Narendra's full text remains inaccessible; ELLA's full
supplement and all later work were not exhaustively checked. DFW and PBML full
training were not run. These are limitations, not novelty evidence.

The stable generator, small variation and short horizon make the null easy to satisfy;
this may explain why even BaseOnly performs well. Four suites provide no confirmatory
population claim. The physical family is deliberately simple and known-form. Current
causal isolation is by explicit APIs and tests, not a separate security boundary.
No evidence justifies automatic benchmark hardening, basis-refresh training or a new
rank/regularization sweep to rescue the hypothesis. Return to scientific review.
