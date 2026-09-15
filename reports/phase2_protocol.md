# Phase II preregistered replication protocol

> **Completed protocol.** The frozen targets in this file were applied before
> outcome analysis. Final results and post-checkpoint audit additions are in
> [`phase2_final_technical_report.md`](phase2_final_technical_report.md).

**Frozen:** 15 September 2026, before inspecting reproduced outcome statistics.
**Status:** checkpoint reached; amendments are appended below and the frozen criteria are unchanged.

## Objective

Test whether the released Suresh et al. data reproduce the reported separation between reach- and grasp-related M1 population dynamics under the paper-matched analysis, before running extensions. The central target is the cross-validated fraction of derivative variance explained by skew-symmetric and unconstrained linear dynamics. Tangling and Gaussian-smoothed decoding are secondary corroborating targets. Released LFADS output is optional artifact-based verification; LFADS training is excluded.

The machine-readable criteria are [`../configs/replication_targets.yaml`](../configs/replication_targets.yaml). The frozen confound registry is [`../configs/confounds.yaml`](../configs/confounds.yaml).

## Source-defined analysis

The primary paper specifies 100 Hz resampling, trial averaging, 25 ms Gaussian smoothing, per-neuron normalization, cross-condition mean subtraction for jPCA, and PCA to ten dimensions. Reach is analyzed in four condition folds per animal and grasp in five. The headline windows are 700 ms, represented here as the half-open interval −350 to +350 ms (70 samples), centered on reach movement onset and grasp maximum aperture. The derivative is predicted from current neural state using either an unconstrained matrix or a skew-symmetric matrix. The primary FVE centers the held-out derivative per dimension as shown in the paper's equation; the uncentered denominator used by the Churchland reference implementation is retained as a named compatibility sensitivity. Forward differences are always taken within condition.

The archived Churchland jPCA code establishes a range-plus-10 spikes/s soft-normalization default, which is primary for the linear-dynamics analysis. The Russo tangling code independently uses range plus five, which remains primary only for tangling. The reaching files expose more motor-channel sorted units (142 and 165) than the Methods report (76 and 107), without unit identities or an exclusion rule for the published subsets. Before judging the reach–grasp result, the reconstruction therefore fixes a count-matched primary rule that retains the reported number of units with the highest session mean firing rates, plus a mandatory all-released-unit sensitivity. This reconstructive choice cannot establish the exact original subset and is treated as a methodological limitation.

The primary five-fold grasp FVE quantification uses all 35 individual object conditions, seven held out per fold. Eight Ward-linked posture clusters are used for the trajectory visualization and a leave-one-cluster-out control. This reading is fixed from Figure 1—figure supplement 2F, which explicitly distinguishes the 35-condition five-fold analysis from the eight-cluster leave-one-out analysis; the article's broader object-clustering paragraph is otherwise ambiguous on this point.

Tangling uses 20-dimensional grasp and six-dimensional reach representations over −200 to +100 ms around the named alignment event. The implementation follows the Russo reference code where the Suresh paper is silent: within-condition first differences, a 20 ms comparison step, soft normalization by range plus five, and denominator regularization equal to 0.1 times summed PC variance.

## Acceptance hierarchy

### Primary result

The paper reports pooled fold-level reach–grasp statistics of `t(16)=-19.44, p=4.67e-13` for the skew-symmetric model and `t(16)=-21.37, p=1.57e-14` for the unconstrained model, using grasp-minus-reach ordering.

- **Full quantitative replication:** every animal shows higher mean reach FVE than grasp FVE in both model classes; pooled t statistics have the paper's sign and are within 25% of the published magnitude; p ≤ 1e-8.
- **Directional but quantitatively discrepant:** all animal-level orderings reproduce, both pooled |t| ≥ 5, and p ≤ 1e-4, but at least one t statistic misses the 25% tolerance.
- **Not reproduced:** a pooled ordering reverses, an animal-level ordering fails, or |t| < 5 after implementation and split logic pass validation.

