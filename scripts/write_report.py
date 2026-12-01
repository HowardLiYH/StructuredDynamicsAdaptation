"""Assemble the review package solely from archived evidence."""
import json,csv,pathlib,importlib.metadata,platform,sys,hashlib,subprocess
p=pathlib.Path('results/C2');s=json.loads((p/'summary.json').read_text());v=json.loads((p/'verification.json').read_text())
ledger=[json.loads(x) for x in (p/'resource_ledger.jsonl').read_text().splitlines()];cpu=sum(x['cpu_seconds'] for x in ledger)
raw=list(csv.DictReader((p/'linear_verified/raw.csv').open()));memory=list(csv.DictReader((p/'linear_verified/memory.csv').open()))
def agg(m,stage):return next(x for x in s['aggregate'] if x['budget']==200 and x['goal']==0 and x['method']==m and x['stage']==stage)
methods=list(dict.fromkeys(r['method'] for r in raw));table='| Method | Early J | Early normalized excess | Return J | Return normalized excess |\n|---|---:|---:|---:|---:|\n'
for m in methods:
    a=agg(m,'new_early');b=agg(m,'return_zero');table+=f"| {m} | {a['mean_J']:.9f} | {a['mean_normalized_excess']:.9f} | {b['mean_J']:.9f} | {b['mean_normalized_excess']:.9f} |\n"
memtable='| Method | Online array bytes | Restored array bytes | Reachable Python heap bytes | Serialized bank bytes |\n|---|---:|---:|---:|---:|\n'
for m in methods:
    r=next(x for x in memory if x['method']==m and x['suite']=='310104' and x['budget']=='200' and x['visit']=='7')
    memtable+=f"| {m} | {r['ndarray_bytes']} | {v['restored_ndarray_bytes'][m]} | {r['reachable_heap_bytes']} | {r['checkpoint_bytes']} |\n"
phys='| Method | Early native cost | Return native cost |\n|---|---:|---:|\n'
for m in ['Independent','Prior','Pooled','BaseOnly','PCA1','Physics','TrueParameter']:
    a=next(x for x in s['physical'] if x['budget']==200 and x['method']==m and x['stage']=='new_early')
    b=next(x for x in s['physical'] if x['budget']==200 and x['method']==m and x['stage']=='return_zero')
    phys+=f"| {m} | {a['mean_native_J']:.12f} | {b['mean_native_J']:.12f} |\n"
