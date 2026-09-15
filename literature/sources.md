# Literature and source inventory

**Cutoff:** 14 September 2026. Primary papers, official repositories, and official dataset records are preferred. The notes below are reconnaissance summaries, not substitutes for the papers.

## Recommended project: reach versus grasp

### Suresh et al. 2020

- Paper: [Neural population dynamics in motor cortex are different for reach and grasp](https://elifesciences.org/articles/58848)
- Version-of-record PDF: [eLife PDF](https://cdn.elifesciences.org/articles/58848/elife-58848-v2.pdf); SHA-256 and method verification are in [`audits/elife_pdf_verification_2026-09-15.md`](../audits/elife_pdf_verification_2026-09-15.md).
- DOI: [10.7554/eLife.58848](https://doi.org/10.7554/eLife.58848)
- Data DOI: [10.5061/dryad.xsj3tx9cm](https://doi.org/10.5061/dryad.xsj3tx9cm)
- Accessible mirror: [Zenodo 4147456](https://zenodo.org/records/4147456)
- Role: primary target.
- Key result: reach populations have substantially stronger rotational fits and lower tangling; LFADS improves reach decoding more than grasp decoding.
- Reproduction hook: jPCA/skew and unconstrained FVE, tangling, and decoding comparisons.
- Critical caveat: reach and grasp differ in more than task; several analyses use trial-averaged sequential pseudo-populations.
- Exact-PDF clarification: the central jPCA preprocessing uses a 25 ms Gaussian; the 20 ms Gaussian belongs to the separate decoding comparison.

### Churchland et al. 2012

- Paper: [Neural population dynamics during reaching](https://pmc.ncbi.nlm.nih.gov/articles/PMC3393826/)
- DOI: [10.1038/nature11129](https://doi.org/10.1038/nature11129)
- Role: foundational jPCA/rotational-dynamics result.
- Key use: defines the original dynamical-systems motivation and the visual/quantitative target that later comparisons inherit.

### Churchland Laboratory code note

- Source: [Code](https://churchland.zuckermaninstitute.columbia.edu/content/code)
- Role: method-author caveat.
- Key use: jPCA's cross-condition mean subtraction can make asymmetric rotations appear symmetric; hypothesis-driven regression is preferable when testing rotational symmetry itself.

### Elsayed and Cunningham 2017

- Paper: [Structure in neural population recordings: an expected byproduct of simpler phenomena?](https://pmc.ncbi.nlm.nih.gov/articles/PMC5577566/)
- DOI: [10.1038/nn.4617](https://doi.org/10.1038/nn.4617)
- Role: structure-preserving null models.
- Key use: motivates tensor maximum-entropy or equivalent surrogates rather than naive shuffles.

### Kalidindi et al. 2021

- Paper: [Rotational dynamics in motor cortex are consistent with a feedback controller](https://escholarship.org/uc/item/2jd8m8zw)
- DOI: [10.7554/eLife.67256](https://doi.org/10.7554/eLife.67256)
- Role: interpretation constraint.
- Key use: demonstrates that feedback control is compatible with rotational motor-cortical dynamics.

### Kalidindi and Crevecoeur 2026

- Paper: [Rotational dynamics emerge in feedback-controlled recurrent neural networks](https://www.sciencedirect.com/science/article/pii/S2211124726000690)
- DOI: [10.1016/j.celrep.2026.116991](https://doi.org/10.1016/j.celrep.2026.116991)
- Role: current interpretation constraint.
- Key use: further weakens any inference from rotations alone to autonomous neural generation.

### Kuzmina et al. 2024

- Paper: [Traveling waves and gyration in neural population activity](https://www.nature.com/articles/s41598-024-53907-2)
- Role: possible alternative geometry.
- Key use: motivates comparing planar rotation with gyration/traveling-wave summaries if Phase II expands.

## Finalist 2: spontaneous brainwide activity

### Stringer et al. 2019

- Paper: [Spontaneous behaviors drive multidimensional, brainwide activity](https://pmc.ncbi.nlm.nih.gov/articles/PMC6525101/)
- DOI: [10.1126/science.aav7893](https://doi.org/10.1126/science.aav7893)
- Two-photon data: [Janelia Figshare 6163622](https://janelia.figshare.com/articles/dataset/Recordings_of_ten_thousand_neurons_in_visual_cortex_during_spontaneous_behaviors/6163622)
- Electrophysiology data: [Janelia Figshare 7739750](https://janelia.figshare.com/articles/dataset/Eight-probe_Neuropixels_recordings_during_spontaneous_behaviors/7739750)
- Code: [MouseLand/stringer-pachitariu-et-al-2018a](https://github.com/MouseLand/stringer-pachitariu-et-al-2018a)
- Role: primary finalist source.
- Reproduction hook: SVCA spectrum and variance capture, reduced-rank behavior prediction, stimulus–behavior subspace overlap.
- Critical caveat: temporal autocorrelation, processed calcium and face features, and observational behavior coupling.

### Stringer et al. 2026

- Paper: [A critical initialization for biological neural networks](https://www.nature.com/articles/s41586-026-10528-1)
- Role: current statistical update.
- Key use: reports upward bias in original SVCA spectrum estimates and corrected exponents using SVCA2/faster measurements.
- Novelty implication: a new project must extend beyond rediscovering this correction.

## Finalist 3: Neural Latents Benchmark

### Pei et al. 2021

- Proceedings: [Neural Latents Benchmark '21](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/979d472a84804b9f647bc185a877a8b5-Paper-round2.pdf)
- arXiv: [2109.04463](https://arxiv.org/abs/2109.04463)
- Official datasets: [neurallatents.github.io/datasets.html](https://neurallatents.github.io/datasets.html)
- Official code: [neurallatents/nlb_tools](https://github.com/neurallatents/nlb_tools)
- Role: primary finalist source.
- Reproduction hook: co-smoothing and secondary metrics; published simple, state-space, transformer, and AutoLFADS baselines.
- Critical caveat: held-out prediction is not latent-state identifiability; standard rate inference is acausal.

### Hurwitz et al. 2024

- Paper: [An emerging view of neural geometry in motor cortex supports high-performance decoding](https://elifesciences.org/articles/89421)
- Role: benchmark interpretation.
- Key use: describes the NLB rate-estimation setting as fundamentally acausal and distinguishes it from causal decoding.

### Pandarinath et al. and AutoLFADS context

- Original LFADS: [Inferring single-trial neural population dynamics using sequential auto-encoders](https://doi.org/10.1038/s41592-018-0109-9)
- AutoLFADS framework: [A large-scale neural network training framework for generalized estimation of single-trial population dynamics](https://pmc.ncbi.nlm.nih.gov/articles/PMC9825111/)
- Role: deep latent-model context and compute/tuning caution.

## Close alternatives

### Michaels et al. 2025

- Paper: [Sensory expectations shape neural population dynamics in motor cortex](https://www.nature.com/articles/s41586-025-09690-9)
- Data: [Dryad DOI 10.5061/dryad.0vt4b8hbr](https://doi.org/10.5061/dryad.0vt4b8hbr)
- Role: near miss.
- Strength: modern mechanistic question, 49 public monkey sessions, representational and population-dynamics analyses.
- Exclusion reason: incomplete public analysis-code trail, request-only human data, and more difficult exact reproduction.

### Gallego et al. 2020

- Paper: [Long-term stability of cortical population dynamics underlying consistent behavior](https://pmc.ncbi.nlm.nih.gov/articles/PMC7007364/)
- Role: near miss.
- Exclusion reason: exact study data/code were described as available on reasonable request, failing the present public-access criterion.

### Musall et al. 2019

- Paper: [Single-trial neural dynamics are dominated by richly varied movements](https://pmc.ncbi.nlm.nih.gov/articles/PMC6763411/)
- Role: relevant alternative/background.
- Exclusion reason: overlaps the behavior–neural-activity question of Stringer while offering a less compact data/code package for this first project.

## Local evidence

- [Dataset access audit](../audits/dataset_access_2026-09-14.md)
- [Phase I report](../reports/phase1_reconnaissance.md)
- [Decision log](../DECISIONS.md)
