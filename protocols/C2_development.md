# C2 development protocol v1 — frozen before outcomes

Exploratory, four family units only. No p-values or population superiority claims.
All source prefixes 50/100/200, ranks 1/2/4, both fixed goals, all visits and offsets
are retained. Full matrix: 4 suites x 3 budgets x 8 visits x 6 offsets x 2 goals
x 13 arms = 14,976 evaluations (oracle included as an arm).

Arms: independent full stats; full model snapshot bank with current-visit stats;
source-centered ridge (.01); source empirical-Bayes
isotropic shrinkage (noise variance .01 divided by max(source model variance,1e-4));
pooled source+causal-target stats; fixed source mean; PCA ranks 1/2/4; joint-data-fit
rank 2; Lee Algorithm 2 LS adapted to an affine PCA rank-2 basis (zero ridge);
true-basis rank 2; true plant. ModelBank stores prior-visit snapshots, initializes
current-visit full ridge around the recalled snapshot with beta=.01, and retains
only the current visit's statistics. Zero-shot recall is exact; subsequent fitting
cannot reproduce pooled historical LS without historical stats. New labels use zero prior.
Independent gets no source data. All transfer arms have the same source tapes.
True-basis/plant arms are evaluator-only unmatched diagnostics. No physical form
exists for random linear matrices; physics reference belongs to Pendulum.

Six source regimes per family, finite offline pretraining; source models fit with .01
ridge, then mean and PCA. Joint reference fixes that mean and alternates coefficients
and basis in the trajectory LS objective for 12 steps, QR for representation only;
it is a bounded affine controlled extension of Modi's joint objective, not a theorem
reproduction. Lee reference changes exploration, horizon and affine offset, so tests
only the published identification subroutine. All offsets include source/boundary
zero-shot evaluations; old labels access only their own retained state except pooled.

Stable base and source variation follow the supplied contract. For suite 3 each target
adds a .05 orthogonal residual; suite 4 targets 0/1 add .15, while targets 2/3 replace
the low-rank perturbation with an independent .30-radius isotropic vector. Thus all
target A norms <=.9, no rejection by outcome. Generate all plants once, all source
and target tapes once with separate SeedSequence roles. Learners see only Z,Y and
the current integer label. Offline data generation does not grant future access.
Target samples are ten-step reset segments. Actions uniform [-1,1], noise N(0,.01 I).

Primary descriptive outcomes: true-plant finite-horizon LQR J and (J-J*)/max(J*,1e-8),
early new regimes at 10/20, recurrence at 0, recovery curves and worst harm. Qf=Q for
each goal; R=I, X0=I, noise included in moment propagation. Prediction/model/mismatch,
design eigenvalues, source error, all storage and time are separate diagnostics.
Retention compares return zero-shot with prior acquisition under the **same goal**.
No inference from acquired-but-poor models or stable representation to optimal control.

Failures: preserve exceptions/nonfinite results and stop affected work; no seed removal,
no comparative result replacement. Code defects may be repaired with archived failure
and causal explanation. No scientific retuning. Config/content hashes before execution.
Representative profile: one suite, one budget, complete methods/offsets/goals, separate
profile directory; counted as development, never a fresh independent sample.
Gate: charged CPU + 2 x projected remaining science + 300 <=1800.
Serialization: advisory portfolio lock plus process inspection; no simultaneous local
scientific children. Python/BLAS thread limits 1. CPU cap includes failed jobs.

Pendulum: only if pinned dependency/source and budget checks pass. Source gravities
7/9/11/13, targets 8/12 with recurrence, disjoint reset/action/eval RNG roles. Neither
gravity nor internal simulator state reaches learner; theta=atan2(obs[1],obs[0]).
Common 1-step resets in +/- .2 rad and rad/s, uniform [-1,1] torque. Fit local discrete
models/PCA and a known sine-law gravity coefficient with m=l=1, dt=.05, torque gain
known equally to all. Gravity values are evaluator-only. Closed-loop bounded-torque
near-upright cost Q=diag(1,.1), R=.001 over 30 steps; 8 common reset conditions.
True-parameter linearized controller is a **reference**, not a nonlinear optimal oracle.
Report native simulator costs, clipping and trajectory maxima. No swing-up claim.