material_rows=[r for r in raw if r['method']=='PCA2' and ((r['recurrence']=='0' and r['offset'] in ['10','20']) or (r['recurrence']=='1' and r['offset']=='0'))]
maxpca=max(float(r['normalized_excess']) for r in material_rows)
science_status='COMPLETE_WITH_DOCUMENTED_LIMITATIONS'
report=f'''# C0–C2 feasibility results — exploratory, 2026-12-01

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

{table}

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
{s['max_pca2_disadvantage_to_empirical_bayes']:.9f}, below the predeclared .05 material
margin. Even the worst individual PCA2 regime/goal point in those windows is only
{maxpca:.9f} normalized excess. The base-only source mean is already below .009 in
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

{phys}

These are native 30-step costs near upright, source budget 200. Physics estimates
gravity to within {s['physics_max_gravity_error_after5']:.3g} after 5 or more samples,
and matches the true-parameter controller to numerical precision. The true-parameter
controller is **linearized LQR with clipping, not a nonlinear optimal oracle**.
PCA1 and source-centered full ridge also suffice in this easy family. Finite observed
torque clipping is reported, not omitted. No swing-up or hardware claim follows.
All physical records, maxima, clipping counts, trajectories, source errors, seeds and
source checksum are in [results/C2/physical](../results/C2/physical).

## Verification, failures and resource findings

Twelve numerical tests pass. Independent compact-Riccati/backward-policy-cost
reconstruction checks all {v['independent_cost_checks']} saved costs; maximum relative
discrepancy {v['max_relative_cost_reconstruction_error']:.3g}. There are
{v['tape_exact_regeneration_checks']} exact tape regeneration checks and
{v['checkpoint_next_step_checks']} checkpoint continuation checks. Batch full and
coefficient fits agree with accumulated two-visit statistics. Ridge error, excitation,
rotation/translation, principal angles, loss of changed-span statistics, accumulated
projection loss and the nonzero control-gradient term have explicit fixtures.

Preserved failures: initial pip/SSL shim failure; original/replay scratch overshoot;
first restored-memory audit failure; optional metadata lookup during report assembly.
The allocation defect was localized to repeated
NumPy identity construction in this environment and fixed with an exactly equal
indexed construction. All original scientific result columns match the corrected
matrix exactly. Corrected linear peak traced allocation is {v['linear_traced_peak']:,}
bytes, physical {v['physical_traced_peak']:,}; both below 128 MiB. Original peak
317,282,191 bytes remains visible. All process RSS measurements are below 2 GiB.
The first physical symlog chart had an unhelpful return-panel autoscale; the checked
chart uses labeled linear zoom and saves plot coordinates. Data did not change.

Checkpoint serialization does not preserve shared backing buffers across distinct
NumPy views. Full-prior banks use 1,632 online array bytes but 2,208 after restore.
This is an accounting limitation, not numerical checkpoint failure; it is measured
and reported rather than hidden by a changed denominator.

Charged local CPU currently **{cpu:.6f} / 1,800 seconds**, including failed jobs,
verification replays, analysis and a 120-second routine allowance. Ledger remains
append-only through packaging; authoritative final total is [RESOURCE_LEDGER.md](../RESOURCE_LEDGER.md).
One scientific worker and one numerical thread; CPU only, no paid service. Remaining
budget is not permission for another research stage.

## Actual deployed state and pretraining

Representative final four-regime bank inventories (same array sizes across suites):

{memtable}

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
'''
pathlib.Path('research/baseline_feasibility.md').write_text(report)
decision={
 'project':'C','stage':'C0-C2','status':'COMPLETE','hypothesis_status':'MIXED',
 'current_question':'Does a material frozen-basis control limitation survive strong source-aware and physics baselines?',
 'closest_prior_art':[
 {'source':'Lee et al. L4DC 2024','exact_overlap':'misspecified fixed-basis identification and adaptive LQR','remaining_gap':'finite-memory recurring-regime transport not established'},
 {'source':'Modi et al. Automatica 2024','exact_overlap':'joint learned shared LTI basis and misspecification','remaining_gap':'sequential retention under matched bytes not established'},
 {'source':'ELLA ICML 2013','exact_overlap':'online basis update while retaining old coefficients','remaining_gap':'projecting stored dynamics with finite-data control guarantees unproved'}],
 'mathematics':{'established':'ridge/RLS, projection transport, principal-angle geometry, Bellman performance difference',
 'verified_derivations':'research/mathematics.md; twelve fixtures and independent cost audit',
 'open_proof_obligation':'No new sequential control or cumulative-drift theorem proved'},
 'strongest_baseline':{'method':'EmpiricalBayes full prior; scalar Physics on Pendulum','outcome':{'linear_early_J':agg('EmpiricalBayes','new_early')['mean_J'],
 'linear_early_normalized_excess':agg('EmpiricalBayes','new_early')['mean_normalized_excess'],
 'linear_return_J':agg('EmpiricalBayes','return_zero')['mean_J'],'physical_early_J':.1475175413851548},
 'resource_use':{'full_prior_online_array_bytes':1632,'full_prior_restored_array_bytes':2208},
 'limitations':'four development suites; easy known-form external family; descriptive results'},
 'nontrivial_problem_exists':'NO','candidate_needed':'NO',
 'external_development_check':{'status':'COMPLETE','source_and_version':'Gymnasium 1.2.2 Pendulum-v1',
 'finding_or_blocker':'One-parameter sine-law fit and fixed baselines suffice near upright; no nonlinear optimum claim'},
 'verification':{'passed':v,'failures':['SSL dependency attempt','NumPy eye allocation persistence, repaired with exact output parity',
 'restored view-sharing byte expectation corrected; numerical parity passes',
 'optional cloudpickle metadata absent; report now records null without changing experiments'],'artifacts':'results/C2/verification.json and all attempt logs'},
 'resources':{'cpu_charged':cpu,'cap':1800,'peak_rss':max(x.get('peak_rss_bytes',0) for x in ledger),
 'memory_accounting':'online arrays, reachable heap, restored arrays, serialized banks, source/scratch and process RSS separately'},
 'claims_supported':['Finite-source structure improves early cost over independent identification in these fixtures',
 'Classical fixed banks preserve acquired costs at exact regime returns','Simple full priors and physics leave no material C3 gap under the frozen threshold'],
 'claims_not_supported':['novelty','population superiority','need for streaming basis refresh','global nonlinear stability','compression from low rank alone'],
 'recommendation':'STOP','next_single_hypothesis_and_gate':'NONE authorized; scientific review only. Reopening needs an application-grounded new question and separate prospective approval.',
 'source_and_reproduction_paths':['REPRODUCE.md','configs/development.json','results/C2/linear_verified','results/C2/physical'],
 'reporting_runs_executed':0,'qualification':'COMPLETE bounded feasibility with explicit literature/reproduction limitations; NO refers only to material gap in this tested contract'}
