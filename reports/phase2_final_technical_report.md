# Final Phase II technical report

**Project:** Suresh et al. (2020) reach–grasp neural population dynamics

**Date:** 2026-09-16 (Asia/Calcutta)

**Status:** Phase II closed; no extension or replacement project begun
**Compute:** local CPU only; ₹0 incremental paid compute/API expenditure

## Executive conclusion

The central result is a **partial, quantitatively discrepant reproduction**.
Under the condition-held-out procedure described by the eLife figure, the
skew-symmetric model preserves the reported reach-greater-than-grasp direction
but is far smaller than published. The unconstrained-linear model does not show
a robust group separation. The secondary tangling task ordering reproduces
qualitatively under the reference-compatible normalization and an independent
z-score control.

This result does **not** establish that the paper is wrong, that the biological
phenomenon is absent, or that reach and grasp share the same mechanism. The
released data and article leave unit identities, exact fold assignments, and
some tangling details underdetermined. More fundamentally, task is confounded
with animal, effector, recording mode, condition geometry, and kinematics.

The project should be closed as a rigorous reproduction/discrepancy case study.
No further outcome-tuning or LFADS training is justified. A future scientific
project should use a design with within-animal task contrasts or enough
independent animals/sessions for biological inference.

## Scientific question and original result

The study asks whether primary motor cortex population activity exhibits the
same low-dimensional linear/rotational dynamics during isolated grasp as
during arm reach. Suresh et al. reported substantially higher cross-validated
derivative FVE for reach than grasp for both a skew-symmetric rotational model
(`t(16)=-19.44`) and an unconstrained linear model (`t(16)=-21.37`). They also
reported that reach M1 was much less tangled than reach kinematics, whereas
grasp M1 was at least as tangled as grasp kinematics and similar to
somatosensory cortex. Those observations were interpreted as evidence for a
different dynamical regime during grasp, with decoding/LFADS analyses as
additional support.

The reproduction target is the numerical and qualitative result, not the
stronger mechanistic interpretation. These observational comparisons cannot
by themselves identify intrinsic recurrence, autonomous pattern generation, or
the causal source of task differences.

## Sources, data, and frozen protocol

