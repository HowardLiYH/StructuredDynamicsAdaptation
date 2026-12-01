# C1 — established mathematics, derived and numerically checked

The key distinction is between retaining a represented model and retaining all the
data information needed to refit it. A coordinate rotation can preserve both; a new
span generally cannot. None of the identities below is claimed as a new theorem.

## Objects and observation contract

For one regime, M=[A B] is n by p, p=n+m, theta=vec_F(M) is d0=np dimensional.
x,y,w are n vectors; z=[x;u] is a p vector. D_t=z_t^T tensor I_n is n by d0,
and y_t=D_t theta+w_t. Stacking observations makes D an Nn by d0 matrix.
The learned fixed base b is d0 dimensional, U is d0 by k with U^T U=I, and
theta=b+Uc+epsilon. Plants and fitted basis are held fixed in algebra; trajectory
states/noise are random. Conditional on source data, source-fitted b,U are fixed
for all target updates, but are themselves noisy estimates across source draws.
Learners see source tapes, causal target prefixes and current labels; evaluator
truth, residual directions and future order are not passed to their APIs.

## Full ridge and recursive least squares

Let G=sum z_t z_t^T and S=sum y_t z_t^T. Minimize
`1/2 sum ||M z_t-y_t||² + beta/2 ||M-Mprior||_F²`.
Differentiation gives M G-S+beta(M-Mprior)=0, hence

\[
\widehat M(G+\beta I)=S+\beta M_{prior},\qquad
\widehat M=(S+\beta M_{prior})(G+\beta I)^{-1}.
\]

The code solves the transposed linear system; it does not form an inverse.
Store the symmetric upper triangle of G and all of S. A fixed prior is applied
once when solving, rather than once per returning visit. Snapshot-only banks
preserve an acquired model but do not preserve this historical quadratic loss.

For RLS let P=(G+beta I)^-1 and current model Mhat. A new (z,y) gives

\[
g=\frac{Pz}{1+z^TPz},\quad
\widehat M^+=\widehat M+(y-\widehat Mz)g^T,\quad
P^+=P-\frac{Pzz^TP}{1+z^TPz}.
\]

Sherman–Morrison proves the inverse update. Substitute the updated normal equations
to obtain the model update. Initialization P=I/beta, Mhat=Mprior matches ridge.
Batch, packed statistics and RLS are compared on identical deterministic fixtures.

## Coefficient ridge, error, and excitation

Put F=DU and v=y-Db. The objective is `||Fc-v||²/2 + beta||c||²/2`.
Its gradient F^T(Fc-v)+beta c=0 gives

\[
(G_c+\beta I)\widehat c=F^Tv,\qquad G_c=F^TF.
\]

Substitute y=D(b+Uc+epsilon)+w, so v=Fc+D epsilon+w. Then

\[
(G_c+\beta I)\widehat c=G_c c+F^T(D\epsilon+w),
\]
\[
(G_c+\beta I)(\widehat c-c)=F^T(D\epsilon+w)-\beta c,
\]
\[
\widehat c-c=(G_c+\beta I)^{-1}
 [F^T(D\epsilon+w)-\beta c].
\]

The last term is ridge bias. With beta=0 and full column rank, the error is
F^dagger(D epsilon+w); its norm is bounded by
`(||D epsilon||+||w||)/sigma_min(F)`. Rank deficiency destroys this unregularized
identifiability. Ridge yields a unique fit but does not create missing information.
Since U is orthonormal, `||U(chat-c)||=||chat-c||`; triangle inequality gives
model error <= coefficient error + ||epsilon||. If c=U^T(theta-b), epsilon is
orthogonal to U, and the **squared** errors add exactly. This is the evaluator
decomposition used in raw results. It need not equal the design-weighted optimal
coefficient, because D changes the fitting geometry.

Online sufficient data statistics are packed Gc and h=sum F_t^T(y_t-D_t b).
They update by addition and match batch ridge exactly for a fixed representation.
Scalar-row RLS applied to each row of F_t yields the same normal-equation solution.
The pilot reports sqrt(lambda_min(Gc)), not a ridge-inflated excitation measure.
No i.i.d. fixed-design covariance formula is asserted for dependent trajectories.

## Identifiability and PCA

For invertible T, Uc=(UT)(T^-1 c). Likewise b+Uc=(b+Ua)+U(c-a).
Orthonormality removes arbitrary scale/shear but leaves orthogonal rotation/sign;
source centering selects a translation convention. Thus individual learned basis
vectors do not establish named physical parameters. Excited transitions and source
coefficient variation spanning k directions are needed even to identify a span.
PCA is SVD of centered **estimated** full models. Its spectrum includes estimation
noise and ridge bias. Noiseless PCA recovery is checked separately; source errors
and true/estimated spectra remain evaluator diagnostics in the empirical study.

## Transport, principal angles, and accumulated loss

Let old stored model be v=b-+U- c-. Project v onto the new affine space b++span(U+).
Minimizing `||b++U+c-v||²` gives U+^T(b++U+c-v)=0 and hence

\[
c^+=(U^+)^T(b^-+U^-c^- -b^+).
\]

With P+=U+U+^T, the new model is b++P+(v-b+), so

\[
h=\widehat\theta^+-\widehat\theta^-
=-(I-P^+)(b^- -b^+ + U^-c^-).
\]

