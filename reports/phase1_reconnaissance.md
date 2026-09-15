# Phase I research reconnaissance

**Evidence cutoff:** 14 September 2026
**Decision status:** recommendation only; no project has been approved and no Phase II work has begun.

## Executive decision

This reconnaissance recommends a project centered on a deceptively simple question: **how much of the reported difference between reaching and grasping population dynamics survives when the two data regimes are compared with harmonized preprocessing, explicit null models, and predictive input-augmented dynamics?** The core reproduction target is Suresh et al.'s comparison of rotational structure, linear-dynamics fit, and trajectory tangling in motor cortical activity during reaching and grasping.[^1] The associated dataset is public, documented, and independently retrievable through a no-account Zenodo record; its 21-file manifest totals 2.97 GB and includes the sequential and simultaneous recording sets used in the paper plus a 72.27 MB file of released LFADS products.[^2]

The recommendation is deliberately narrower than “explain grasp.” The source paper supports a robust phenomenological contrast, but task, effector, kinematics, timing, subject, recording mode, and condition geometry are partly entangled. Phase II should therefore test the **robustness and predictive sufficiency** of the contrast, not assert that one circuit is autonomous and the other is input-driven. A negative result would still be scientific: it would identify which analytic choices or dataset differences carry the published reach–grasp gap.

After applying the hard laptop and ₹5,000 constraints, the recommendation remains the same but the scope changes. The measured machine has an Intel i5-11300H, approximately 8 GB RAM, 205.8 GB free disk, and an NVIDIA MX450 with only 2 GB VRAM.[^12] The project will be CPU-first and session-wise. LFADS training and hyperparameter optimization are excluded; the released artifact may support a lightweight downstream check, but that check is secondary and will not be called an independent LFADS replication. Required paid compute/API expenditure is budgeted at ₹0, with an approval-only ₹2,000 all-in ceiling for optional acceleration.

The strongest alternative is a reanalysis of Stringer et al.'s brainwide spontaneous-activity data.[^3] It has an exceptional data-and-code ecosystem and a timely statistical opening: a 2026 follow-up showed that the original singular-value cross-validation (SVCA) spectrum estimates were upward biased and reported corrected exponents.[^4] It ranks second because its most obvious robustness question is already being actively resolved, and because calcium dynamics, behavior autocorrelation, and processed face features complicate causal interpretation.

The third finalist is a scientific-validity audit of the Neural Latents Benchmark '21 (NLB '21): reproduce the public benchmark after the release of test truth, then compare acausal smoothing with causal filtering and replace random trial splits with blocked session, condition, and temporal splits.[^5] This is the cleanest benchmarking project but has the lowest biological-inference ceiling. It can establish which latent methods generalize under harder validation; it cannot by itself identify the neural mechanism that generated the latent structure.

## Scope and selection method

The search targeted projects that could support the chain

> neural population dynamics → latent structure → dynamical/statistical test → defensible scientific conclusion

and imposed five hard constraints:

1. The central claim must be expressible as a falsifiable comparison, not merely a visualization.
2. Exact or near-exact public data must be accessible without private correspondence.
3. A direct reproduction target must be identifiable from a primary paper and its methods.
4. A meaningful extension must be feasible on a strong workstation or a single GPU, without making a large cluster a prerequisite.
5. Failure to confirm the headline result must remain publishable as a bounded scientific finding rather than collapse the project.
6. The core reproduction, robustness analysis, and extension must fit an 8 GB CPU-first laptop and require no paid service.

Candidate discovery began from influential latent-dynamics and population-recording papers, then followed primary papers to repositories, dataset records, and official code. Dataset accessibility was tested separately from the literature assessment. Metadata-only visibility did not count as access: at least one real payload route was exercised for every finalist, with byte counts and cryptographic hashes recorded in the companion audit.[^6] Full multi-gigabyte downloads were intentionally deferred because they would constitute the beginning of Phase II data acquisition.

The comparative scores later in this report are **analytical judgments**, not measurements. They are meant to expose tradeoffs, not create false precision.

## Landscape synthesis

Three recurring issues organize the relevant literature.

First, rotational latent trajectories are real descriptive features but are not mechanism-identifying. The original jPCA work showed striking rotational structure in motor cortex during reaching and argued that it was consistent with a dynamical-system view.[^7] Later work established two important qualifications: population structure itself can generate apparent rotations unless the null preserves appropriate covariances,[^8] and feedback-controlled networks can produce rotational population dynamics without an autonomous cortical oscillator.[^9] A 2026 recurrent-network study strengthens the second point by showing that rotations can emerge generically in feedback control systems.[^10] Thus, a serious reproduction should compare autonomous and input-augmented predictive models and should state explicitly that a fitted input term is not a causal perturbation.

Second, latent dimensionality and variance spectra depend on estimators and validation design. Stringer et al. used held-out neurons and time points to isolate reliable population dimensions and reported high-dimensional, power-law-like structure.[^3] The later SVCA2 analysis argues that noise leakage biased the original spectrum upward, changing estimated exponents while preserving high-dimensional reliable activity.[^4] This is not a minor numerical correction; it shows that the apparent geometry of a population can depend on how signal and noise are separated.