The primary sources were the [eLife version of record](https://elifesciences.org/articles/58848),
its supplement, the [versioned public dataset](https://zenodo.org/records/4147456),
the Churchland laboratory jPCA distribution, and the released Russo
`tangleAnalysis.m` reference implementation. All 21 dataset files were
downloaded from Zenodo record 4147456: 2,966,572,803 bytes in total. Every byte
count and publisher-provided MD5 matched; file-level provenance is in
`audits/data_manifest.csv`.

The exact eLife PDF was separately checked. Its jPCA preprocessing section uses
100 Hz resampling, trial averaging, and a 25 ms-SD Gaussian. Its decoding
section separately uses a 20 ms Gaussian for the Gaussian-versus-LFADS
comparison. Thus, the frozen 25 ms central-analysis choice is correct and the
suggested 20/25 ms version conflict is not real. Verification metadata and the
PDF SHA-256 are in `audits/elife_pdf_verification_2026-09-15.md`.

The frozen primary pipeline uses 35 grasp objects with five condition folds,
eight reach directions with four condition folds, 10 PCs, range-plus-10 neural
normalization, cross-condition-mean subtraction, within-condition forward
differences, and the centered FVE equation printed in the article. Reach unit
counts are matched to the Methods using the preregistered highest-session-rate
rule because the public files contain additional units but do not identify the
published subset.

## Independent audit procedure

The Claude reviewer was instructed to work adversarially and separately from
the project implementation. It reconstructed PETHs directly from the public
MATLAB files, re-derived the dynamics fits from the paper equations and
reference code, checked project outputs, and proposed reliability, resampling,
window, smoothing, and tangling controls. Its full report is preserved at
`audits/claude_phase2_independent_audit.md`.

For final adjudication, Codex checked each claim against the exact eLife PDF,
released reference code, raw data schema, frozen project code, and regenerated
outputs. The highest-impact proposed analyses were reimplemented in the
canonical repository with explicit seeds and tests rather than copied from the
audit. Agreement between two AI agents is useful error-detection evidence but
does not create academic independence or human peer review.

## Validation before interpretation

The implementation has independent numerical and structural checks:

- 26 implementation and repository-hygiene tests cover event grids, interpolation, smoothing, normalization,
  PCA transforms, derivatives, constrained and unconstrained fits, train/test
  transforms, trial folds, split halves, and tangling invariants.
- Rebuilt single-trial arrays reproduce the frozen trial-averaged firing rates
  with maximum absolute errors of `1.53e-5`, `3.05e-5`, `2.29e-5`, and
  `1.53e-5` Hz for Datasets 1, 2, 5, and 6—float32 rounding scale.
- The independent Claude clean-room reconstruction also matched the original
  project fold values to float32 precision and found no conclusion-changing
  code error. This is useful adversarial evidence, but it is AI-assisted review,
  not human peer review.
- The final additive run took 35.72 seconds from cached trial arrays and peaked
  at 308,899,840 bytes on the 8 GB reference laptop. The final cached core run
  peaked at 219,852,800 bytes. Raw construction streams one session at a time.

## Central condition-held-out result

| model | grasp mean FVE | reach mean FVE | reproduction | published | frozen decision |
|---|---:|---:|---:|---:|---|
| skew-symmetric | 0.01384 | 0.13010 | `t(16)=-3.986`, `p=0.00106` | `t(16)=-19.44` | not reproduced quantitatively |
| unconstrained | 0.01804 | 0.07812 | `t(16)=-1.643`, `p=0.11986` | `t(16)=-21.37` | not reproduced |

Across 100 condition-fold seeds in the pre-existing diagnostic, the median
skew t was `-3.71` (2.5–97.5% quantiles `[-4.87,-2.37]`) and only 1% reached
`|t|>=5`. The unconstrained median was `-0.39`, no seed reached `|t|>=5`, and
its sign was not robust. Reported-unit count matching, all released units,
eight Ward clusters, denominator variants, and fold counts did not recover the
published magnitude without changing the scientific question.

### Animal-level description

| dataset | task | skew FVE | unconstrained FVE |
|---|---|---:|---:|
| Dataset 1 | grasp | 0.02352 | 0.01879 |
| Dataset 2 | grasp | 0.00416 | 0.01729 |
| Dataset 5 | reach | 0.20243 | 0.14140 |
| Dataset 6 | reach | 0.05777 | 0.01485 |

Treating four animal means as observations gives `t(2)=-1.59, p=0.252` for
skew and `t(2)=-0.95, p=0.443` for the unconstrained model. These p-values are
descriptive and too unstable to support inference. The fold-level `df=16` in
both paper and reproduction treats overlapping cross-validation folds as if
they were independent replicates; folds are technical repeats, not animals.
All reach animals exceed all grasp animals for skew, but Dataset 6 does not
exceed both grasp animals for the unconstrained endpoint.

![Animal-level FVE](../results/figures/phase2_animal_level_fve.png)

## Resampling-unit sensitivity

Trial-held-out cross-validation was added exactly as a sensitivity analysis:
trial strata are formed within session and condition; training-trial PETHs fit
the normalizer, cross-condition mean, PCA, and dynamics; the fixed transform
and dynamics are scored on held-out-trial PETHs.

| scheme, seed 58848 | skew | unconstrained |
|---|---:|---:|
| condition held out (primary) | `t(16)=-3.99`, `p=1.06e-3` | `t(16)=-1.64`, `p=0.120` |
| trials held out (sensitivity) | `t(16)=-6.02`, `p=1.79e-5` | `t(16)=-5.63`, `p=3.76e-5` |

Across 20 fixed trial-split seeds, median t was `-6.12` (range
`[-7.37,-5.57]`) for skew and `-5.78` (range `[-6.55,-5.31]`) for the
unconstrained model; 100% of seeds reached `|t|>=5` for both. This closely
confirms the audit's alternative result.

It does not change the primary classification. Holding out trials tests
prediction of repeated measurements for conditions already represented during
training; holding out conditions tests generalization to new condition
trajectories. The eLife figure explicitly says that its plotted points are
folds across conditions. The trial analysis is scientifically useful because
it reveals a robust within-condition task difference, but it is not a substitute
for the paper-matched endpoint.

![Cross-validation unit sensitivity](../results/figures/phase2_cv_unit_sensitivity.png)

## Split-half derivative reliability

For each of 20 fixed seeds, trials were divided into balanced halves within
session and condition. Odd excess trials were excluded from that split. Each
half-PETH was projected through the same full-data normalization and PCA. Under
an additive, independent, equal-variance half-sample noise model, the
cross-half derivative product estimates signal variation and one quarter of
the squared half-difference estimates noise in the full mean.

| dataset | task | derivative reliability, mean ± SD | in-sample skew FVE | skew/reliability | in-sample full FVE | full/reliability |
|---|---|---:|---:|---:|---:|---:|
| Dataset 1 | grasp | 0.329 ± 0.015 | 0.0449 | 0.137 | 0.0512 | 0.156 |
| Dataset 2 | grasp | 0.186 ± 0.018 | 0.0387 | 0.209 | 0.0580 | 0.312 |
| Dataset 5 | reach | 0.625 ± 0.017 | 0.3158 | 0.505 | 0.3849 | 0.615 |
| Dataset 6 | reach | 0.291 ± 0.034 | 0.2006 | 0.689 | 0.2359 | 0.810 |

These results establish that 10 ms finite-difference derivatives of the
released PETHs contain substantial trial-sampling noise and that reliability
differs by dataset. They plausibly contribute to unstable held-out-condition
FVE. They do not establish a universal ceiling for every estimator, do not
bound a t statistic, and do not causally identify the source of the paper–data
discrepancy.

The Claude audit reported `0.341/0.218/0.670/0.407` from six unspecified
splits. The current reproducible 20-split implementation does not recover those
exact values, especially for Dataset 6, although the qualitative conclusion of
limited and heterogeneous derivative reliability agrees. The audit's stronger
claims that the published statistic is arithmetically unreachable and that
noise is the demonstrated dominant cause are therefore rejected.

![Derivative reliability](../results/figures/phase2_derivative_reliability.png)

## Tangling result and controls

The primary range-normalized 90th-percentile tangling values are:

| dataset | task | M1 Q90 | kinematic Q90 | SCx Q90 |
|---|---|---:|---:|---:|
| Dataset 1 | grasp | 1,296 | 920 | 2,092 |
| Dataset 2 | grasp | 1,514 | 634 | 2,677 |
| Dataset 5 | reach | 545 | 26,286 | — |
| Dataset 6 | reach | 366 | 45,685 | — |

Thus, reach kinematics are far more tangled than reach M1, while grasp M1 is
more tangled than grasp kinematics and is on the same broad scale as SCx. A
z-score kinematic control preserves grasp M1 greater than kinematics:
Dataset 1 Q90 `1,296` versus `800`, and Dataset 2 `1,514` versus `608`.

Raw physical units are no longer treated as an equal-status sensitivity. The
Russo reference implementation warns when unnormalized feature ranges exceed
one, and tangling is unit-dependent. It does not literally forbid such input,
so the audit's “disallowed” wording is too strong, but range scaling or an
explicit alternative such as z-scoring is scientifically necessary.

Dataset 6 exposes endpoint x/y, whereas the paper describes joint-angle arm
kinematics. Exact inverse kinematics are not identifiable from the release.
Dataset 5 contains both representations: replacing its two joint angles with
endpoint x/y changes kinematic Q90 from `26,286` to `24,529` (about 7%) and
leaves it roughly 45 times M1. This bounds concern for Dataset 5 but cannot
prove the missing Dataset 6 joint-angle result. The reach ordering remains
qualitatively overwhelming; the representation mismatch remains disclosed.

The published tangling degrees of freedom (`2978`) remain unreconstructed from
the stated window and reference subsampling. Project t tests over condition-time
points are not used as biological inference.

## Adjudication of the Claude audit

| substantive finding | decision | reason |
|---|---|---|
| No conclusion-changing core code error; clean-room PETHs agree | **ACCEPT** | Independent audit agreement plus trial-rate reconstruction errors ≤`3.05e-5` Hz and 26 tests. |
| Split-half derivative reliability is a missing, useful diagnostic | **ACCEPT WITH QUALIFICATION** | Limited reliability is real; exact audit values are not reproduced, and the estimator depends on an additive independent-noise model. |
| Published FVE/statistic is arithmetically unreachable and noise is the demonstrated dominant cause | **REJECT** | A reliability estimate does not bound the fold-level t statistic or identify causation; published fold means were not reconstructed. |
| Trial-held-out analysis produces a stable task difference | **ACCEPT** | Independently regenerated across 20 seeds with close numerical agreement. |
| Trial-held-out analysis upgrades the paper replication | **REJECT** | It answers a different question; the eLife figure specifies folds across conditions. |
| Condition-held-out protocol is the faithful primary reading | **ACCEPT** | Confirmed from the official eLife record and exact PDF. |
| Fold-level `df=16` overstates biological evidence | **ACCEPT** | Overlapping folds are technical replicates; the biological design has two animals per task. |
| Animal-level t values are `-1.59` and `-0.95` | **ACCEPT WITH QUALIFICATION** | Numbers reproduce, but inferential p-values are not meaningful with four confounded animals. |
| With two animals per group, `p<0.02` is mathematically impossible | **REJECT** | The ordinary two-sample t statistic has no such lower p bound as within-group variance approaches zero; the real problem is instability and lack of biological replication. |
| Wide-window and smoothing checks do not reverse the direction | **ACCEPT WITH QUALIFICATION** | They are useful bounded sensitivities and agree with the paper's 5–40 ms control, but cannot be used to tune the frozen endpoint; current release outputs preserve the audit tables as reviewer evidence. |
| D6 uses endpoint rather than stated joint-angle kinematics | **ACCEPT** | The mismatch is real and exact inverse kinematics are unavailable. |
| D5 endpoint control makes that mismatch unlikely to reverse the reach ordering | **ACCEPT WITH QUALIFICATION** | Dataset 5 changes by ~7%; this is a proxy, not direct proof for Dataset 6. |
| Raw-unit tangling should be de-emphasized | **ACCEPT WITH QUALIFICATION** | Correct scientifically; reference code warns rather than forbids. Range and z-score controls agree. |
| Grasp spike counts are linearly interpolated before smoothing | **ACCEPT WITH QUALIFICATION** | This matches the released 100 Hz arrays and reconstructs PETHs; it adds a small interpolation kernel and should be disclosed, but cannot explain the missing unconstrained result. |
| Ward clusters may be fitted separately by animal; grasp count matching is diagnostic-only | **ACCEPT** | Both are minor/secondary and do not alter the frozen primary result. |
| Tangling normalization factors are fitted on the analysis window | **ACCEPT WITH QUALIFICATION** | True in this implementation; the reference normalizes all supplied samples, but the exact supplied author window is unknown. |
| There is a 20-versus-25 ms version conflict for central jPCA | **REJECT** | Exact PDF: 25 ms for central preprocessing; 20 ms belongs to decoding. |
| Tangling `df=2978` is unresolved | **ACCEPT** | No released specification reconstructs it; no biological inference is based on it here. |
| Frame the outcome as partial reproduction/discrepancy, not biological refutation | **ACCEPT** | This is the strongest conclusion supported by the evidence. |

## Remaining limitations

1. Two animals per task, with task fully confounded with animal and other design
   factors, cannot support a general biological task contrast.
2. Sequential grasp pseudo-populations and simultaneous reach populations do
   not have equivalent single-trial population meaning.
3. Exact published unit identities, folds, and full analysis code were not
   released. Count matching is a transparent reconstruction, not recovery.
4. Split-half reliability assumes independent, additive, comparable noise and
   balanced half samples; it is diagnostic rather than causal.
5. Tangling is sensitive to representation, normalization, dimensionality,
   regularization, and time sampling. The primary qualitative ordering is
   robust to the bounded valid checks performed, but the reported p-values and
   absolute Q are not portable biological quantities.
6. Rotations, tangling, LFADS gains, and prediction do not identify autonomous
   recurrence or a particular circuit mechanism.

## Reproducibility and release status

From the repository root with Python 3.12:

```text
python -m venv .venv
python -m pip install -r environment/requirements-lock.txt
python -m pip install -e . --no-deps
python scripts/download_suresh2020.py
python scripts/run_phase2_core.py
python scripts/run_phase2_audit_analyses.py
python -m pytest -q
```

The raw 2.97 GB deposit, processed caches, partial downloads, local secrets,
and third-party document/code bundles are excluded by `.gitignore`. Result
tables and figures are regenerated by versioned scripts and have SHA-256
manifests. Project-authored work has an MIT license; data and third-party
licensing/attribution are separated in `NOTICE.md`. No secret pattern or local
absolute path is intended in the release set. No push or publication was
performed.

The repository is ready for a private human review and technically ready to be
made public after the owner chooses repository metadata and performs one final
human scientific read. It should not be represented as peer reviewed.

## AI-use disclosure

Generative AI was used extensively. OpenAI Codex implemented, tested,
recomputed, adjudicated, and documented the project under user direction. A
separate Claude agent performed the independent audit in
`audits/claude_phase2_independent_audit.md`. Separate models and clean-room
calculations reduce correlated implementation error but do not substitute for
human peer review, domain expertise, or author clarification.
