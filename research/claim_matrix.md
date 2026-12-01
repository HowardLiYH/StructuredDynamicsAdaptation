# Claim-to-evidence matrix — initial feasibility only

All empirical claims below are **exploratory**. The inferential population is the
four realized development suites 310101–310104, not an unspecified population of
plants. Budgets, goals, visits and regimes are nested within suites. Per-suite
ranges and all paired differences are supplied; no confidence or noninferiority
claim is made from four development units. Reporting namespaces remain unopened.

Linear evidence uses local source freeze `10d921e` (exact full revision and hashes
in `../provenance/source_versions/`), the unchanged development config, and
`../results/C2/linear_verified/`. Original results and diagnostic replays are not
additional independent evidence. Physical adapter freeze is `e59fc03`; execution
also added allocation instrumentation. See the provenance README for that limit.

| Claim | Exact evidence and comparator | Size / uncertainty / assumptions | Unresolved alternative or boundary |
|---|---|---|---|
| Fixed source structure improves early learning compared with fitting from scratch in these fixtures. | `aggregate_summary.csv`, source 200, goal 0, `new_early`: PCA2 versus Independent. | Mean true 30-step J 5.810339143 versus 5.952969797; oracle 5.799638120. Early averages offsets 10/20. Per-suite results in `suite_summary.csv`; no population CI. | Finite source pretraining is an information advantage; full source-aware priors are necessary controls. |
| The data do not justify a new streaming basis update under the frozen material margin. | `paired_development_differences.csv`: PCA2 minus EmpiricalBayes, all budgets/goals, early and return windows. | Largest suite-level normalized difference .005147801 versus prespecified .05. Worst PCA2 individual normalized excess .010580576 in those windows. | Stable small-variation plants and H=30 may hide harder control failures. This is not proof of equivalence or impossibility in other applications. |
| Out-of-span mismatch is real but small control harm accompanies it here. | `linear_verified/raw.csv`: PCA2 representation residual versus true plant; same rows' true cost. | Suite 4 source-200 maximum residual .297377610; includes unrelated targets. Model error and cost have different units. | Source noise also contributes; geometric mismatch alone cannot identify a useful control intervention. |
| Exact banks retain acquired performance on labeled return. | `summary.json` retention increments and raw offset-0 return costs versus preceding acquired costs. | Zero observed delta for fixed banks/full stats; ModelBank roundoff 8.88e-16; pooled maximum absolute delta .005777485. | Acquired performance can be poor. ModelBank weak-prior refits introduce return transients; observed labels are assumed. |
| Simple known-form physics suffices for this external development check. | `physical/raw.csv`, `physical_summary.csv`: Physics versus TrueParameter. | Early/return native costs approximately .147517541385; maximum fitted gravity error after >=5 transitions 7.43233e-7. Two target gravities, eight paired reset conditions, three reused source prefixes. | Near upright, almost noise-free observations, known sine law. Reference is clipped linearized LQR, not nonlinear optimum or hardware. |
| Fixed-basis storage can be smaller than exact full-stat banks, but low rank alone is not a compression claim. | `linear_verified/memory.csv`, `checkpoint_memory.csv`, `verification.json`; analytic figure `memory_scaling.png`. | At four regimes, rank-2 stats-only bank 736 array bytes versus full stats 1,440. Full-prior arrays 1,632 online / 2,208 restored. Coefficients-plus-stats rank-2 representation costs 800 versus 768 snapshot bytes. | Heap, shared source state, serialization, offline scratch and RSS are separately charged. No matched-byte confirmatory frontier was run. |
| Numerical identities and recorded costs pass independent checks. | Twelve tests; `verification.json`; all attempt logs. | 14,976 reconstructed costs, max relative difference 1.34448e-15; 56 exact tapes; 480 checkpoint continuations. | Finite fixtures do not prove an implementation universally correct. API isolation is not a security sandbox. |
| Corrected execution fits the declared resource envelope. | Append-only ledger, `resource_repair_verification.json`, completion records. | Original scientific columns exactly unchanged; corrected traced peaks 27,552,438 linear / 15,557,149 physical bytes. Original 317,282,191-byte overshoot preserved. Final charged CPU in `../RESOURCE_LEDGER.md`. | Tracemalloc is not all native memory; process RSS is separately reported. Timings include instrumentation. |
| No algorithmic or theorem novelty is established. | `prior_art.md` primary-source matrix and `mathematics.md` derivations. | Shared identification, fixed-basis misspecification, incremental SVD, projection transport and ELLA coefficient retention are established. | Selected reading, blocked full Narendra text, unexamined ELLA supplement, adapted Lee/Modi references and unimplemented DFW/PBML prevent exhaustive novelty or superiority claims. |

CSV/JSON paths in the table are relative to `../results/C2/`. All methods share
exogenous data and goals; source budgets, pretraining cost and unmatched oracle
information are explicit. No claim here requires advancing to C3 or C4.
