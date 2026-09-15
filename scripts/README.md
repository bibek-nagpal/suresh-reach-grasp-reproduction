# Reproducible entry points

Run from the repository root after installing the locked environment and the
package in editable mode.

- `download_suresh2020.py`: cross-platform, resumable download of frozen
  Zenodo record 4147456; verifies byte counts and MD5 hashes and writes
  `audits/data_manifest.csv`.
- `download_suresh2020.ps1`: equivalent Windows/PowerShell downloader.
- `run_phase2_core.py`: frozen condition-held-out linear-dynamics and tangling
  analyses; writes primary tables and a checksummed run manifest.
- `run_phase2_audit_analyses.py`: split-half derivative reliability,
  trial-versus-condition cross-validation sensitivity, animal-level summaries,
  tangling controls, and final figures.
- `diagnose_linear_dynamics.py`: prespecified condition, unit-count,
  denominator, and fold-seed diagnostics used at the original checkpoint.

Both analysis runs are deterministic under recorded seeds. They use at most
four CPU threads and no paid service, GPU, or network access after data
acquisition.
