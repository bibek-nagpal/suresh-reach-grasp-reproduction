# Suresh et al. (2020) reach–grasp dynamics replication

This repository is an independent CPU-only reproduction and discrepancy analysis of
Suresh et al., “Neural population dynamics in motor cortex are different for
reach and grasp,” *eLife* 9:e58848 (2020).

## Result

The paper-matched analysis reproduces the direction of the skew-symmetric
reach–grasp contrast, but not the published magnitude, and it does not recover
the unconstrained-linear endpoint. The correct classification is **partial,
quantitatively discrepant reproduction**—not confirmation of the full central
claim and not evidence that the underlying biology is absent.

| condition-held-out endpoint | reproduction | paper |
|---|---:|---:|
| skew-symmetric | `t(16) = -3.99`, `p = 0.0011` | `t(16) = -19.44` |
| unconstrained | `t(16) = -1.64`, `p = 0.120` | `t(16) = -21.37` |

The secondary tangling ordering is qualitatively reproduced under the
reference-compatible range normalization and an independent z-score control.
Trial-held-out analysis yields a stable reach–grasp difference, but it answers
a different predictive question and is retained as sensitivity analysis only;
the eLife figure explicitly describes condition-held-out folds.

![Derivative reliability and fitted FVE](results/figures/phase2_derivative_reliability.png)

The complete interpretation, audit adjudication, tables, and limitations are
in [`reports/phase2_final_technical_report.md`](reports/phase2_final_technical_report.md).

## Reproduce locally

Requirements: Python 3.12, approximately 3 GB for raw data, and a CPU laptop.
The verified reference machine had an Intel i5-11300H, 8 GB RAM, and no usable
GPU requirement. Paid compute/API cost is ₹0.

```text
python -m venv .venv
python -m pip install -r environment/requirements-lock.txt
python -m pip install -e . --no-deps
python scripts/download_suresh2020.py
python scripts/run_phase2_core.py
python scripts/run_phase2_audit_analyses.py
python -m pytest -q
```

The downloader resumes partial transfers and verifies every file against the
frozen Zenodo record. A PowerShell equivalent is available at
`scripts/download_suresh2020.ps1`. Raw data and processed caches are ignored by
Git; versioned result tables, figures, run manifests, and checksums are the
auditable outputs.

## Repository map

- `src/`: loaders, preprocessing, dynamics, tangling, and resampling code.
- `scripts/`: download and analysis entry points.
- `configs/`: frozen targets and confounds.
- `results/`: machine-readable tables and final figures.
- `reports/`: protocol, checkpoint, and final technical report.
- `audits/`: data provenance, checksums, run manifests, and AI audit.
- `literature/`: source inventory; third-party binaries are not distributed.

## Scope and interpretation

The four animals are split by task (two grasp, two reach), while task also
differs in effector, recording mode, condition geometry, and kinematics.
Cross-validation folds are technical replicates, not independent animals.
Rotations, tangling, and predictive performance are descriptive properties and
do not identify autonomous recurrence or a particular circuit mechanism.

LFADS retraining is deliberately excluded: it is unnecessary for the central
scientific evaluation and would violate the laptop-first design. See
[`NOTICE.md`](NOTICE.md) for data/source attribution and the extensive-AI-use
disclosure. This repository was prepared for review but has not been pushed or
published by this task.