Degrees of freedom must equal 16 only if the exact fold construction is recovered. If ambiguous folds require enumerated or repeated balanced splits, the paper's fold-level t is reported for comparability but split-distribution and animal-level intervals govern interpretation.

### Tangling

Required qualitative orderings are: reach kinematics more tangled than reach M1 in both reach animals; grasp M1 at least as tangled as grasp kinematics in both grasp animals; grasp M1 and SCx on the same qualitative scale. Published technical-unit contrasts are `t(2978)=-43` and `-39`; matching within 25% is a full numerical check, but these t tests do not supply animal-level biological replication.

### Decoding

For Gaussian-smoothed data, aggregate reference values are approximately `R²=0.57` for reach and `0.37` for grasp. Agreement within ±0.15 with reach above grasp is the secondary target. Released LFADS products, if sufficiently documented, target approximately 0.93 for reach and 0.46 for grasp and a larger LFADS-minus-Gaussian improvement for reach. This cannot validate LFADS training.

## Validation gates

Before judging real outcomes:

1. verify every raw file size and archive checksum;
2. inventory MATLAB variables, shapes, dtypes, missingness, event ranges, trial counts, objects/directions, cortical areas, and units;
3. test Gaussian kernel normalization and impulse width;
4. recover known rotations from synthetic oscillators and reject rotations in non-dynamic/shuffled controls;
5. verify unconstrained regression cannot fit worse in-sample than its skew-constrained subset;
6. verify fold-held conditions never enter model fitting;
7. verify numerical derivatives never cross condition boundaries;
8. compare the Python tangling implementation against the published MATLAB algorithm on a hand-computable fixture;
9. log wall time and peak memory for each data stage.

## Resource and stopping rules

Use CPU only, at most four compute threads, one raw session in memory at a time, <4 GB normal memory, <6 GB peak memory, and ≤25 GB disk. The core requires ₹0 paid compute/API expenditure. No speculative extension begins before the checkpoint report. Any conclusion-changing ambiguity is escalated rather than resolved by outcome-dependent choice.

## Primary sources

- Suresh et al. (2020), [eLife 9:e58848](https://elifesciences.org/articles/58848).
- Suresh et al. dataset, [Dryad DOI 10.5061/dryad.xsj3tx9cm](https://doi.org/10.5061/dryad.xsj3tx9cm); acquisition mirror [Zenodo 4147456](https://zenodo.org/records/4147456).
- Russo et al. reference implementation, [trajectory-tangling](https://github.com/aarusso/trajectory-tangling).
- Churchland et al. (2012), [Neural population dynamics during reaching](https://pmc.ncbi.nlm.nih.gov/articles/PMC3393826/).

## Post-freeze implementation amendments

These changes did not alter the acceptance thresholds.

1. One Dataset 2 trial lacked the complete 700 ms window plus the four-sigma smoothing margin and was excluded before condition averaging. No Dataset 1 trials were excluded. The exclusion is encoded in each build record.
2. The release contains 63/61 M1 units for sequential grasp, while the paper reports 58/53. The frozen all-released-unit primary was retained and a highest-mean-rate count-matched sensitivity was added, mirroring the prespecified reach handling.
3. The article is internally ambiguous about the headline grasp conditions: the Object clustering Methods say eight Ward clusters were used for Figure 1 quantification, while Figure 1—figure supplement 2F calls the 35-object five-fold analysis “standard” and explicitly uses leave-one-out for eight clusters. Both 35-object/five-fold and eight-cluster/five- and eight-fold versions were therefore reported; none met the central acceptance rule.
4. The Russo reference code requires non-neural inputs to have feature ranges no larger than one. Kinematic range scaling (offset zero) is therefore the primary tangling convention. Raw physical units and range-plus-five are retained as conclusion-changing sensitivities.

The outcome and rationale for stopping before extensions are in [`phase2_checkpoint.md`](phase2_checkpoint.md).
