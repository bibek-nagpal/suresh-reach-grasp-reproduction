# Phase II central-replication checkpoint

> **Historical checkpoint.** This report records the state at the original
> stopping gate. It is superseded for current interpretation by
> [`phase2_final_technical_report.md`](phase2_final_technical_report.md), which
> adjudicates the independent Claude audit, adds trial-resampling and
> derivative-reliability analyses, corrects the smoothing and tangling
> normalization language, and closes Phase II.

**Checkpoint date:** 15 September 2026 (Asia/Calcutta)

**Status:** central endpoint not reproduced under the frozen criteria; extensions paused
**Paid compute/API expenditure:** ₹0

## Executive finding

The released data reproduce the paper's broad qualitative contrast under the tangling analysis, and the skew-symmetric linear fit is stronger for reach than grasp. They do **not** reproduce the published magnitude or robustness of the central cross-validated linear-dynamics result under the frozen pipeline. The paper-equation unconstrained result is not significant, one reach animal fails the prespecified animal-level ordering, and arbitrary condition folds materially change the result. This meets the preregistered “not reproduced” rule and triggers PI escalation before extensions.

This is a reproduction classification, not evidence that the biological claim is false. Exact author unit identities, condition folds, and executable study code were not released, and the article contains conflicting descriptions of the grasp condition construction.

## Data and computational foundation

- Source: Suresh et al. Dryad DOI `10.5061/dryad.xsj3tx9cm`, version 2, via Zenodo record `4147456`.
- Integrity: 21/21 files match their recorded size and MD5; total 2,966,572,803 bytes. See `audits/data_manifest.csv`.
- Schema: all 20 MATLAB files inventoried. The raw release has 15 sequential grasp sessions, two simultaneous grasp sessions, two reach sessions, and one LFADS artifact. See `audits/dataset_schema.json`.
- Artifact: the LFADS file contains raw counts, inferred rates, 30 factors, condition IDs, and timing for two reach and two grasp datasets. It is sufficient for later downstream verification but not independent training reproduction.
- Environment: locked local Python 3.12 environment on Windows 11; 17/17 tests pass.
- Storage: 2.97 GB raw data and 4.46 MB processed caches, well below the 25 GB cap.
- Compute: CPU only, four-thread cap. A complete cached rerun took about five seconds and peaked at 213,897,216 bytes. The cold session-wise build was not peak-instrumented, an audit limitation; it completed without memory pressure, and instrumentation is now encoded for future cold runs.

## Frozen central target

The primary analysis used 100 Hz data, 25 ms Gaussian smoothing, per-neuron range-plus-10 normalization, cross-condition mean subtraction, ten PCs, a 700 ms half-open window centered on movement onset (reach) or maximum aperture (grasp), within-condition forward differences, and condition-held-out regression. The paper-equation centered derivative denominator was primary; the uncentered Churchland-code denominator was a compatibility sensitivity.

The preregistered primary used 35 individual grasp objects in five folds, all released sequential M1 units, and four-fold reach results count-matched to the paper by an outcome-independent highest-session-rate rule. The released identities of the paper's included units and exact folds are unavailable.

## Linear-dynamics results

### Primary pooled comparison

| Model and FVE definition | Grasp mean | Reach mean | Reproduced | Published |
|---|---:|---:|---:|---:|
| Skew, paper-centered | 0.0138 | 0.1301 | `t(16)=-3.99`, `p=0.00106` | `t(16)=-19.44`, `p=4.67e-13` |
| Unconstrained, paper-centered | 0.0180 | 0.0781 | `t(16)=-1.64`, `p=0.120` | `t(16)=-21.37`, `p=1.57e-14` |
| Skew, code-uncentered | 0.0155 | 0.1587 | `t(16)=-5.29`, `p=7.35e-5` | no separate published target |
| Unconstrained, code-uncentered | 0.0197 | 0.1079 | `t(16)=-2.45`, `p=0.0261` | no separate published target |

The paper-centered skew result preserves direction but is about 79% smaller in absolute t magnitude than published and falls below the frozen `|t|>=5` discrepancy threshold. The unconstrained result fails decisively.

### Animal-level means

| Dataset | Task | Units | Skew FVE | Unconstrained FVE |
|---|---|---:|---:|---:|
| Dataset 1 | grasp | 63 released | 0.0235 | 0.0188 |
| Dataset 2 | grasp | 61 released | 0.0042 | 0.0173 |
| Dataset 5 | reach | 76 count-matched | 0.2024 | 0.1414 |
| Dataset 6 | reach | 107 count-matched | 0.0578 | 0.0149 |

Both reach animals exceed both grasp animals for the skew fit. Dataset 6 does not exceed either grasp animal for the unconstrained fit, violating the frozen animal-level criterion.

### Serious discrepancy diagnosis

1. **Unit counts.** The paper reports grasp M1 counts 58/53 and reach counts 76/107. The release exposes 63/61 and 142/165. Highest-rate count matching barely changed the 35-object result (`t=-4.01` skew; `-1.66` unconstrained). All-unit reach sensitivity increased Dataset 5 but did not rescue Dataset 6.
2. **Object construction.** The paper's Methods say eight Ward groups were used to quantify Figure 1, but its supplementary caption calls 35 objects the standard five-fold analysis and says eight clusters used leave-one-out. Eight-cluster/five-fold results were `t=-1.36` skew and `-1.51` unconstrained; explicit leave-one-cluster-out was also below threshold. No interpretation recovered the target.
3. **Fold assignments.** Across 100 fixed seeds for the 35-object analysis, skew t had median -3.71 (95% range -4.87 to -2.37); only 1% reached `|t|>=5`. Unconstrained t had median -0.39 (95% range -3.23 to +1.96); none reached `|t|>=5`. The unconstrained sign can reverse solely from condition partitioning.
4. **FVE denominator.** The uncentered reference-code denominator improves the skew statistic past the minimum discrepancy threshold but leaves it far from the paper and does not rescue the unconstrained model.
5. **Validation.** Synthetic oscillator, constrained-regression, fold-exclusion, derivative-boundary, smoothing, reach-event, and hand-computable tangling tests all pass. The implementation follows the archived Churchland regression orientation and within-condition forward difference. No coding defect found in these checks explains the discrepancy.

