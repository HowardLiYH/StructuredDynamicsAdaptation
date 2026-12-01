# Option C — Structured Dynamics Adaptation across Recurring Physical Regimes

**Implementation specification and research contract**  
Suggested repository: `StructuredDynamicsAdaptation` · Version 1.0 · 1 December 2026  
Status: proposed, no new experiments performed by this document  
Companion: [Research Lifecycle](00_RESEARCH_LIFECYCLE.md) · [Codex launch prompt](PROMPT_C.md)

## 0. Executive decision and scope

This is the architectural successor to the *question* investigated by GAUSE, not to its expert-competition rule. Replace generic expert specialization with a mathematically explicit hypothesis about reusable physical variation: different plants may share a low-dimensional dynamics subspace, while only their coefficients change.

**Research question:** When previously seen and new operating regimes arrive sequentially, can a shared dynamics representation improve sample-efficient control adaptation without losing previously acquired regime models, relative to independent identification and a frozen shared basis?

**Candidate contribution:** a rigorously characterized relation between basis updates, coefficient-memory compression, identifiability and return-time control cost. Generic multitask identification, matrix factorization, shared bases, and fixed-basis adaptive control are already studied. A proposed online basis-update mechanism is justified only if a frozen learned basis cannot solve a real adaptation problem and close prior art does not already solve the same formulation.

**Start now with C0–C2 only:** targeted literature, mathematical derivations, classical and *fixed* shared-basis identification, developmental simulations and an early maintained-simulator check. This includes fitting conventional PCA/ridge references; it does not authorize development or training of the proposed streaming basis-update method in C3. A complete confirmatory study (C4) requires a subsequent prospective approval. Initial cap 1,800 CPU-seconds; one numerical thread; no GPU. Keep C independent of A and B: do not automatically import control-sensitive memory or a new weighted loss.

Source basis: roadmap section 20 (PDF p. 22), section 13 (p. 15), and sections 24–27 (pp. 26–29). This document proposes additional development defaults and candidate mathematics. None is a reported result.

## 1. Scope, hypotheses, and falsification

| Item | First study |
|---|---|
| Plant | Fully observed linear systems, stationary within each observed regime |
| Shared structure | An affine subspace of complete dynamics matrices; true subspace evaluator-only |
| Regime interface | Observed label; future arrival order and true coefficients unavailable |
| Source data | Fixed finite set of offline source regimes; equal access to all baselines using pretraining |
| Target stream | New regimes and exact returns of previously observed regimes |
| Learner | Shared base/basis plus regime coefficients, not a growing arbitrary expert network |
| Primary objective | True-plant control cost at new-regime adaptation and old-regime return |
| Constraints | Model, basis, per-regime coefficients/statistics, pretraining data and actual work counted |
| Excluded | Unknown regime inference, hidden task labels, free pretrained basis, generic routing, arbitrary replay/projection variants, PDEs, real-world hardware safety |

- H-C1: a data-estimated low-dimensional shared dynamics basis improves early identification/control compared with independent identification on related systems.
- H-C2: frozen bases suffer measurable representation misspecification for new operating regimes; updating the basis may improve adaptation but impair retained old control capability.
- H-C3 (conditional): a specific bounded-memory basis-refresh and coefficient-transport rule yields a useful trade-off relative to strong frozen-basis and independent-model references.

H-C1 is already closely related to established multitask/system-identification work and is a reproduction/feasibility question, not the novelty claim. If a simple physics-parameter estimator or frozen PCA basis suffices, there is no need for the candidate update. If all regimes exactly share a fixed basis, a continual basis-update mechanism may be unnecessary. If regimes share little structure, forcing low rank can create approximation error, not catastrophic forgetting. If basis dimension must grow to full dimension, the compression hypothesis may fail.

## 2. C0 — Targeted novelty audit

Initial primary-source screening identifies the following essential readings. Inspect the full relevant method, assumptions and proof; verify any source code and baseline adapter before confirmation.

