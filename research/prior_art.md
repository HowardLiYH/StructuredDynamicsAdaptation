# C0 — closest-primary-source audit

Search/read date: 2026-12-01. This is a bounded feasibility audit, not a certificate
of originality. Primary method sections and selected proof steps were inspected;
no claim of independent verification of every cited theorem. Publisher/authors' full
text was preferred. No third-party implementation is represented as reproduced.

| Primary source and reading status | Exact overlap and assumptions | Remaining distinction / consequence |
|---|---|---|
| Lee, Rantzer, Matni, L4DC 2024, [paper](https://proceedings.mlr.press/v242/lee24a/lee24a.pdf), [full v2](https://arxiv.org/html/2401.00073v2). Read §2–3, Algorithms 1–2, experimental setup, appendix B estimation decomposition and B.4 bias proof. | Unknown A,B in a supplied imperfect basis; coefficient LS, adaptive CE with doubling epochs, injected excitation, initial stabilizing controller and abort bounds. Misspecification contributes linear-horizon regret under stated small-error/excitation assumptions. | Generic misspecified-basis adaptation and its control effect are already studied. No coefficient-memory recurrence mechanism in the inspected formulation. Our LeeLS2 implements the affine identification subroutine only: exogenous tapes, ridge=0, finite-horizon LQR; it does not reproduce Algorithm 1 or inherit its theorem. |
| Modi, Shirani Faradonbeh, Tewari, Michailidis, Automatica 164 (2024) 111635, [author manuscript](https://www.ambujtewari.com/research/modi24joint.pdf), DOI 10.1016/j.automatica.2024.111635. Read §2–5, joint objective (3)/(14), Theorems 2–3 and relevant §8 proof decomposition. | Joint unknown basis and task coefficients for LTI transition matrices, including misspecification; dependent trajectories, covariance/excitation and spectral/Jordan conditions matter. | Shared-basis discovery is established. Joint2 is a controlled affine extension with fixed source mean, 12 ALS iterations and QR; the paper uses unregularized joint fitting with Adam in simulations. No global minimizer guarantee for our ALS; no superiority claim over their full method. |
| Ruvolo & Eaton, ICML 2013, [ELLA](https://proceedings.mlr.press/v28/ruvolo13.pdf). Read §3.1–3.6, Algorithm 1, regression specialization and proof sketches. Supplementary full convergence proof not checked. | Sequential shared-basis learning explicitly retains coefficients of other tasks while updating the basis. Uses per-task optimum/curvature and aggregated Kronecker statistics; revisits replace prior contribution. Main convergence analysis uses i.i.d. compact task summaries and conditioning assumptions. | A particularly close antecedent omitted from the supplied short list. Keeping old coefficients during basis refresh is not new. ELLA permits old functions to change; Euclidean transport instead projects old functions. Its large curvature/aggregate state must be compared before any future memory claim. No ELLA training here: online basis updating is outside C0–C2. |
| Bou Ammar, Eaton, Ruvolo, Taylor, ICML 2014, [Online Multi-Task Learning for Policy Gradient Methods](https://proceedings.mlr.press/v32/ammar14.pdf). Read §4.1–4.3 and Algorithm 1, §6 statements. | PG-ELLA learns shared policy components, keeps task coefficients fixed between encounters and updates basis using local policy parameter/curvature summaries. | Policy rather than dynamics representation; still directly challenges a generic shared-basis/recall novelty claim. Not a common-exogenous-identification baseline; not executed. Complete theorem proofs not independently checked. |
| Brand, [Fast Low-Rank Modifications of the Thin SVD](https://www.merl.com/publications/docs/TR2006-059.pdf), MERL TR2006-059; journal DOI 10.1016/j.laa.2005.07.021. Read §2 additive factorization, §3 rank-one updates. | Orthogonal residual expansion and a small SVD implement streaming matrix updates; these algebraic operations predate the proposal. | Incremental SVD plus coefficient projection is not itself a new contribution. Truncation loses information and does not preserve arbitrary past regression quadratics. No sequential controller retention guarantee asserted by the inspected identity. |
| Sasfi, Padoan, Markovsky, Dörfler, [Subspace tracking for online system identification](https://arxiv.org/html/2412.09052v1), v1 12 Dec 2024. Read §III–IV, assumptions 1–4, Lemma 3 and appendix proof structure. | Tracks changing behavioral/trajectory subspaces on the Grassmannian using a data window. Bounded noise, bounded drift, sufficient excitation and local initialization/SNR conditions are required. | A trajectory-behavior subspace is not the affine span of complete plant matrices. Nonetheless, tracking a changing system subspace is established; neither the inspected recurrence contract nor stored old-model transport is its theorem. Do not claim to have ruled out all later versions. |
| Huang & Michailidis, [PBML-LTI](https://arxiv.org/html/2609.24117v1), [record](https://arxiv.org/abs/2609.24117). Read §3–4, posterior equations (12)–(15), meta-training algorithm, appendix A.1–A.2 and change-of-measure steps. | Matrix-normal dynamics prior, closed-form few-shot posterior and fit–KL meta-training; dependent trajectories require martingale/MGF assumptions. | Record now states accepted TMLR 2026, correcting supplied “preprint” status; acceptance independently checked only via author arXiv record. Full isotropic shrinkage is a classical simplified prior reference, not PBML-LTI reproduction. No transfer-prior novelty claim; full meta-training and remaining proof obligations not verified. |
| Zhang, Toso, Anderson, Matni, [Sample-Efficient Linear Representation Learning from Non-IID Non-Isotropic Data](https://arxiv.org/html/2308.04428v3), ICLR 2024, v3 July 2024. Read §2–3, Algorithm 1 and assumptions; appendix headings inspected. | DFW splits data and whitens/debiases representation updates to address correlated, anisotropic inputs. | Ordinary noisy-model PCA is a baseline, not an optimal source representation estimator. Our source-budget curves cannot establish superiority over DFW, which was not implemented; vectorized complete-matrix basis requires an explicit adapter and theorem check. |
| Narendra, Driollet, Feiler, George, [Adaptive control using multiple models, switching and tuning](https://onlinelibrary.wiley.com/doi/abs/10.1002/acs.740), Int. J. Adaptive Control Signal Processing 17, 87–102 (2003). Publisher record screened; full text blocked. | Multiple-model switching/tuning is established. Correct authors differ from the supplied Narendra–Annaswamy attribution (their book is a different source). | Exact full-method/theorem audit remains an explicit access blocker. Observed IDs make a direct independent bank the simple reference here; no claim of outperforming this paper or proving its non-equivalence. |
| Wagenmaker, Simchowitz, Jamieson, [Task-Optimal Exploration in LDS](https://proceedings.mlr.press/v139/wagenmaker21a/wagenmaker21a.pdf), ICML 2021. Read problem/LQR objective and main task-dependent claims; full proof not checked. | Task-specific excitation is already studied. | Exogenous tapes deliberately hold acquisition fixed. Measured small singular values cannot be dismissed as representation failure; we do not reproduce active exploration. |
| Liu, Fu, Du, Lee, Lin, [Continual RL by Planning with Online World Models](https://arxiv.org/html/2507.09177v1), ICML 2025. Read §3.1, §4.1–4.3, theorem assumptions, Algorithm details. | FTL shallow fixed-feature world model with unified transitions and changing rewards; sparse update/regret analysis under restrictive feature/boundedness assumptions. | Their shared transition law differs from our explicitly changing plant at the same state/action. Label-free pooled failure here cannot be called catastrophic forgetting. We use exact labeled banks and do not misapply their no-regret statement to control cost. |

## Specific comparison and novelty verdict

ELLA already updates a shared basis while leaving past task coefficients unchanged;
the inspected algorithm stores more than compact coefficients. Projection transport
instead chooses new coefficients to minimize change to the old represented model.
These operations have different objectives, but **that difference is not a proved
new contribution**. Brand supplies the matrix-update operation, while Lee and Modi
already analyze shared structure, excitation and misspecification. C3 would need an
additional finite-data sequential-control result and an honest resource comparison.
The narrower experimental question here is whether such a problem is needed at all.

The reference set is informative but incomplete for a positive novelty claim:
multiple-model full text is inaccessible, ELLA's supplement is unread, no full
published software replication was attempted, and DFW/PBML remain unimplemented.
These gaps restrict claims; they are not evidence that the proposed algorithm is new.

## Search provenance and citation chasing

Database: web search followed by publisher, author/university and arXiv primary pages.
Exact queries used (all 2026-12-01):

1. `"Joint learning of linear time-invariant dynamical systems" Modi`
2. `Narendra multiple models switching tuning 2003 Annaswamy`
3. `incremental singular value decomposition Brand 2002 2006 low rank modifications`
4. `online meta learning linear dynamical systems representation subspace tracking retained coefficients`
5. `"Adaptive control using multiple models, switching and tuning" 2003 Narendra Han`
6. `site.gymnasium.farama.org Pendulum v1 gravity source max_speed`
7. `"Continual Reinforcement Learning by Planning with Online World Models" arxiv`
8. `"Nonasymptotic Regret Analysis" "Misspecification" arxiv Lee Rantzer Matni`
9. `"Sample-efficient Linear Representation Learning" non iid isotropic Zhang Toso`
10. `"Narendra" "Driollet" "Feiler" "George" pdf 2003`
11. `"online multitask" "coefficient" "subspace" control memory`
12. `"changing representations" "linear quadratic" control continual`
13. `site.proceedings.mlr.press Ruvolo Eaton ELLA efficient lifelong learning algorithm 2013`
14. `site.proceedings.mlr.press lifelong policy gradient learning shared latent basis PG ELLA`

Backward chase: Lee references Modi and DFW; GREAT contrasts its window-based
excitation assumptions with GROUSE; ELLA points to online dictionary learning;
forward topical chase from ELLA reaches PG-ELLA. These are selected relevant sources,
not a systematic exhaustive review. Failed source access: Automatica DOI redirect,
Wiley full article, initial raw PMLR Liu PDF content type (resolved through arXiv),
one invalid supplementary click (no supplement content read). No downloaded-paper
checksum is claimed: papers were read through the web tool, not locally acquired.