## Tangling results

With neural range-plus-five normalization and kinematic range scaling as required by the released reference routine, all qualitative targets pass:

| Dataset | Task | M1 Q90 | Kinematic Q90 | SCx Q90 |
|---|---|---:|---:|---:|
| Dataset 1 | grasp | 1,296 | 920 | 2,092 |
| Dataset 2 | grasp | 1,514 | 634 | 2,677 |
| Dataset 5 | reach | 545 | 26,286 | — |
| Dataset 6 | reach | 366 | 45,685 | — |

Thus reach kinematics are much more tangled than reach M1, grasp M1 is more tangled than grasp kinematics, and grasp M1/SCx are on the same broad scale. Pooled log-ratio contrasts are stronger than published (`t=-125.5` and `-94.8`), but have `df=1288`, not the reported `df=2978`; the latter cannot be reconstructed from the stated 300 ms window and reference-code 20 ms subsampling.

The grasp conclusion depends on an underreported scale convention. With raw kinematic units, mean log(M1/kinematic) reverses from +0.367 to -1.167 in Dataset 1 and from +0.795 to -0.408 in Dataset 2. Range-plus-five also reverses Dataset 1. The primary range scaling is supported by the reference code's explicit range requirement, but this sensitivity materially limits the evidential weight of the exact comparison.

## Methodological concerns

- Fold-level and time-point t tests treat technical units as independent and greatly overstate biological replication relative to the four animals.
- Task, effector, subjects, recording mode, timing, condition geometry, and kinematic dimensionality remain inseparable confounds.
- Sequential grasp pseudo-populations cannot establish single-trial population dynamics.
- Exact analyzed neuron identities and fold assignments are absent; release counts conflict with Methods counts.
- The article is internally inconsistent about grasp condition clustering, and the tangling degrees of freedom are not reconstructible from stated methods.
- Tangling ratios are scale-dependent; the reference normalization must be made explicit for interpretation.
- Rotations, low tangling, and predictive fits remain descriptive rather than proof of autonomous recurrent generation.

## Work intentionally not begun

Gaussian decoding, downstream use of the released LFADS artifact, surrogate nulls, input-augmented state-space models, nonlinear controls, and speculative extensions were not started. Continuing them before resolving or explicitly accepting the central failure would violate the stopping rule. LFADS training remains excluded regardless of the next decision.

## Recommendation

Do not proceed directly to the planned extension. First attempt a tightly scoped method-recovery step: seek exact author analysis code or, at minimum, the neuron identities/exclusion rule, condition folds, clustering convention, and tangling normalization/sample mask. Then rerun the frozen endpoint once without outcome-driven tuning.

If those details cannot be recovered, choose explicitly between (a) re-scoping this project as a robustness/reproducibility study centered on the discrepancy, or (b) returning to the stronger alternative project. No paid compute is needed for either choice.

## Audit map

- Frozen criteria: `configs/replication_targets.yaml`
- Confounds: `configs/confounds.yaml`
- Raw provenance/checksums: `audits/data_manifest.csv`
- Primary-source checksums: `audits/source_manifest.csv`
- Dataset schema: `audits/dataset_schema.json`
- Core run record: `audits/phase2_core_run.json`
- Fold results: `results/tables/linear_dynamics_folds.csv`
- Condition/count diagnostics: `results/tables/linear_dynamics_diagnostics.csv`
- Fold-seed sensitivity: `results/tables/linear_dynamics_seed_sensitivity.json`
- Tangling summaries: `results/tables/tangling_summary.csv`
- Tangling scale sensitivity: `results/tables/tangling_normalization_sensitivity.csv`
- Cost ledger: `audits/cost_ledger.csv`
- Tests: `tests/`

## Post-checkpoint audit addendum

The final close-out retained the numerical primary endpoint above and made the
following interpretation changes:

- The exact eLife PDF confirms 25 ms Gaussian smoothing for the central jPCA
  analysis; 20 ms is used separately for Gaussian-versus-LFADS decoding.
- Condition-held-out CV remains primary. Trial-held-out CV is stable but tests
  a different generalization target and is a sensitivity only.
- Cross-validation folds are technical replicates. Animal-level t values are
  shown descriptively, not as biological inference.
- Split-half derivative reliability is limited and heterogeneous, but does not
  prove the cause of the paper–reproduction discrepancy or bound the t
  statistic.
- Raw-unit kinematic tangling is de-emphasized because the reference code warns
  on unnormalized ranges and the metric is unit-dependent. Both valid range and
  z-score controls preserve the grasp ordering.
- The Dataset 6 endpoint-versus-stated-joint-angle mismatch remains unresolved;
  a Dataset 5 representation control shows no qualitative reach reversal.

All exact additions and audit dispositions are in the final technical report.

## Primary sources

- Suresh et al. (2020), [eLife 9:e58848](https://elifesciences.org/articles/58848).
- Dataset DOI [10.5061/dryad.xsj3tx9cm](https://doi.org/10.5061/dryad.xsj3tx9cm) and [Zenodo record 4147456](https://zenodo.org/records/4147456).
- Churchland Lab, [released jPCA code](https://churchland.zuckermaninstitute.columbia.edu/content/code).
- Russo et al., [trajectory-tangling reference code](https://github.com/aarusso/trajectory-tangling).
