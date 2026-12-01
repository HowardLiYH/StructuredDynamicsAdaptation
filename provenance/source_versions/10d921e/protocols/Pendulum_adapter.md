# Pendulum adapter — frozen before physical outcomes

Uses the already frozen gravities/seeds/tapes/budgets and near-upright native cost.
Seven arms: Independent, source-mean Prior (.01 ridge), Pooled, BaseOnly, learned
PCA1, scalar PhysicsStats, TrueParameter. The physical family has four source tasks
and a one-dimensional hypothesized variation, so PCA1 is the declared reference;
no physical rank selection. All three source budgets (50/100/200) retained.
Both prior-model and physical warm starts use only the matching source budget.

Physics fits `delta_velocity - .15*u = alpha*sin(theta)` by zero-ridge scalar LS,
then uses alpha in the local discrete model. At zero observations it uses the mean
of source-fitted alpha, never target gravity. Zero ridge is justified by a noise-free
simulator with only observation quantization; least-squares denominator is checked.
It uses 2 cumulative scalar stats, a source prior and count per observed regime.
Source-gravity labels are opaque integer IDs to learners, values evaluator-only.

All controllers use finite-horizon LQR (H=30, Q=diag(1,.1), R=.001, Qf=0) followed
by native torque clipping to [-2,2]; evaluation sums the native negative reward,
with no terminal penalty. TrueParameter is an unmatched true-parameter linearized
reference, not an optimal nonlinear controller; negative relative differences allowed.
Each offset uses eight paired seeds. Same seeds reused across offsets preserve pairing
but give no additional independent units. Total 4,032 rollout records.

Before experiments: verify observed one-step law to 2e-7 (float32 observation) and
torque/speed clipping using evaluator-only state setup. Check disjoint source/target/
evaluation reset seed sets. Raw training/evaluation results saved, zero-shot retention
compared under exactly repeated evaluation seeds. No hardware or global-control claim.
