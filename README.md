# Structured Dynamics Adaptation — C0–C2 feasibility review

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
repository on 2026-12-01. Public release: [HowardLiYH/StructuredDynamicsAdaptation](https://github.com/HowardLiYH/StructuredDynamicsAdaptation).
Publication and remote verification: [receipt](provenance/publication.json).

Limitations: four development families, easy near-upright known-form physics,
published-reference adapters rather than full reproductions, incomplete access to
one closest multiple-model paper, no novelty or population-superiority claim.
The current scientific contract ends here. Further work requires scientific review.