Third, predictive benchmarks and scientific explanation are different objectives. NLB '21 standardized held-out-neuron prediction, behavior decoding, PSTH reconstruction, and forward prediction and showed strong performance from deep latent models.[^5] Those results are valuable, but benchmark performance answers “which estimator predicts this held-out target under this split?” It does not automatically answer whether the recovered latent variables are unique, causal, or mechanistically correct. This distinction is especially important because the benchmark's central rate-estimation setting is acausal: an estimator may use an entire trial to infer activity at a particular time.[^11]

Together, these literatures favor a project that combines a recognizable biological result with adversarial statistical controls. The reach–grasp comparison offers the best balance.

## Finalist 1 — Are grasp dynamics less autonomous than reach dynamics?

### Central question

When reach and grasp population activity are analyzed under a common pipeline, do they still differ in rotational predictability, trajectory tangling, and the benefit obtained from a latent dynamical model? If so, is an input-augmented linear state-space model relatively more predictive for grasp than for reach?

This wording separates three claims that are too easily collapsed:

- a **descriptive claim** about latent geometry;
- a **predictive claim** about autonomous versus input-augmented state evolution; and
- a **mechanistic claim** about biological inputs or circuit organization.

The proposed project can address the first two. The public recordings alone cannot establish the third.

### Primary paper and exact reproduction target

Suresh et al. compared motor-cortical population activity during reach and grasp.[^1] Their principal analyses include:

- jPCA and linear dynamical fits after alignment, 100 Hz resampling, Gaussian smoothing, soft normalization, cross-condition mean subtraction, and reduction to ten principal components;
- fraction of variance explained (FVE) by an unconstrained linear fit and by a skew-symmetric rotational fit;
- trajectory tangling, intended to measure whether nearby neural states have dissimilar derivatives; and
- decoding from Gaussian-smoothed rates versus LFADS-inferred rates for simultaneous recordings; the released LFADS product permits downstream checking but not independent verification of training.

The core direct reproduction target is a figure-level reconstruction of the reach–grasp difference in skew-symmetric and unconstrained FVE and the tangling comparison. The paper reports substantially stronger rotational fits in reach than grasp, with very small between-condition p-values.[^1] Gaussian-smoothed decoding will be reproduced from raw data. If the released LFADS file exposes the required trial-aligned rates/factors, the reported direction and approximate magnitude of the LFADS decoding advantage will be re-evaluated as a secondary artifact-based check. Reproduction acceptance criteria should be frozen before the full download: same qualitative ordering, compatible confidence intervals or test statistics, and documented explanations for any numerical discrepancy.

The study recorded 35 objects with roughly ten repetitions per object. The sequential grasp populations contain six sessions in one monkey and nine in another, while separate simultaneous datasets support decoding. The reach comparison comes from separate monkeys and single-session simultaneous populations.[^1] Those details are scientifically central because some analyses use trial-averaged pseudo-populations assembled across sessions, whereas single-trial decoding requires simultaneous activity.

### Dataset and access path

The authoritative data citation is Dryad DOI **10.5061/dryad.xsj3tx9cm**, version 2.[^2] A public Zenodo record, **4147456**, mirrors the deposited file set and provides a stable no-account programmatic path. Its manifest contains 21 files totaling **2,966,572,803 bytes**:

- `Dataset1` and `Dataset2`: six and nine sequential grasp sessions;
- `Dataset3` and `Dataset4`: simultaneous grasp recordings;
- `Dataset5` and `Dataset6`: simultaneous reach recordings;
- `lfads_data.mat`: precomputed latent-model output; and
- `ReadMe.md`: field descriptions and MATLAB loading examples.

The access audit verified the complete metadata manifest and retrieved the actual README payload. Its SHA-256 hash was `a893d57702a6bd21178ec2d7a04823648962b0160ff3d00c9bb873feb340b0e0`, while the returned bytes also matched the repository's listed MD5 checksum.[^6] Dryad's current API asks automated payload clients for a bearer token, so the Zenodo route should be recorded as the reproducible default; the Dryad DOI remains the authoritative scholarly citation.

### Laptop resource classification

The archive lists individual experimental files between approximately 41 and 183 MB and `lfads_data.mat` at 72.27 MB.[^2] Compressed MATLAB arrays may expand in memory, so these sizes do not justify loading the entire deposit at once. The loader must inspect file format, read one session at a time, retain only required variables, use float32 for derived data when numerically safe, and log peak memory.

| Resource class | Proposed work | Laptop assessment |
|---|---|---|
| Comfortable locally | Download/checksum; session-wise preprocessing; PCA and jPCA projections; cross-validated skew/unconstrained FVE; Gaussian decoding; compact plots and tables | Small linear algebra after per-session reduction; target <4 GB working memory |
| Comfortable locally, conditional on artifact schema | Neural-reconstruction and Kalman-decoding calculations from the released 72.27 MB LFADS products | CPU-only downstream calculation; not LFADS training replication |
| Feasible but inconvenient | Full bounded robustness design; hierarchical bootstrap; batched tangling and structure-preserving surrogate/null runs | Several hours to overnight; checkpoint and stream results; keep peak memory <6 GB |
| Substantial GPU/cloud compute | Training the original 30-factor, two-controller LFADS models; reproducing the cited hyperparameter optimization; multi-seed deep-model sweeps | Excluded: 2 GB VRAM is inadequate for a credible reproduction workflow and CPU training is a poor use of the project budget |
| Reasonably omitted or replaced | LFADS retraining and large nonlinear neural models | Replace with transparent Gaussian/PCA/factor-analysis baselines, regularized linear state-space models, and one cheap nonlinear predictive control |

