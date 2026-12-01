# Codex launch directive — Option C

Read `00_RESEARCH_LIFECYCLE.md` and `03_OPTION_C_IMPLEMENTATION.md` in full. Consult supplied roadmap section 20 and memory-accounting sections. The implementation specification is the detailed contract; this prompt authorizes only C0–C2.

Create or use an isolated workspace for **Structured Dynamics Adaptation across Recurring Physical Regimes**. We are investigating reuse of an explicit dynamics basis, not resurrecting GAUSE's generic expert competition. The main question is whether a learned fixed basis already enables useful sample-efficient control, and whether a genuine recurring-regime retention problem arises when the useful span changes. Generic PCA, low rank and multitask identification are established; do not claim novelty from their use.

## Execute now

1. Complete C0: closest-primary-source audit, especially joint learning of LTI systems, shared/misspecified basis adaptive control, multiple-model adaptation, incremental subspace tracking and few-shot/multitask identification. Verify the exact overlap with basis refresh and old coefficient retention.
2. Complete C1: derive and test full/coefficients ridge and RLS, coefficient error including mismatch/ridge bias, excitation, rotation/translation identifiability, exact old-coefficient transport, principal-angle bound and its limitations for true control cost. Verify that changing span does not preserve old sufficient statistics automatically. Treat the transport formulas as established mathematics, not a new theorem.
3. Complete C2 on the specified four small source/target development suites with common data, observed regime IDs and separately documented source pretraining. Compare independent full stats/model banks, pooled and prior-aware full identification, conventional fixed source-PCA basis with coefficient fit, and applicable published and physical-parameter references. Include true basis/plant only as explicitly unmatched diagnostics. Measure sample-efficient new-regime learning, zero-shot recurrence, recovery curves, representation mismatch, excitation, exact bytes and CPU. Use all source-data budgets and no latent basis supplied to learned methods.
4. Test whether the *frozen* learned basis or physics-parameter estimator already suffices. Include misspecified or unrelated regime evidence, not just cases constructed exactly from the candidate's true basis. If there is no useful new out-of-span adaptation problem, do not build a streaming basis update.
5. Run the small maintained Pendulum gravity-variation development check if source/observation contract and resource gate pass, or report a blocker. A simple one-parameter physics model winning is informative, not grounds to add arbitrary experts.

## Verification and budget

Initial **1,800 CPU-seconds** including failures, tests, analysis and routine allowance; reserve 300 for verification/report. One scientific worker and one numerical thread; max two scientific workers overall across A–D, otherwise serialize. CPU only; no paid services. Freeze development config/seed manifest/acceptance tolerances before execution. Verify fixed-basis coefficient stats, source/target split, full-model and true LQR evaluation, PCA/transport math, causal context boundaries, checkpoint parity, storage arithmetic and measured resources. Do not open reserved reporting systems. Preserve all outcomes and attempts.

## Return for scientific review

Deliver the problem brief, prior-art matrix, derivations, verified classical/fixed-basis code, baseline adaptation results and plots, byte/compute/pretraining ledger, external-development status, and `decision.md` (CONTINUE / REFORMULATE / DEFER / STOP). If a distinct frozen-basis limitation survives, prepare one C3 bounded streaming basis-refresh and coefficient-transport proposal and C4 prospective comparison. Specify what statistics survive a basis change and how cumulative transport errors are handled. Do not train C3, grow rank, add control-sensitive memory, MoE or run C4 before approval. A useful fixed basis does not automatically require a new algorithm.

Use the common report format in `README_START_HERE.md`; share verified general numerical improvements and development lessons, not reserved data or outcome-driven changes to locked protocols. Preserve GAUSE and previous files. Deliver reproducible paths and provenance; remote publication only with explicit repository approval. Stop after initial feasibility review.