| Reference | Specific comparison question |
|---|---|
| [Lee, Rantzer & Matni, Nonasymptotic regret analysis of adaptive linear quadratic control with model misspecification, L4DC 2024](https://proceedings.mlr.press/v242/lee24a.html) | Prior knowledge of a misspecified dynamics basis and adaptation; their regret analysis includes the effect of misspecification. What is actually new about repeated regime recall and updating a basis? |
| [Modi et al., Joint learning of linear time-invariant dynamical systems, Automatica 2024](https://doi.org/10.1016/j.automatica.2024.111635) | Joint estimation of systems parameterized by unknown shared basis matrices. Generic learned shared bases are not new. |
| [Huang & Michailidis, PAC-Bayesian Meta-Learning for Few-Shot Identification of Linear Dynamical Systems](https://arxiv.org/abs/2609.24117) (2026 preprint) | Transferable priors, few-shot LTI identification and dependent trajectory analysis. Check current publication/version status; do not claim priority over a preprint without reading it. |
| Narendra and Annaswamy, multiple-model adaptive control, 2003 (roadmap reference [7]) | Multiple-model switching and tuning; verify exact bibliographic record and methods. |
| [Wagenmaker et al., Task-Optimal Exploration in Linear Dynamical Systems, ICML 2021](https://proceedings.mlr.press/v139/wagenmaker21a.html) | Task-specific information; cost of poor excitation versus poor representation. |
| [Liu et al., Continual RL by Planning with Online World Models, ICML 2025](https://proceedings.mlr.press/v267/liu25p.html) | Sequential task/world-model learning under their transition assumptions. |

Search for incremental SVD/subspace tracking, online multitask representation learning, streaming low-rank system identification, adaptive control with changing representations, transfer in switching systems, compressed coefficient memory, and physical parameter identification. Compare *online basis refresh with old coefficients retained* to closest incremental subspace methods. Check whether coefficient transport and principal-angle bounds are standard (they are basic linear algebra); the possible new contribution must concern the actual sequential control problem and data/resource assumptions.

Deliver a closest-work matrix and one credible claim or a recommendation to stop. A literature gap identified from abstracts is not sufficient for a new theorem claim.

## 3. C1 — Mathematical foundations

### 3.1 Full dynamics and subspace parameterization

For regime $r$,

$$x_{t+1}=A_rx_t+B_ru_t+w_t,\quad z_t=[x_t;u_t],\quad \theta_r=\operatorname{vec}([A_r\ B_r])\in\mathbb R^{d_0},\quad d_0=n(n+m).$$

Use column-major vectorization. Each observation yields $y_t=D_t\theta_r+w_t$, $D_t=z_t^\top\otimes I_n$. For a stacked dataset, write $y=D\theta_r+w$. Model the family as

$$\theta_r=\theta_0+U c_r+\epsilon_r,$$

where $U\in\mathbb R^{d_0\times k}$, $U^\top U=I_k$, $c_r\in\mathbb R^k$, and $\epsilon_r$ is mismatch (not known to learner). $\theta_0$ is a shared base. Separate changes of $A$ and $B$ if physical assumptions warrant them; do not silently fix unknown $B$ for the proposed method while competitors must estimate it.

### 3.2 Coefficient estimation, excitation, and error

Given a *fixed* basis and base, ridge-fit the current regime coefficients:

$$\widehat c_r=\arg\min_c \tfrac12\|D(\theta_0+Uc)-y\|^2+\tfrac\beta2\|c\|^2,$$
$$[U^\top D^\top DU+\beta I]\widehat c_r=U^\top D^\top(y-D\theta_0).$$

For $\beta=0$ and full column rank of $DU$,

$$\widehat c_r-c_r=(DU)^\dagger(D\epsilon_r+w),$$
$$\|\widehat c_r-c_r\|\le\frac{\|D\epsilon_r\|+\|w\|}{\sigma_{min}(DU)}.$$

Ridge adds a bias term: with $G=(DU)^\top(DU)$, the error equals $(G+\beta I)^{-1}[(DU)^\top(D\epsilon_r+w)-\beta c_r]$. Derive it by substitution. Low-dimensional fitting can reduce the estimation burden but cannot remove representation error or insufficient excitation. For orthonormal $U$, model error is at most $\|\widehat c-c_r\|+\|\epsilon_r\|$. Report measured minimum singular value and mismatch on evaluator-only truth. Do not infer finite-sample covariance for dependent trajectories from an i.i.d. fixed-design formula.

If the basis is fixed, exact online sufficient statistics in coefficient coordinates retain all quadratic information (packed $k\times k$ Gram plus $k$ cross-vector). Implement and compare coefficient RLS to batch fit. A changing basis invalidates those statistics unless sufficient full-dimensional information was retained or a correct transformation is proved; do not silently transport Gram statistics using coefficient rotation when the subspace actually changes.

### 3.3 Identifiability and representation learning

For any invertible $T$, $Uc=(UT)(T^{-1}c)$; an affine shift of coefficients can be offset in $\theta_0$. Orthonormalization fixes scale but not rotation/sign; centering fixes a chosen translation convention. A learned basis is identifiable at best up to such transformations under suitable excitation and spanning of coefficient variations. The model can be useful even if individual vectors lack unique semantics. Do not label learned directions “mass,” “friction,” or “damping” without independent physical constraints/evidence.

A conventional data-driven source estimator (baseline) is: fit full ridge model $\hat\theta_j$ for each source system; set $\theta_0$ to their mean; compute SVD of centered columns; use first $k$ left singular vectors as fixed $U$. This is ordinary PCA on noisy model estimates, not a novel algorithm. Compare with a joint data-fit method from prior art if relevant. Account for source estimation bias, unequal excitation and noise. A sample covariance of estimated matrices is not the covariance of true plant parameters.

### 3.4 Basis change and retained coefficients

This is the principal candidate mathematics for future C3. Let stored old estimate $\hat\theta_r^-=\theta_0^-+U^-c_r^-$ and new orthonormal basis $U^+$, new base $\theta_0^+$. The best Euclidean coefficient transport is

$$c_r^+=(U^+)^\top(\theta_0^-+U^-c_r^--\theta_0^+).$$

Then the transported model error relative to the *stored estimate*, not true dynamics, is exactly

$$\hat\theta_r^+-\hat\theta_r^-=-(I-P^+)(\theta_0^- -\theta_0^+ +U^-c_r^-),\quad P^+=U^+(U^+)^\top.$$

If bases have equal dimension, $\|(I-P^+)U^-\|_2=\sin\vartheta_{max}$, the largest principal-angle sine. Thus

$$\|\hat\theta_r^+-\hat\theta_r^-\|\le \|(I-P^+)(\theta_0^- -\theta_0^+)\|+\sin\vartheta_{max}\|c_r^-\|.$$

Derive this with the SVD of $(U^+)^\top U^-$; test with rotations and subspace changes. A pure rotation of the same subspace, with base shift inside it, preserves the represented old function exactly. A true change of span can lose information. Repeated local projection errors can accumulate; a one-step angle bound is not a cumulative retention guarantee. Compare naive coefficient reuse, exact Euclidean transport and frozen basis as mathematical fixtures before proposing a new algorithm. **This is standard projection geometry, not by itself a novel theorem.**

### 3.5 Connect model drift to control cost

Use finite-horizon signed-gain LQR $u_t=K_tx_t$, known $Q,Q_f\succeq0,R\succ0$. Recursion:

$$P_H=Q_f,\quad K_t=-(R+B^\top P_{t+1}B)^{-1}B^\top P_{t+1}A,$$
$$P_t=Q+K_t^\top RK_t+(A+BK_t)^\top P_{t+1}(A+BK_t).$$

Evaluate each estimated controller on the true plant using moment recursion and true Bellman performance-difference identity (derive as in roadmap §7 or reuse verified immutable implementation). Let $f_r(\theta)=J_{true,r}(K(\theta))$. Near a nonoptimal acquired model, a local Lipschitz-gradient bound gives

$$f_r(\hat\theta_r^+)-f_r(\hat\theta_r^-)\le\|\nabla f_r(\hat\theta_r^-)\|\|h_r\|+(L_r/2)\|h_r\|^2,$$

where $h_r=\hat\theta_r^+-\hat\theta_r^-$ and the gradient is $L_r$-Lipschitz along the segment. This is conditional; neither $L_r$ nor the gradient is automatically known. At an optimum the linear term vanishes, elsewhere it need not. A meaningful new theorem would have to bound estimation and accumulated basis drift or derive a recurrence-time control trade-off under a justified data and memory contract. Do not infer stability of an actual plant from a basis-angle calculation.

## 4. C2 — Classical and fixed-basis development pilot

### 4.1 Data-generation proposal

| Setting | Initial defaults (development only) |
|---|---|
| Dimensions | $n=4,m=2,d_0=24$, float64, nominal source rank $k=2$ |
| Source population | Six source regimes/suite, 200 transitions each; known regime boundaries and labels |
| Target sequence | A,B,C,A,D,B,C,D (four target regimes, repeats), 100 transitions per visit |
| Common tapes | Independent reset segments of 10 transitions, $x_0\sim N(0,I)$, exogenous iid Uniform[-1,1] actions, independent Gaussian noise covariance $.01 I$ |
| Goals | $H=30$, $Q=Q_f=I,R=I,X_0=I$ initially; declared alternate $Q$ to separate new-goal transfer from recall |
| Suites | 4 independent development suites, seeds 310101–310104; two related, two misspecified; all accepted draws included |
| Rank and ridge | Compare fixed ranks 1,2,4 for feasibility, not choose favorable held-out rank; default 2, ridge $.01$, optional shared small grid only if justified |
| Reserved seed namespaces | 311xxx confirmatory, 312xxx external; not generated until separately approved |

Construct a stable base $A_0=.6G/\max(\|G\|_2,10^{-12})$ from random normal matrix; $B_0$ independent normal entries scaled by $1/\sqrt n$. Draw two variation directions for combined $(A,B)$, QR-orthogonalize their column-major vectors, then scale the **generated coefficient range** so the combined $A$ perturbation has operator norm at most .15 (e.g. coefficients in ball of radius .15 in Frobenius-normalized full-matrix directions); $B$ varies with same coefficients. This bound is metadata-defined, not performance-selected. Related source and target regimes draw coefficients independently from the same fixed distribution. For misspecified target conditions add orthogonal residual directions (project independent random vector outside nominal subspace, normalize) with Frobenius magnitude .05 or .15, specified before drawing. Then $\|A_r\|_2\le.9$ for chosen maxima. Source and target distributions, all seeds, and generator versions are recorded. Include a weakly related/nonshared negative control if affordable without expanding the question; do not build every case from the candidate's exact basis. Never expose true $U$, true coefficients, or latent residuals to the learned-basis arms. An exact-basis arm is oracle-structure only.

Use common source and target tapes for every applicable method. Source data are a real resource: learners may pretrain only on declared source data and must discard any state not included in online budget. Show a no-pretraining independent reference and a pretraining-aware classical shrinkage/pooled reference using the same source data. Do not give the candidate free training observations or source model estimates. Target labels known; future recurrence sequence unknown to learner. Report source-estimation error and target coefficient design singular values.

### 4.2 Required baselines

| ID | Method | Why necessary |
|---|---|---|
| C-Independent | Per-regime full ridge/RLS bank, retains exact packed stats if fits | Strong recurrence and acquisition reference |
| C-Pooled | Shared full model from source data plus permitted target updates | Tests whether one model already transfers; include base-only fixed reference |
| C-Prior | Independent target ridge around source-mean full model | Strong simple transfer/shrinkage alternative at comparable data |
| C-PCAFixed | Conventional source-fitted PCA basis + coefficient ridge/RLS bank, never changes basis | Tests fixed reusable structure; central reference for future online basis method |
| C-JointRef | Applicable published shared-basis identification or adaptive LQ reference with explicit verified adaptation | Check closest prior art; resolve method contract, or report blocker before confirmation |
| C-Physics | Known functional dynamics form with unknown coefficients fitted from data when available to all | Simple physical parameter estimation may eliminate need for learned basis |
| C-OracleBasis | True generated basis, estimated target coefficients | Evaluator/unmatched structural diagnostic, not deployable discovered structure |
| C-OraclePlant | True plant LQR | Exact evaluator reference |

Keep storage and pretraining costs visible. An oracle basis is allowed only to distinguish source-basis estimation from representation misspecification. If C-JointRef is expensive or not compatible, document the exact literature result and verified alternative as a feasibility reference; do not claim superiority to an unimplemented method. Run fixed basis and classical baselines, not the C3 streaming candidate. Check new-regime few-shot cost after 5, 10, 20, 50, 100 transitions; at recurrence evaluate zero-shot before new data and recovery at same offsets. At each observed visit boundary, retain only permitted state, not the true system. Evaluate actual control cost, model error, representation residual, basis spectrum, coefficient estimation, and storage/CPU. All repeated visits and goals within suite are correlated; no confirmatory p-values for four development suites.

### 4.3 Memory arithmetic and necessary mechanism check

Let $R_c$ be number of retained regimes (avoid confusing with action cost matrix $R$). Full model snapshots use $R_c d_0$ numbers. Fixed-basis snapshots use $d_0(1+k)+R_c k$ (base, basis, coefficients), ignoring metadata. Coefficient exact stats add $R_c[k(k+1)/2+k]$ numbers if Gram and cross-vector retained; coefficient snapshots alone cannot reproduce all past least squares after return. Full stats use $R_c[p(p+1)/2+d_0]$. Include current-visit full stats, source pretraining, persistent singular values/weights and temporary SVD. E.g. $d_0=24,k=2,R_c=4$: full snapshots 96 numbers; base+basis+coefficients 80; exact per-regime coefficient stats add 5 per regime if retained in addition, eliminating this simple advantage. At larger $R_c$, shared overhead may amortize. Derive crossover exactly for chosen storage and show measured bytes, not just asymptotic rank. If fixed basis gives good transfer and low storage, a dynamic basis is unnecessary. If no meaningful new regime lies outside useful span, stop this candidate branch.

### 4.4 Early independent physical check

Pin [Gymnasium Pendulum-v1](https://gymnasium.farama.org/environments/classic_control/pendulum/) or another approved maintained control simulator. Use gravity variation in an observed-regime adaptation near upright; this deliberately simple physical family may admit a single unknown parameter and thus serve as a strong disconfirming check. Verify actual discrete update and torque/speed clipping. Start with source gravities 7, 9, 11, 13 and separate development target gravities 8, 12 with returns, only if supported by source version; each role uses disjoint reset seeds. Do not reveal gravity values as inputs unless every eligible method receives the same descriptor. Fit local discrete LS and physics-feature coefficients from observed angle/velocity/action; if one known sine-law coefficient suffices, report it. PCA basis is estimated from source transition data, not true simulator parameters. Held-out physical validation conditions require separate seed/parameter manifest. No full swing-up benchmark claim, nonlinear stability guarantee, or real hardware work. If necessary dependency unavailable, report blocker and stop external branch rather than claim validation.

### 4.5 Prospective pilot decision preferences (freeze before running)

In the dimensionless LQR fixtures define normalized excess cost with positive oracle scale $\max(J^*,10^{-8})$; report absolute values. As a provisional development rule, inspect early adaptation after 10/20 transitions and zero-shot old-regime return with .05 normalized cost units as a material difference. Do not count repeated visits as independent tests. If the fixed basis or physics estimator already gives acceptable return performance and fast adaptation at plausible storage, recommend no-go for basis refresh. If new-regime representation error causes a material deficit against full prior-aware identification, quantify whether the true problem is basis mismatch versus noisy/underexcited coefficients. A future update is justified only if a distinct contribution and plausible bounded transport mechanism survive; do not introduce rank growth or control-aware penalties to chase development outcomes. Freeze these decision preferences before pilot results; confirmatory thresholds require independent approval.

## 5. Conditional C3 — One possible basis-refresh intervention

Do not implement until C0–C2 justify it and receive approval. Candidate question: can an estimated shared basis update at observed regime completion incorporate useful out-of-span dynamics while preserving earlier modeled functions under a fixed coefficient-memory budget?

A simple candidate is a **bounded streaming subspace refresh with exact coefficient transport**. Maintain current shared base, rank-$k$ orthonormal basis, retained coefficient anchors and a declared bounded streaming statistic (e.g. truncated singular values and count). Obtain a full current-regime estimate from permitted current-visit data using the same full ridge as classical references. Before discarding it, update the shared subspace once using a specified incremental centered SVD/PCA rule. Do not read raw prior source/target trajectories. Transport each stored coefficient via §3.4; old basis and base can exist temporarily only during transport and count in scratch. Refresh current coefficient based on available current data. Never treat transported coefficient covariance/statistics as exact if the span changed; either retain sufficient original information within budget, reset coefficient statistics according to a declared rule, or transport only snapshots. Count resulting loss of evidence. Do not combine this with control-sensitive metric, projection protection, expert routing or unapproved rank growth.

One possible mathematical update for a truncated streaming covariance reference (requires explicit review of approximation and normalization): after $N$ acquired model estimates, maintain mean $\mu$, rank-$k$ scatter approximation $U\Lambda U^\top$. Given new estimate $v$, $d=v-\mu$, $\mu^+=\mu+d/(N+1)$; approximate new scatter is

$$S^+=U\Lambda U^\top+\frac{N}{N+1}dd^\top.$$

This is Welford's rank-one centered scatter update if the old scatter is exact; truncating after each update loses prior discarded directions. Compute top-$k$ using rank-$k+1$ expansion, deterministic eigenpair treatment. Count $N$, eigenvalues, base, basis and coefficient records. The estimator uses visit-level *estimated* models, whose errors and dependence must be accounted for; do not call it an unbiased estimator of true dynamics covariance. Compare exactly the same basis-refresh rule with and without coefficient transport only as a mechanistic diagnostic; central comparison is refresh+transport vs fixed learned basis with matched budgets. An untransported old coefficient is a weak implementation control, not the strongest baseline.

Potential novelty requires a genuine result about sequential control with imperfect data and changing span; incremental SVD plus projection transport are conventional operations. A control-regret bound that only restates §3.4 and a local Lipschitz bound is not sufficient. Seek a narrower finite-data or sequential result, including accumulated transport errors and mismatch, and compare with existing adaptive/basis methods.

## 6. C4 — Prospective experiment, not authorized

If the fixed-basis failure is material and new contribution survives review, lock a small experiment comparing updated-basis+transport against fixed learned basis and independent stats/model bank. Include prior-aware and published applicable reference. Use same source/target observations and budget; count extra basis updates and pretraining, record which methods fit memory ceiling. Rank and refresh schedule fixed on development. Choose one primary objective (e.g. normalized realized control cost averaged over a predeclared early-adaptation window for new and returning regimes) with separately reported zero-shot recurrence and acquired levels. A practical candidate could require useful improvement on new-regime adaptation versus frozen basis while establishing prespecified old-regime non-degradation and measured resource advantage over full banks if claiming compression. Choose margins in fixed cost units and sample size using development variance before reporting. Independent unit is a complete system family/suite; aggregate nested regimes, goals and reset/noise replicates. Multiple primary tests adjusted as specified (Holm or fixed gatekeeping); no after-the-fact new success alternatives. Include negative-control weakly related/misspecified cases, new parameter values and a separately maintained physical simulator. Failures and resource-unmatched banks visible. No universal control guarantee from a successful fit.

## 7. Repository, tests, and deliverables

```text
StructuredDynamicsAdaptation/
  README.md, AGENTS.md, pyproject.toml, requirements.lock
  research/{question,prior_art,mathematics,baseline_feasibility,decisions}.md
  src/sda/{systems,tapes,identification,subspaces,coefficients,lqr,metrics,runner,resource}.py
  tests/{test_basis,test_coefficient_rls,test_transport,test_lqr,test_causality,test_budget,test_stats}.py
  configs/development.yaml
  protocols/{C2_development,C4_proposal}.md
  results/C2/{manifest.json,raw.csv,summary.json,resource_ledger.jsonl,figures/}
```

Use float64 NumPy/SciPy, immutable general LQR/LS library only if source hash/interface verified. Explicit shapes and vectorization. Tests: exact low-rank coefficient fit, ridge error formula, rank-deficient design, PCA subspace recovery in noiseless fixture, rotation/sign invariance, affine base shift, coefficient transport exact residual and principal-angle bound, coefficient stats parity for fixed basis, no silent reuse of incompatible stats after span change, true-plant cost and LQR tests, source/target isolation, checkpoint restore, resource inventory. Well-conditioned deterministic identities target relative tolerance ~1e-9, derivative checks scale-aware; report condition and tolerances. Source/target tape generation and evaluator truth separate from `fit_source_basis`/`update_coefficients` API. Record all data and pretraining accesses.

Required figures: shared subspace spectrum (estimated vs oracle diagnostic), coefficient fit error versus samples, held-out model mismatch, control adaptation curves for all baseline arms, memory bytes versus number of regimes, conceptual basis-rotation/transport example (analytic), external development pilot trajectories if performed. Label exploratory results; no fabricated candidate plots or pooled inferential claims across nested regimes.

## 8. Initial completion gate

- [ ] Closest literature and exact shared-basis question compared; no claim generic basis learning is new.
- [ ] Derivations and hand-computable fixtures verified, including fixed vs changing basis stats.
- [ ] Independent/pooled/source-prior/fixed PCA basis and appropriate published/physical references evaluated or documented blocker.
- [ ] New-regime and recurrence performance, data/byte costs, representation error and excitation measured.
- [ ] A meaningful frozen-basis limitation identified (or explicit no-go).
- [ ] Maintained simulator development check or exact blocker.
- [ ] Candidate C3 and C4 only proposed for review if warranted; report strongest opposing explanation.

Do not turn a useful fixed basis into a compulsory new streaming architecture. The intended paper must establish a precise shared-representation/retention result that is distinct from existing adaptive system identification.

## 9. Shared startup execution and stop contract

When the researcher supplies this file and `PROMPT_C.md` as a directive, implement and run only C0–C2. Initial **1,800 CPU-seconds**, including failures, tests, analysis and declared routine allowance (e.g. 120 s), reserve 300 for verification/report. One scientific worker for this project, one numerical thread, at most two concurrent scientific workers across A–D; serialize if no aggregate monitoring. CPU-only, no paid services. Proposed process RSS cap 2 GiB and scratch 128 MiB for initial linear pilot, separate from persistent learner bytes; profile actual work. Stop before budget exhaustion; do not remove a strong comparator to force completion. No ledger reset; future 7,200-second (example) reporting allocation requires separate approval.

Follow [the lifecycle](00_RESEARCH_LIFECYCLE.md), preserve GAUSE and previous evidence. Keep C isolated from A/B/D reporting data and algorithms; only share verified numerical tools via immutable version. Preserve all files and exact reproduction commands in approved workspace; remote push requires explicit repo/publication permission. No candidate streaming basis training, additional rank/regularization sweep, or reporting runs without next scientific decision.