This classification preserves the core scientific question. It gives up the narrower claim of independently reproducing the paper's deep-model training result.

### Proposed methods

The project should proceed in four layers.

**Layer 1: exact-enough CPU reproduction.** Implement the published preprocessing and reconstruct the FVE, tangling, and Gaussian-decoding comparisons with paper-matched alignment windows, smoothing, normalization, dimensionality, condition averaging, and cross-validation. Preserve separate results for sequential pseudo-populations and simultaneous populations. Inspect the supplied LFADS artifact only after the raw-data pipeline works; use it for downstream verification if sufficient, and never train or tune LFADS.

For latent state matrix \(X\) and its numerical derivative \(\dot X\), reproduce the unconstrained fit

\[
\dot X = MX
\]

and the skew-symmetric restriction \(M=-M^\top\), reporting

\[
\mathrm{FVE}=1-\frac{\lVert \dot X-MX\rVert_F^2}{\lVert \dot X-\overline{\dot X}\rVert_F^2}.
\]

Report uncertainty across sessions, animals, and resamples rather than treating time points as independent observations.

**Layer 2: harmonized, bounded robustness design.** Apply the same preprocessing choices to both task families wherever the data allow. Vary alignment event, epoch, smoothing width, latent dimensionality, neuron-count matching, condition subsampling, clustering of similar trajectories, and trial averaging. Use a preregistered set of scientifically informative contrasts rather than their full Cartesian product. This layer asks whether the headline effect is stable or carried by one reasonable choice.

**Layer 3: structure-preserving nulls.** Use tensor maximum-entropy or closely related surrogates that preserve relevant neuron, time, and condition covariances while disrupting the specific dynamical relation being tested.[^8] A rotation score is compelling only relative to a null that can also generate rotations from static covariance geometry. Include shuffled-condition and phase-randomized checks as diagnostics, but do not treat simplistic shuffles as the main null. Generate surrogates in batches, stop when interval precision reaches a preregistered tolerance, and persist sufficient statistics rather than all surrogate arrays.

**Layer 4: predictive model comparison.** In nested, blocked cross-validation, compare an autonomous model

\[
x_{t+1}=Ax_t+\epsilon_t
\]

with an input-augmented model

\[
x_{t+1}=Ax_t+Bu_t+\epsilon_t.
\]

Candidate \(u_t\) variables include released kinematics, object/condition labels, and event-related basis functions. Compare out-of-sample log likelihood or prediction error, not in-sample FVE alone. The inputs are **predictive regressors**, not demonstrated neural causes; their coefficients should not be interpreted as synaptic drive.

A single cheap nonlinear control—regularized polynomial features or kernel ridge prediction on the low-dimensional state—may test whether modest nonlinearity changes the conclusion. It will use the same blocked outer folds and a small fixed hyperparameter grid. Deep recurrent models are not needed for this extension.

The primary inferential unit should be the session or animal. Use hierarchical bootstrap intervals or a mixed-effects model with transparent small-sample cautions. Report effect distributions, not only aggregate p-values.

### Compute and software feasibility

The full deposit is 2.97 GB and the largest listed individual file is about 183 MB.[^2] On the actual 8 GB machine, the work is feasible only with session-wise loading and compact derived representations. Raw data, a free Python environment, caches, temporary copies, and results should fit in a 20–25 GB project allowance, comfortably below the observed 205.8 GB free space. The operational memory targets are <4 GB normally and <6 GB at peak. Bounded null and bootstrap runs may take several hours to overnight but are checkpointable and scientifically complete on CPU.

The data are MATLAB-centric, but a maintained open-source Python stack can implement the published mathematics with transparent loaders and numerical tests. Python is not currently installed on the default path, so free environment bootstrapping is a Phase II prerequisite.[^12] The MX450's 2 GB VRAM is not treated as a training resource. LFADS retraining and the paper's hyperparameter-tuning workflow are excluded rather than postponed.

Required paid compute/API expenditure is ₹0. A separate optional-acceleration contingency is capped at ₹2,000 all-in and cannot be used without approval; success criteria may not refer to it.

### Prerequisites

- Approve the scientific scope and interpretation standard.
- Record a frozen raw-data manifest and checksum it after download.
- Establish a reproducible Python or MATLAB environment.
- Enforce the 20–25 GB disk allowance and <4 GB normal/<6 GB peak memory targets with measurement, not assumption.
- Define figure-level acceptance tolerances before inspecting results.
- Decide which kinematic covariates are genuinely comparable between reach and grasp.

### Extensions

If the central effect survives the harmonized design, a strong extension is to determine whether the difference is localized to particular temporal epochs or condition manifolds. A second extension would compare regularized linear dynamics with a low-cost polynomial or kernel predictor, using nested validation to prevent extra flexibility from guaranteeing a win. A third would examine whether gyration summaries offer a better description than planar rotation in either task.[^13]

