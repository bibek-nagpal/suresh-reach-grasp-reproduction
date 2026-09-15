# Dataset access audit — 14 September 2026

## Purpose and standard

This audit distinguishes four different claims that are often conflated:

1. a landing page exists;
2. a programmatic metadata manifest is readable;
3. a download route resolves to actual bytes; and
4. the complete dataset has been downloaded and parsed.

Phase I verified levels 1–3 for every finalist. It did **not** perform level 4 for multi-gigabyte collections. Small payloads were read in memory solely to verify delivery and compute hashes; they were not retained as research data. Full acquisition awaits approval.

All checks below were made on 14 September 2026 from the project machine in Asia/Calcutta.

## Finalist 1 — Suresh reach/grasp data

| Check | Result |
|---|---|
| Authoritative identifier | Dryad DOI `10.5061/dryad.xsj3tx9cm`, version 2 |
| Public mirror | Zenodo record `4147456` |
| Manifest | 21 files, 2,966,572,803 bytes |
| Metadata access | Zenodo record API returned the full file manifest without authentication |
| Real payload check | `ReadMe.md` content endpoint returned HTTP 200 and 9,989 bytes |
| SHA-256 | `a893d57702a6bd21178ec2d7a04823648962b0160ff3d00c9bb873feb340b0e0` |
| Repository checksum corroboration | Payload matched listed MD5 `457397dcb9f87fa749447b674c849a77` |
| Status | **Verified accessible without account through Zenodo mirror** |

The manifest includes `Dataset1` through `Dataset6`, `lfads_data.mat`, and the README. Dataset descriptions identify six and nine sequential grasp sessions, two simultaneous grasp populations, and two simultaneous reach populations.

Dryad's current API exposed metadata but returned an authorization requirement for automated file payload retrieval. The human-facing Dryad record remains public and is the correct scholarly citation. For reproducible acquisition, use the Zenodo mirror and record both identifiers in the raw-data manifest.

Phase II integrity requirement: after download, compare each file against the checksum exposed by the Zenodo record and freeze the entire manifest before parsing.

## Finalist 2 — Stringer two-photon and electrophysiology data

### Two-photon collection

| Check | Result |
|---|---|
| Official record | Janelia Figshare article `6163622`, version 6 |
| Manifest | 23 files, 12,665,834,349 bytes |
| License | CC BY-NC 4.0 as reported by Figshare |
| Metadata access | Figshare API returned the full manifest without authentication |
| Large-file route | Download endpoint returned a redirect to a signed object-storage URL |
| Real payload check | `dbspont.mat`, file ID `11152670`, returned HTTP 200 and 861 bytes |
| SHA-256 | `77a00dbbb4883fd64a4b29d484352336dbdd4ff34fdd02d5309d79642ce54243` |
| Status | **Verified accessible** |

### Eight-probe Neuropixels collection

| Check | Result |
|---|---|
| Official record | Janelia Figshare article `7739750`, version 4 |
| Manifest | 5 files, 2,118,108,850 bytes |
| License | CC BY-NC 4.0 as reported by Figshare |
| Metadata access | Figshare API returned the full manifest without authentication |
| Large-file route | Download endpoint returned a redirect to a signed object-storage URL |
| Real payload check | `ephysLoad.m`, file ID `14570105`, returned HTTP 200 and 4,724 bytes |
| SHA-256 | `fc908df232f091ffa881cea920b17f49b3411559a996f917e8b081392b2128da` |
| Status | **Verified accessible** |

The official analysis repository was also reachable and includes MATLAB loaders and SVCA-related analysis. A full reproducibility audit should pin a commit hash during Phase II.

## Finalist 3 — Neural Latents Benchmark '21

### DANDI dataset manifests

The official NLB dataset index was reconciled with current published DANDI versions.

| Dandiset | Published version | Bytes | Assets | DANDI validation status |
|---|---:|---:|---:|---|
| 000127 | 0.220113.0359 | 1,823,368,810 | 2 | Valid |
| 000128 | 0.220113.0400 | 694,004,935 | 2 | Valid |
| 000129 | 0.241017.1444 | 50,965,512 | 2 | Valid |
| 000130 | 0.241017.1448 | 15,673,496 | 2 | Valid |
| 000138 | 0.220113.0407 | 149,392,888 | 2 | Valid |
| 000139 | 0.220113.0408 | 77,300,692 | 2 | Valid |
| 000140 | 0.220113.0408 | 29,896,840 | 2 | Valid |

Combined size is 2,840,603,173 bytes.

| Check | Result |
|---|---|
| Metadata access | DANDI API returned published versions, asset manifests, sizes, and validation status without authentication |
| Real payload check | Dandiset 000128 MC_Maze test NWB asset returned 3,392,688 bytes |
| SHA-256 | `ad802feb85beb41660550ee9820ad42e9e591dd61c10d401d1cf2eab3ab5de10` |
| Status | **Verified accessible** |

### Public test-evaluation file

The official `nlb_tools` repository stores `data/eval_data_test.h5` through Git LFS.

| Check | Result |
|---|---|
| Pointer object ID | SHA-256 `f2f434d30193251b58e6a693381fdd185c8fbc0e47d38f8810e65295bc42c865` |
| Declared size | 105,927,616 bytes |
| LFS negotiation | Unauthenticated batch request returned a signed download action |
| Object route | HEAD returned HTTP 200, the declared content length, and byte-range support |
| Local prerequisite | Git LFS 3.7.1 is installed |
| Status | **Verified resolvable; full object not downloaded in Phase I** |

The repository states that test truth became public in January 2026 after EvalAI closed. Phase II should pin the repository revision and hash the downloaded object before any evaluation.

## Near-miss access observations

### Michaels et al. 2025

The Dryad record `10.5061/dryad.0vt4b8hbr`, version 2, exposed a manifest of 51 files totaling 1,694,614,743 bytes. It contains 49 MATLAB session files plus a README and session overview PDF. The landing page is public, but programmatic payload retrieval through the current Dryad API requested a bearer token during this audit. Public metadata alone was not treated as a successful payload check. The study's human data are request-only.

### Gallego et al. 2020

The paper describes exact data/code as available on reasonable request. No complete public study deposit was verified, so it did not pass the project's access gate.

## Reproduction implications

- Use immutable dataset versions or record-level identifiers wherever possible.
- Never treat a signed object URL as permanent; retain the repository identifier and resolve it afresh.
- Store downloaded research data only under `data/raw/`, which is ignored by version control.
- Generate a machine-readable manifest containing source URL, version, byte count, and checksum immediately after acquisition.
- Do not substitute a repository mirror without citing the authoritative DOI and documenting equivalence.

## Official records

- [Suresh Dryad DOI](https://doi.org/10.5061/dryad.xsj3tx9cm)
- [Suresh Zenodo mirror](https://zenodo.org/records/4147456)
- [Stringer two-photon Figshare](https://janelia.figshare.com/articles/dataset/Recordings_of_ten_thousand_neurons_in_visual_cortex_during_spontaneous_behaviors/6163622)
- [Stringer Neuropixels Figshare](https://janelia.figshare.com/articles/dataset/Eight-probe_Neuropixels_recordings_during_spontaneous_behaviors/7739750)
- [NLB dataset index](https://neurallatents.github.io/datasets.html)
- [DANDI Archive](https://dandiarchive.org/)
- [NLB tools repository](https://github.com/neurallatents/nlb_tools)