pathlib.Path('decision.json').write_text(json.dumps(decision,indent=2))
pathlib.Path('decision.md').write_text(f'''# Gate decision — C0–C2 — 2026-12-01

**STOP the proposed streaming basis-refresh branch; return for scientific review.**

Status: bounded feasibility complete, with documented literature and reproduction
limitations. Scientific hypothesis: **MIXED**. The implementation verifies; a new
algorithm is not justified by this evidence.

- Source-trained fixed PCA helps relative to no-pretraining independent identification.
- A full empirical-Bayes source prior is stronger on average: early true LQR J
  **5.805649119**, versus PCA2 **5.810339143**, independent **5.952969797**, oracle
  **5.799638120** (source 200; Q=I; average at 10/20 on new regimes).
- Across every budget/goal, the largest suite-level PCA2 disadvantage to that prior
  is **0.005147801** normalized cost units; the frozen material margin was **0.05**.
  Worst individual PCA2 point in these windows is **{maxpca:.9f}**.
- Representation mismatch exists, including unrelated targets. It does not create
  material control harm in these stable short-horizon fixtures. Exact labeled banks
  recall acquired performance with zero observed increment.
- Maintained Pendulum confirms the disconfirming alternative: the one-parameter
  physics fit matches the true-parameter linearized controller (cost **0.147517541385**).
  It is not a nonlinear optimality or swing-up result.

Known ridge/RLS, transport and principal-angle identities were derived and tested;
no novel theorem is claimed. ELLA is a close antecedent for basis refresh with old
coefficients. Full Narendra text, ELLA supplement and full DFW/PBML reproductions
remain limitations; these do not support a novelty claim.

All positive, negative and mixed results, failed attempts and numerical-only repairs
are preserved. Corrected scientific rows match the original exactly. Twelve tests,
14,976 independent cost reconstructions, 56 tape regenerations and 480 checkpoint
continuations pass. Both online and restored memory sizes are reported.

Resources: {cpu:.6f} CPU-seconds charged before final packaging, cap 1,800; see
[authoritative ledger](RESOURCE_LEDGER.md). One worker/thread, CPU-only. Linear and
physical traced peaks are 27,552,438 and 15,557,149 bytes. Original scratch overshoot
is archived, not erased. No reporting runs executed.

No distinct material frozen-basis limitation survived, so no C3/C4 proposal is
advanced. **Do not train another stage, modify the scientific algorithm or expand
the benchmark automatically.** If the supervisor reopens this branch, require a
new application-grounded hypothesis, prior-art distinction, matched resource
contract, fresh prospective evidence and explicit approval. Stopping is the current
scientific recommendation, not a claim that the wider research topic is impossible.

[Complete report](research/baseline_feasibility.md) · [Machine-readable common memo](decision.json)
· [Raw results](results/C2/linear_verified/raw.csv) · [Reproduction](REPRODUCE.md)
''')
pathlib.Path('README.md').write_text(f'''# Structured Dynamics Adaptation — C0–C2 feasibility review

**Complete. Recommendation: STOP the streaming basis-refresh branch and review the science.**
Exploratory evidence supports finite-source transfer, but simple full priors, fixed
bases and one-parameter physics leave no material need for a new updating algorithm.

[Decision](decision.md) · [Complete results](research/baseline_feasibility.md) ·
[Progress](PROGRESS.md) · [Resources](RESOURCE_LEDGER.md) · [Reproduction](REPRODUCE.md)

Four synthetic suites, all source budgets 50/100/200, ranks 1/2/4, 13 arms, two goals,
14,976 linear evaluations; maintained Gymnasium Pendulum check with 4,032 rollouts.
Twelve fixtures and independent reconstruction checks pass. All attempts preserved.
No confirmatory runs, C3 streaming update, rank growth, MoE or C4 experiment.

At source 200 and Q=I, early true LQR cost is 5.805649119 for a full source-aware prior,
5.810339143 for PCA2 and 5.952969797 for independent fitting (oracle 5.799638120).
Maximum suite-level PCA2 deficit to the prior across all budgets/goals is .005147801,
below the frozen .05 material threshold. On Pendulum, scalar physics matches the
true-parameter linearized reference at native cost .147517541385.

![All baseline adaptation curves](results/C2/figures/adaptation_source200_goal0.png)
![Maintained physical development check](results/C2/figures/pendulum_adaptation_checked.png)

## Read the evidence

- [Problem and falsifier](research/question.md), [primary-source matrix](research/prior_art.md),
  [derivations](research/mathematics.md), [decision history](research/decisions.md).
- [Claim-to-evidence matrix](research/claim_matrix.md), [source provenance](provenance/README.md).
- [Frozen development protocol](protocols/C2_development.md), [physical adapter](protocols/Pendulum_adapter.md),
  [configuration and seed namespaces](configs/development.json).
- [All per-suite summaries](results/C2/suite_summary.csv), [all-budget/goal summaries](results/C2/aggregate_summary.csv),
  [physical summaries](results/C2/physical_summary.csv), [verification](results/C2/verification.json).
- [Raw linear evidence](results/C2/linear_verified), [physical evidence](results/C2/physical),
  [all figures](results/C2/figures), [append-only CPU ledger](results/C2/resource_ledger.jsonl).

The lifecycle governs methodology; coordination README governs resources; the Option C
implementation is a roadmap; PROMPT_C authorizes C0–C2 only. All four supplied files
were read fully before work and are preserved in `inputs/`. The separately mentioned
roadmap PDF was not supplied. User explicitly authorized this **public** GitHub
repository on 2026-12-01. Public release: HowardLiYH/StructuredDynamicsAdaptation.

Limitations: four development families, easy near-upright known-form physics,
published-reference adapters rather than full reproductions, incomplete access to
one closest multiple-model paper, no novelty or population-superiority claim.
The current scientific contract ends here. Further work requires scientific review.
''')
resource='''# Resource ledger — C0–C2

Authoritative cumulative local CPU includes failures, repeated verification, analysis
and a declared 120-second routine allowance (shells, source inspection, editing,
packaging and observer overhead outside separately metered children). Remote model/
search service compute is not measured local CPU. Scientific children are serialized
with an advisory portfolio lock; BLAS thread count is verified at one. No GPU or paid
cloud computation. An unrelated background market-data stream was observed and left
untouched; no other active portfolio scientific job remained before our profile.

'''
resource+=f'**Charged CPU: {cpu:.6f} / 1800 seconds. Remaining: {1800-cpu:.6f}.**\n\n'
resource+='| Attempt | CPU seconds | Exit | Peak process RSS bytes |\n|---|---:|---:|---:|\n'
for x in ledger:resource+=f"| {x['name']} | {x['cpu_seconds']:.6f} | {x.get('exit_code','allowance')} | {x.get('peak_rss_bytes','not measured')} |\n"
resource+='''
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

'''+memtable
pathlib.Path('RESOURCE_LEDGER.md').write_text(resource)
def installed_version(name):
    try:return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:return None
environment={'python':sys.version,'platform':platform.platform(),'packages':{name:installed_version(name) for name in
 ['numpy','scipy','matplotlib','threadpoolctl','gymnasium','farama-notifications','cloudpickle','typing-extensions','contourpy','cycler','fonttools','kiwisolver','packaging','pillow','pyparsing','python-dateutil','six']},
 'missing_metadata_note':'Null means distribution metadata absent; cloudpickle was not used by these experiments (checkpoints use standard-library pickle). This is not a complete isolated dependency environment.'}
pathlib.Path('environment.json').write_text(json.dumps(environment,indent=2))
print(json.dumps({'recommendation':'STOP','cpu_charged_at_report':cpu,'max_individual_pca2_excess':maxpca}))