If the effect weakens, the project should quantify which axis—population construction, alignment, smoothing, dimensionality, neuron count, or condition geometry—accounts for the change. That result would directly improve how cross-task population-dynamics comparisons are designed.

### Principal risks and failure modes

The largest risk is **non-identifiability caused by cross-study confounds**. Reach and grasp differ along many axes that cannot be fully matched post hoc. Even a perfectly reproduced contrast may therefore remain agnostic about whether the driver is effector, task complexity, sensory feedback, training history, subject, or measurement regime.

Other risks are:

- pseudo-population averaging can inflate apparently smooth low-dimensional trajectories and precludes some single-trial claims;
- numerical differentiation, smoothing, and condition-mean subtraction can materially alter rotation and tangling estimates;
- jPCA's cross-condition mean subtraction can make asymmetric rotations look more symmetric, a caveat noted by the original method's authors, who recommend related hypothesis-driven regression when symmetry matters;[^14]
- a better input-augmented predictive model does not identify the biological input source;
- the number of animals is small, so neuron-level resampling would overstate generalization; and
- interpreting the released LFADS artifact as an independent replication would overstate the evidence; training and hyperparameter search are explicitly out of scope.

This project would fail scientifically if it merely regenerates attractive planes and repeats “grasp is more input-driven.” It succeeds only if it quantifies robustness and sharply limits the inference.

### Feasibility and substantive result

Feasibility remains high under the measured laptop constraints because data access is concrete, individual files are modest, and the core computations reduce to small CPU-based matrices after session-wise preprocessing. The project no longer depends on any nonlinear latent estimate. A substantive result is available in either direction:

- **robust effect:** the reach–grasp gap survives harmonization and structure-preserving nulls, with input terms adding relatively more out-of-sample predictive value for grasp; or
- **fragile effect:** the gap depends on population construction or analytic choices, defining the conditions under which the original interpretation is warranted.

The result must remain a statement about this dataset family and these predictive models, not a universal taxonomy of reach and grasp circuits.

## Finalist 2 — How high-dimensional is reliable spontaneous cortical activity after modern bias correction?

### Central question

In the original Stringer et al. recordings, how stable are estimates of reliable neural dimensionality, power-law spectra, and behavior-predictive subspaces under bias-corrected SVCA, blocked temporal validation, alternative time bins, and modality comparison?

### Primary paper and exact reproduction target

Stringer et al. imaged large visual-cortical populations during spontaneous behavior and combined these data with face video, pupil measures, running, and multi-probe electrophysiology.[^3] Across nine two-photon sessions from six mice, they reported approximately 11,262 ± 2,282 excitatory neurons per recording. Using SVCA—splitting neurons and time points to estimate reliable shared variance—they found reliable structure across hundreds of dimensions, a spectrum close to a power law with an exponent near 1.14, and substantial predictability from behavioral variables. The first 128 dimensions captured most of the reliable variance, while a compact set of face-movement features predicted a large fraction of explainable activity.[^3]

The direct target is to reproduce the published SVCA spectrum, variance-capture curve, reduced-rank behavioral prediction, and stimulus–behavior subspace overlap on at least one named two-photon session, then scale across sessions. The electrophysiology target is the corresponding high-dimensional spontaneous-activity analysis on the released eight-probe recordings.

A 2026 primary follow-up introduced SVCA2 and concluded that the earlier SVCA spectrum estimates were upward biased by residual noise leakage. With corrected analysis and faster indicators/new data, it reported exponents roughly 0.7–0.85 rather than the original value.[^4] The proposed project would treat that paper as a constraint and reproduction target, not claim the bias as a new discovery.

### Dataset and access path

The Janelia Figshare two-photon collection is version 6, contains 23 files, and totals **12,665,834,349 bytes**.[^15] The eight-probe Neuropixels collection is version 4, contains five files, and totals **2,118,108,850 bytes**.[^16] Both are marked CC BY-NC 4.0. The official MATLAB repository provides loaders and the original SVCA analysis.[^17]

The access audit verified both Figshare manifests, observed valid redirects from large-file endpoints to signed object-storage URLs, and retrieved actual small payloads: `dbspont.mat` (861 bytes, SHA-256 `77a00dbbb4883fd64a4b29d484352336dbdd4ff34fdd02d5309d79642ce54243`) and `ephysLoad.m` (4,724 bytes, SHA-256 `fc908df232f091ffa881cea920b17f49b3411559a996f917e8b081392b2128da`).[^6]

### Proposed methods

First reproduce the original MATLAB pipeline and paper figures on a small session subset. Then implement or verify SVCA2, ensuring that signal/noise separation and cross-validation exactly follow the corrected estimator.[^4] The core robustness grid should vary:

- random versus contiguous held-out time blocks;
- block lengths chosen relative to calcium autocorrelation;
- temporal bin size and smoothing kernel;
- numbers of held-out neurons and singular components;
- spectrum-fitting range and estimator;
- inclusion/exclusion of arousal and face-motion summaries; and
- calcium versus electrophysiology.

Behavior prediction should use nested, blocked temporal cross-validation. Hyperparameters, including reduced rank, must be selected within the training fold. Report both total neural variance and estimated reliable variance explained; changing the denominator can otherwise create an apparent disagreement.

