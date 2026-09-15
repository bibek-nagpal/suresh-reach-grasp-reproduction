# Project state

Last updated: 2026-09-16 (Asia/Calcutta)

## Current phase and disposition

**Phase II is complete and closed.** The Suresh et al. project is preserved as
a rigorous CPU-only reproduction/discrepancy study. No speculative extension,
LFADS training, paid compute, public push, or replacement project has begun.

The final scientific classification is **partial, quantitatively discrepant
reproduction**:

- The paper-matched condition-held-out skew result preserves the
  reach-greater-than-grasp direction: `t(16)=-3.986`, `p=0.00106`, versus
  published `t(16)=-19.44`.
- The condition-held-out unconstrained result is not robust:
  `t(16)=-1.643`, `p=0.11986`, versus published `t(16)=-21.37`.
- Trial-held-out sensitivity is stable across 20 seeds (median t `-6.12` skew,
  `-5.78` unconstrained), but it tests repeated-trial prediction for known
  conditions and does not replace the paper's across-condition endpoint.
- Split-half derivative reliability is limited and heterogeneous
  (`0.329/0.186/0.625/0.291` for Datasets 1/2/5/6). This plausibly contributes
  to instability but does not mathematically bound the published t statistic or
  prove the cause of the discrepancy.
- Tangling reproduces qualitatively under range normalization and an
  independent z-score control. Absolute values, degrees of freedom, and the
  Dataset 6 kinematic representation remain method-dependent limitations.

The authoritative report is
`reports/phase2_final_technical_report.md`. The earlier
`reports/phase2_checkpoint.md` is retained as a dated checkpoint and marked
superseded where the audit changed interpretation.

## Resource envelope and actual use

Reference laptop:

- Intel Core i5-11300H, 4 cores / 8 logical processors;
- approximately 8 GB RAM;
- NVIDIA MX450 with 2 GB VRAM, not used;
- Windows 11 and local CPython 3.12.

Data comprise 21 files and 2,966,572,803 bytes. Processed caches currently use
about 17.1 MB. The final cached core run peaked at 219,852,800 bytes; the final
additive run took 35.72 seconds and peaked at 308,899,840 bytes. Raw work is
session-streamed, so the full archive is never expanded in memory.

Incremental paid compute/API expenditure through Phase II: **₹0**. Scientific
success never depended on cloud, HPC, a GPU, or LFADS retraining.

## Completed foundation

- Downloaded and verified 21/21 public files against recorded size and MD5.
- Recorded data/source provenance, schemas, software versions, resource use,
  run commands, and SHA-256 output manifests.
- Implemented grasp/reach loading, event alignment, smoothing, condition
  averaging, normalization, PCA, constrained/unconstrained dynamics,
  condition CV, tangling, single-trial reconstruction, stratified trial CV,
  split-half derivative reliability, and animal-level summaries.
- Froze acceptance criteria before primary evaluation and kept subsequent
  analyses labeled as diagnostics or sensitivities.
- Validated the exact eLife PDF: 25 ms for central preprocessing; 20 ms only
  for Gaussian-versus-LFADS decoding.
- Independently adjudicated every substantive finding in the Claude audit.
- Passed 26 implementation and repository-hygiene tests and reconstructed frozen PETHs from
  single-trial arrays to float32 precision.
- Added final figures, a self-contained report, README, dependency lock,
  download/checksum entry points, MIT license, attribution, AI-use disclosure,
  and Git exclusions for data, caches, secrets, and third-party binaries.

## Scientific boundaries

- Four animals (two per task) do not support population-level biological
  inference; task is fully confounded with animal and several design factors.
- Cross-validation folds and condition-time points are technical, not
  biological, replicates.
- Sequential grasp pseudo-populations and simultaneous reach populations do
  not have the same single-trial meaning.
- Released unit identities, exact author fold assignments, and full study code
  are unavailable.
- Rotations, tangling, LFADS gains, and prediction do not identify autonomous
  recurrence or a circuit mechanism.
- Dataset 6 contains endpoint x/y rather than the joint-angle arm kinematics
  described in the paper; no exact inverse reconstruction is possible.

## Release state

The repository is technically ready for a private human review and then a
public GitHub release if the owner chooses. It has not been pushed or published.
All scientific work and review were extensively AI-assisted; the independent
Claude audit is not human peer review. A qualified human should read the final
report before any public scientific claim.

## Recommended next decision

Close this scientific question here. If a new project is desired, select a
dataset with within-animal task contrasts or more independent animals/sessions.
That is a new authorization decision; it has not been started in this project.
