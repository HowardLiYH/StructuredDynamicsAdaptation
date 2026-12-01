# Problem brief — C0–C2, 2026-12-01

**Question.** With observed recurring regime IDs and finite source trajectories,
does a fixed learned dynamics span already provide useful sample-efficient control,
or does a material out-of-span deficit justify researching a representation update?

**Importance.** Repeated identification can waste observations; sharing might reduce
the fitting dimension, while independent model/statistics banks provide exact recall.
The interesting question is whether simultaneous data, retention and storage needs
leave a gap after those classical alternatives, not whether PCA can compress matrices.

**Hypotheses.** H-C1: source-estimated structure improves early control in related
families. H-C2: frozen representation mismatch is materially harmful to true control.
H-C3 is conditional, unimplemented and untested. The main alternative is that fixed
bases or simple physics already suffice; another is that noisy source estimates,
weak excitation, or prior strength explain apparent differences.

**Falsifier for advancing the candidate.** If neither the frozen basis nor the physics
reference exhibits a material deficit that survives source-budget and full-prior
controls, no basis-refresh development is justified in this contract. A coefficient
bank that retains a bad model exactly is not evidence of good control.

**Contract.** n=4,m=2, d0=24, known Q/R, observed regimes, common exogenous tapes,
finite source pretraining, no latent truth access. Related and misspecified/partly
unrelated targets; absolute true-plant LQR cost and normalized excess; per-unit
recurrence, representation error, excitation, bytes and CPU. Four development units
are correlated within suite and are not a confirmatory population sample.

**Known work.** Shared LTI identification and misspecified-basis adaptive LQR are
established. ELLA already refreshes a shared basis while retaining old coefficients;
Brand supplies conventional incremental SVD operations. The unverified potential
distinction is finite-data dynamics recall under an explicit memory budget, including
cumulative transport error and actual control cost. Mere projection identities do
not establish it.

**Exclusions.** Unknown contexts, basis-refresh training, rank growth, new weighted
losses, MoE, reporting seeds, real hardware, global nonlinear stabilization.
Stop after C0–C2, publish all evidence and request scientific review through decision.md.