After regressing behavior, estimate residual latent dynamics with a linear or switching state-space model. The purpose is not to “remove behavior,” which is impossible from observational correlates, but to ask whether reliable residual structure and timescales persist after out-of-sample behavioral prediction. Lagged models may compare whether movements precede or follow neural predictors, but observational lag does not establish causal direction.

### Compute and software feasibility

The two modalities together require roughly 14.8 GB of raw storage before caches and outputs. Individual dense matrices can be memory-intensive, so a practical plan should assume 32–64 GB RAM, memory-mapped arrays or chunked reads, and randomized/incremental SVD. A GPU is optional. The official code is MATLAB; a Python reimplementation adds validation burden but could improve accessibility.

### Prerequisites

- Confirm the licensing implications of CC BY-NC for intended dissemination.
- Reproduce one small session before downloading the whole two-photon collection.
- Fix the temporal blocking rule before fitting behavior models.
- Obtain the exact SVCA2 implementation or reconstruct it directly from the 2026 methods.
- Track raw fluorescence/deconvolved activity availability; processed calcium is not equivalent to raw imaging.

### Extensions

A valuable extension would compare whether the corrected spectrum is consistent across calcium and electrophysiology after matching time scale and unit count. Another would assess stability across animals with hierarchical uncertainty. A third would test whether behavioral subspaces remain distinct from stimulus subspaces under estimator and split changes.

### Principal risks and failure modes

The strongest novelty risk is that the 2026 paper has already corrected the most conspicuous statistical problem.[^4] A reanalysis must therefore contribute a more complete split-sensitivity and cross-modality account, not merely confirm the new exponent.

Scientific interpretation is also difficult. Calcium indicators and deconvolution filter fast dynamics; face-motion features are themselves processed low-dimensional summaries; and neural and behavioral time series share strong autocorrelation. Random temporal folds can leak local state across train and test. Behavior prediction remains correlational, and “behavioral variance” is not a unique causal component. Finally, fitting power laws over a subjective spectral range can make a continuous spectrum look more definitive than it is.

### Feasibility and substantive result

Access and code availability are excellent, but memory and estimator replication are more demanding than finalist 1. A substantive result would be a cross-validated, cross-modal estimate of how much reliable high-dimensional structure survives corrected SVCA and temporal blocking, with uncertainty across animals. A result that substantially reduces behavioral predictability or changes the spectral range would be important; a robust result would strengthen the original high-dimensional account.

## Finalist 3 — Do neural latent-method rankings survive scientifically harder validation?

### Central question

When NLB '21 methods are evaluated with public test truth, causal filtering constraints, blocked generalization splits, uncertainty across seeds, and sample-size controls, do the reported rankings and scientific conclusions survive?

### Primary paper and exact reproduction target

NLB '21 assembled four canonical sensorimotor and cognitive datasets and standardized data preparation, evaluation, and leaderboard metrics.[^5] Its tasks include co-smoothing held-out neurons, behavior decoding, PSTH reconstruction, and forward prediction. On MC_Maze, the paper reports co-smoothing scores of 0.211 for smoothing, 0.187 for GPFA, 0.219 for SLDS, 0.329 for the Neural Data Transformer, and 0.346 for AutoLFADS, with deep models performing strongly across datasets.[^5]

The direct target is to reproduce the paper's baseline ordering and key metric values using the now-public test evaluation data. The official repository notes that test truth was made public in January 2026 after the EvalAI phase closed.[^18] Reproduction should cover at least one simple smoother, GPFA or a comparable linear latent model, and one released deep-model output before any new training.

### Dataset and access path

The official NLB dataset page maps the benchmark to seven DANDI dandisets.[^19] Their currently published versions and total sizes, verified through DANDI's API, are:

| Dandiset | Benchmark role | Published version | Bytes | Assets |
|---|---|---:|---:|---:|
| 000127 | Area2_Bump | 0.220113.0359 | 1,823,368,810 | 2 |
| 000128 | MC_Maze | 0.220113.0400 | 694,004,935 | 2 |
| 000129 | MC_RTT | 0.241017.1444 | 50,965,512 | 2 |
| 000130 | DMFC_RSG | 0.241017.1448 | 15,673,496 | 2 |
| 000138 | MC_Maze_L | 0.220113.0407 | 149,392,888 | 2 |
| 000139 | MC_Maze_M | 0.220113.0408 | 77,300,692 | 2 |
| 000140 | MC_Maze_S | 0.220113.0408 | 29,896,840 | 2 |

The combined published payload is about **2.84 GB**, and every queried version reported a valid status. The audit retrieved the MC_Maze test NWB asset (3,392,688 bytes; SHA-256 `ad802feb85beb41660550ee9820ad42e9e591dd61c10d401d1cf2eab3ab5de10`). It also verified that the official repository's Git LFS pointer for `eval_data_test.h5` resolves anonymously to a signed 105,927,616-byte object; the declared SHA-256 object identifier is `f2f434d30193251b58e6a693381fdd185c8fbc0e47d38f8810e65295bc42c865`.[^6]

The collection spans M1/PMd center-out maze reaching, M1 random-target tracking, somatosensory Area 2 perturbation responses, and dorsomedial frontal timing activity.[^19]