This is error relative to the stored estimate, **not** true theta. For equal ranks,
singular values of U+^T U- are cosines of principal angles. In fact

\[
[(I-P^+)U^-]^T[(I-P^+)U^-]
=I-(U^-)^TU^+(U^+)^TU^-.
\]

Its largest eigenvalue is 1-sigma_min(U+^T U-)², proving
`||(I-P+)U-||_2 = sin(angle_max)`. The triangle inequality then gives

\[
\|h\|\le\|(I-P^+)(b^- -b^+)\|+
\sin(\vartheta_{max})\|c^-\|.
\]

Same-span rotation and in-span base translation give h=0. Naively retaining the
same numeric coefficients under a rotation generally changes the model. If k differs,
use the projection residual directly; the quoted equal-rank formula must not be
silently applied. Across T updates, theta_T-theta_0=sum h_j, so the safe elementary
bound is sum ||h_j||. Local bounds alone do not ensure a small cumulative error.
Example: project (1,0) onto the y-axis, then back to x-axis: the old model stays zero.
The final subspace equals the initial subspace, yet the lost coefficient is gone.

## Exactly which statistics survive

For U+=U- T with orthogonal T and b+=b-+U- a, write c-=a+T c+.
Then F+=F- T and v+=v- -F- a. Therefore the **unregularized data** statistics obey

\[
G^+=T^TG^-T,\qquad h^+=T^T(h^- -G^-a).
\]

The prior must also transform: beta||c-||² becomes beta||T c++a||², not zero-centered
ridge in c+ after a translated base. Rotating a Gram that already contains ridge
without tracking the prior is insufficient. More generally, if the new span is
contained in the old and the base offset is in the old span, its data quadratic can
be derived by restriction. Otherwise there is no universal transformation.

Counterexample: one scalar output, old U=e1, new U=e2, b=0, y=1.
Datasets z=(1,0) and z=(1,2) both give old Gram=1 and old cross=1. In new coordinates
they give Gram/cross (0,0) and (4,2). Identical old stats cannot determine both answers.
Full G_z and S do suffice: D^T D=G_z tensor I_n and D^T y=vec_F(S). These allow
recomputing any new U's Gram/cross, but must be charged as retained full statistics.

## True-plant control evaluation

Use u_t=K_t x_t, Q,Qf positive semidefinite and R positive definite. Completing the
square in Bellman's quadratic gives S_t=R+B^T P_(t+1)B and

\[
K_t^*=-S_t^{-1}B^TP_{t+1}A,
\quad P_t=Q+K_t^{*T}RK_t^*+(A+BK_t^*)^TP_{t+1}(A+BK_t^*),
\quad P_H=Q_f.
\]

With zero conditional mean noise, cross terms in the second moment vanish:
X_(t+1)=(A+BK_t)X_t(A+BK_t)^T+W. Hence
`J=sum tr((Q+K^T R K)X_t)+tr(Qf X_H)`. This evaluates estimated controllers using
**true** A,B and true noise W. Costs include the noise contribution, not just x0.

Completing the true Bellman square for an arbitrary K gives stage residual
`x^T(K-K*)^T S (K-K*)x`. Taking expectations and telescoping value terms yields

\[
J(K)-J(K^*)=\sum_{t=0}^{H-1}
\operatorname{tr}[(K_t-K_t^*)^TS_t(K_t-K_t^*)X_t^K].
\]

The noise constants cancel. This identity is checked on every evaluated controller,
in addition to a hand-calculated scalar test and independent backward-cost audit.

## Why angle does not guarantee control retention

For f(theta)=J_true(K(theta)), assume a Lipschitz gradient with constant L along
theta+s h. The fundamental theorem of calculus gives
`f(theta+h)-f(theta)=grad f(theta)^T h + integral_0^1 [grad f(theta+s h)-grad f(theta)]^T h ds`.
Cauchy–Schwarz and the Lipschitz assumption bound the remainder by L||h||²/2.
The linear term does not vanish at an arbitrary acquired estimate.

Concrete H=1 scalar example: true a=.8,b=1,Q=Qf=R=X0=1, no noise. A model with
estimated a=q gives K=-q/2 and true cost f(q)=1.64-.8q+.5q². Thus f'(.4)=-.4,
not zero; f'(.8)=0. For fixed perturbation, multiplying all costs by an arbitrary
positive constant scales the cost error without changing basis geometry. Thus no
uniform control-cost bound can follow from angle alone without cost/system conditions.
Finite-horizon calculations do not prove infinite-horizon stability on the true plant.

## Physical reference

In the pinned Pendulum update away from clipping,
omega+=omega+(3g/2 sin(theta)+3u)dt, theta+=theta+dt omega+.
For dt=.05, alpha=.075g is the only unknown coefficient. Regress
omega+-omega-.15u on sin(theta). Then the upright local M is
`[[1+.05 alpha,.05,.0075],[alpha,1,.15]]`.
The known physical form is available to all methods. Float32 observations introduce
quantization; arbitrary reset and torque/speed clipping require direct source checks.
The true-parameter linearized controller is not the optimal nonlinear policy.

## Open scientific obligation

A useful future result would have to combine finite-source estimation, changing span,
cumulative projection loss, recurrence cost, and a realistic storage contract, while
improving on existing online shared-basis/multitask methods. This study proves none
of that. The current derivations expose the requirements rather than establish novelty.