### Proposed methods

Build a metric-locked reproduction harness around the official loaders and evaluation code. Validate binning, masks, trial alignment, bits-per-spike computation, behavior decoding, PSTH \(R^2\), and forward-prediction horizons with hand-checkable synthetic cases. Then reproduce published baselines with multiple seeds and confidence intervals.

The extension has four axes:

1. **Causal versus acausal inference.** Compare whole-trial smoothing with filtering that can use only present and past spikes. Label these as different scientific questions, not directly interchangeable scores.
2. **Harder splits.** Add held-out conditions, contiguous trial blocks, session blocks where available, and out-of-distribution behavior regions. Keep the official split for comparability but do not let it be the only result.
3. **Data scaling.** Use MC_Maze large, medium, and small subsets to estimate sample-efficiency curves with identical tuning budgets.
4. **Model-selection accounting.** Report seed variance, hyperparameter search budget, training compute, and uncertainty in rank. Include simple strong baselines so architecture complexity is not conflated with careful tuning.

### Compute and software feasibility

The data footprint is modest, but deep-model reproduction is not. Simple smoothing, GPFA-like models, SLDS variants, and metric validation are workstation-feasible. AutoLFADS and transformer retraining can require a capable GPU and multiply quickly across seeds and search settings. The original environment targets an older Python stack, so dependency modernization and bit-for-bit metric tests are prerequisites.[^18]

A staged project could remain bounded by using released predictions or checkpoints for direct reproduction, then training only a small set of representative models. Compute parity should be reported rather than assumed.

### Prerequisites

- Pin exact DANDI versions and hash the public evaluation file.
- Validate the official metric implementation against synthetic examples.
- Separate reproduction scores from newly defined blocked or causal scores.
- Decide a fixed training-budget policy before model comparison.
- Establish a compatible environment for NWB, the official tools, and selected baselines.

### Extensions

Beyond split robustness, a useful scientific extension would test whether methods that win co-smoothing also recover stable condition geometry or behaviorally relevant subspaces. Another would quantify whether rankings change with trial count. A third would test calibration and posterior uncertainty rather than point prediction alone.

### Principal risks and failure modes

The core risk is **construct validity**. Co-smoothing is a useful predictive task, but a high score does not prove recovery of the true latent state. Trial templates and condition regularity can support prediction without a correct dynamical mechanism. Because the standard benchmark permits acausal inference, it may also reward estimators unsuitable for online decoding or causal dynamical claims.[^11]

The benchmark is mature and crowded, reducing novelty. Deep methods introduce compute and tuning inequities, while public test truth creates a risk of implicit test-set adaptation. Changing the split or causal constraint also creates a new benchmark, so claims must remain distinct from the official leaderboard. Finally, datasets from different tasks cannot be collapsed into a single biological generalization merely because they share a metric.

### Feasibility and substantive result

Data access is excellent and the reproduction interface is unusually clear. The substantive result would be a ranking-stability map: which methods win under official acausal co-smoothing, which generalize to causal or blocked settings, and how those answers depend on data volume and compute budget. This would improve evaluation practice, though it offers less direct biological explanation than the other finalists.

## Comparison

Scores use a 1–5 scale, where 5 is strongest. They are judgments based on the evidence above.

| Criterion | Reach–grasp | Spontaneous cortex | NLB validity audit |
|---|---:|---:|---:|
| Importance of scientific question | 5 | 5 | 3 |
| Clarity of direct reproduction target | 4 | 4 | 5 |
| Verified data accessibility | 5 | 5 | 5 |
| Actual 8 GB laptop feasibility | 5 | 2 | 2 |
| Value of robustness analysis | 5 | 5 | 5 |
| Extension headroom | 4 | 4 | 4 |
| Biological-inference ceiling | 3 | 3 | 2 |
| **Total / 35** | **31** | **28** | **26** |

Under generic workstation assumptions, the first two candidates were nearly tied. The measured 8 GB laptop separates them more clearly. The reach–grasp project has individual files below about 183 MB, small post-PCA state spaces, a bounded contrast, and a useful null-result pathway. The spontaneous-cortex project has richer populations and modalities, but its roughly 14.8 GB raw footprint, dense decompositions, and recommended 32–64 GB working memory make it a poor fit without substantial out-of-core engineering; its headline estimator problem also now has a 2026 answer.

NLB has the best formal reproducibility interface, but a representative reproduction of its deep-model ranking creates GPU and tuning pressure. Restricting it to simple CPU baselines would change the central benchmark question. It ranks third because it is less compatible with the hard hardware envelope and because success would primarily refine model evaluation rather than explain a neural dynamical phenomenon.

## Adversarial reconsideration

The recommendation was reconsidered under the strongest case against it.

### Case against finalist 1

The central reach–grasp comparison may be fundamentally underdetermined. Separate animals perform different tasks with different effectors and behavioral geometry; sequential grasp recordings are pooled across sessions; simultaneous reach and grasp recordings do not form a factorial within-animal design. A sophisticated reanalysis cannot manufacture the missing experiment. Moreover, the paper already reports many robustness controls, so a new smoothing-and-dimensionality sweep could become incremental. Finally, adding kinematics to a state-space model can improve prediction simply because kinematics correlate with neural state; it does not reveal a hidden biological input.

These objections are decisive against an ambitious mechanistic title such as “grasp cortex is input-driven.” They are not decisive against the proposed robustness question. The comparison is worth doing precisely because the original phenomenology is influential and the inferential boundary is easy to overstep. The project must preregister language and treat residual confounding as its principal limitation.

### Could finalist 2 be better?

Yes, if the priority is large-scale statistical geometry rather than a bounded motor-control contrast. Stringer's dataset has more neurons, multiple modalities, and unusually complete code. It could become the better project if preliminary reproduction shows a large disagreement between original SVCA, SVCA2, and blocked validation on the legacy sessions. At present, however, the 2026 correction raises the burden of novelty: a project must go beyond rediscovering known bias.

### Could finalist 3 be better?

Yes, if the priority is tooling, reusable infrastructure, or machine-learning evaluation. It is the lowest-risk engineering project and could yield a durable open benchmark harness. It is less suitable as the lead scientific project because benchmark rank is several inferential steps removed from the mechanism of neural population dynamics.

### What evidence would reverse the recommendation?

Before committing significant compute, any of the following should trigger reconsideration:

- the released Suresh files cannot reproduce the named trials, alignments, or paper panels from their documentation;
- the effect disappears under the paper's own exact settings before any new controls;
- kinematic variables are too incompatible across reach and grasp to define a defensible common predictive comparison;
- a recent study is found that has already performed the full harmonized/null-model analysis proposed here; or
- the Stringer legacy-data SVCA2 results reveal an unaddressed, larger cross-modal discrepancy with a clearer novel hypothesis.

The recommended first Phase II milestone is designed to make these reversal conditions cheap to detect.

## Close alternatives and exclusions

Michaels et al.'s 2025 Nature study of sensory expectations during movement is scientifically compelling and has a 1.69 GB Dryad deposit containing 49 monkey sessions.[^20] It was not advanced because the public release does not link a complete analysis implementation, human data require a request, and automated Dryad payload access currently has more friction than the verified finalist routes. Its model comparison also relies on imputation for missing conditions and multiple representational analyses, making exact reproduction a larger forensic effort.

Gallego et al.'s long-term stability study poses an excellent latent-manifold question, but its exact data and code were described as available on reasonable request rather than supplied through a verified public repository.[^21] That fails the present access criterion.

Churchland et al.'s original rotational-dynamics study remains foundational,[^7] but reproducing jPCA alone is too narrow for this project. Musall et al.'s cortex-wide behavior work is closely related to the Stringer candidate and would broaden rather than sharpen the initial scope.[^22]

## Recommendation and exact Phase II boundary

**Recommend finalist 1 provisionally under a revised CPU-only scope:** reproduce and stress-test the reach–grasp dynamical contrast in Suresh et al., then compare autonomous and input-augmented predictive state-space models under blocked validation. The recommendation does not depend on LFADS training or paid compute.

If approved, Phase II should contain exactly this first milestone:

1. freeze figure-level acceptance criteria, interpretation rules, a bounded confound design, and the resource limits;
2. download and checksum the 2.97 GB release into the ignored raw-data directory;
3. create a free CPU-first pinned environment, machine-readable dataset manifest, and resource/cost logger;
4. validate one-session-at-a-time loading and reproduce published preprocessing plus the main FVE, tangling, and Gaussian-decoding comparisons on one reach and one grasp subset;
5. inspect `lfads_data.mat` and, only if sufficient, run the downstream reconstruction/decoding check as secondary artifact-based verification;
6. expand to the full released datasets only after the smoke test passes; and
7. produce a discrepancy and resource-use go/no-go memo before running the bounded null-model and input-augmented analyses.

This boundary excludes LFADS training/retraining, deep-model hyperparameter searches, full Cartesian robustness grids, manuscript claims, and mechanism language for the entire project under the current constraints. The proposed scientific result must remain achievable with ₹0 paid compute; optional acceleration is approval-only and capped at ₹2,000 all-in.

## Limitations of this reconnaissance

Access verification sampled real payloads but did not download every multi-gigabyte object. API behavior and signed object URLs may change. Paper methods were inspected closely enough to design reproduction targets, but only actual code execution can expose undocumented preprocessing. The scorecard cannot eliminate value judgments, and the literature search may miss a very recent preprint or unpublished negative result. Finally, all three finalists rely primarily on observational recordings; even strong predictive comparisons must not be presented as causal perturbation evidence.

## Sources

[^1]: Suresh AK, Goodman JM, Okorokova EV, et al. “Neural population dynamics in motor cortex are different for reach and grasp.” *eLife* 9:e58848 (2020). [Paper](https://elifesciences.org/articles/58848). DOI: [10.7554/eLife.58848](https://doi.org/10.7554/eLife.58848).
[^2]: Suresh AK, Goodman JM, Okorokova EV, et al. “Data from: Neural population dynamics in motor cortex are different for reach and grasp.” Dryad, version 2. [Authoritative record](https://doi.org/10.5061/dryad.xsj3tx9cm). Public mirror: [Zenodo record 4147456](https://zenodo.org/records/4147456).
[^3]: Stringer C, Pachitariu M, Steinmetz N, et al. “Spontaneous behaviors drive multidimensional, brainwide activity.” *Science* 364:eaav7893 (2019). [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC6525101/). DOI: [10.1126/science.aav7893](https://doi.org/10.1126/science.aav7893).
[^4]: Stringer C, et al. “A critical initialization for biological neural networks.” *Nature* (2026). [Article](https://www.nature.com/articles/s41586-026-10528-1). Used here for its reanalysis of SVCA bias and corrected population spectra.
[^5]: Pei F, Ye J, Zoltowski D, et al. “Neural Latents Benchmark '21: Evaluating latent variable models of neural population activity.” *NeurIPS Datasets and Benchmarks* (2021). [Proceedings PDF](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/979d472a84804b9f647bc185a877a8b5-Paper-round2.pdf). [arXiv](https://arxiv.org/abs/2109.04463).
[^6]: Project access audit, 14 September 2026. [Local audit](../audits/dataset_access_2026-09-14.md).
[^7]: Churchland MM, Cunningham JP, Kaufman MT, et al. “Neural population dynamics during reaching.” *Nature* 487:51–56 (2012). [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC3393826/). DOI: [10.1038/nature11129](https://doi.org/10.1038/nature11129).
[^8]: Elsayed GF, Cunningham JP. “Structure in neural population recordings: an expected byproduct of simpler phenomena?” *Nature Neuroscience* 20:1310–1318 (2017). [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC5577566/). DOI: [10.1038/nn.4617](https://doi.org/10.1038/nn.4617).
[^9]: Kalidindi HT, Cross KP, Lillicrap TP, Omrani M, Scott SH. “Rotational dynamics in motor cortex are consistent with a feedback controller.” *eLife* 10:e67256 (2021). [Article](https://escholarship.org/uc/item/2jd8m8zw). DOI: [10.7554/eLife.67256](https://doi.org/10.7554/eLife.67256).
[^10]: Kalidindi HT, Crevecoeur F. “Rotational dynamics emerge in feedback-controlled recurrent neural networks.” *Cell Reports* (2026). [Article](https://www.sciencedirect.com/science/article/pii/S2211124726000690). DOI: [10.1016/j.celrep.2026.116991](https://doi.org/10.1016/j.celrep.2026.116991).
[^11]: Hurwitz C, et al. “An emerging view of neural geometry in motor cortex supports high-performance decoding.” *eLife* 13:e89421 (2024). [Article](https://elifesciences.org/articles/89421). Its methods discussion distinguishes the benchmark's acausal rate-estimation objective from causal decoding.
[^12]: Project environment and resource audit, 14 September 2026. [Local note](../environment/README.md).
[^13]: Kuzmina A, et al. “Traveling waves and gyration in neural population activity.” *Scientific Reports* 14 (2024). [Article](https://www.nature.com/articles/s41598-024-53907-2).
[^14]: Churchland Laboratory. “Code.” [Laboratory methods/code page](https://churchland.zuckermaninstitute.columbia.edu/content/code). Consulted for the authors' jPCA symmetry caveat and hypothesis-driven regression guidance.
[^15]: Stringer C, Pachitariu M, et al. “Recordings of ten thousand neurons in visual cortex during spontaneous behaviors.” Janelia Figshare, version 6. [Dataset](https://janelia.figshare.com/articles/dataset/Recordings_of_ten_thousand_neurons_in_visual_cortex_during_spontaneous_behaviors/6163622).
[^16]: Stringer C, Pachitariu M, et al. “Eight-probe Neuropixels recordings during spontaneous behaviors.” Janelia Figshare, version 4. [Dataset](https://janelia.figshare.com/articles/dataset/Eight-probe_Neuropixels_recordings_during_spontaneous_behaviors/7739750).
[^17]: MouseLand. `stringer-pachitariu-et-al-2018a`. [Official analysis repository](https://github.com/MouseLand/stringer-pachitariu-et-al-2018a).
[^18]: Neural Latents Benchmark. `nlb_tools`. [Official repository](https://github.com/neurallatents/nlb_tools). Consulted for loading/evaluation code and the January 2026 public-test-truth notice.
[^19]: Neural Latents Benchmark. “Datasets.” [Official dataset index](https://neurallatents.github.io/datasets.html). Dataset versions and sizes were checked against the [DANDI Archive](https://dandiarchive.org/).
[^20]: Michaels JA, et al. “Sensory expectations shape neural population dynamics in motor cortex.” *Nature* (2025). [Article](https://www.nature.com/articles/s41586-025-09690-9). Data: [Dryad DOI 10.5061/dryad.0vt4b8hbr](https://doi.org/10.5061/dryad.0vt4b8hbr).
[^21]: Gallego JA, Perich MG, Naufel SN, Ethier C, Solla SA, Miller LE. “Long-term stability of cortical population dynamics underlying consistent behavior.” *Nature Neuroscience* 23:260–270 (2020). [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC7007364/).
[^22]: Musall S, Kaufman MT, Juavinett AL, Gluf S, Churchland AK. “Single-trial neural dynamics are dominated by richly varied movements.” *Nature Neuroscience* 22:1677–1686 (2019). [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC6763411/).
