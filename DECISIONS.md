# Decision Log

## D-001 — Phase I finalist set

- **Date:** 2026-09-14
- **Status:** Accepted for reconnaissance; does not select a Phase II project.
- **Decision:** Advance three candidates to detailed comparison: (1) reach versus grasp dynamical regimes, (2) behavior-linked high-dimensional spontaneous activity, and (3) robustness of Neural Latents Benchmark conclusions.
- **Rationale:** Together they span a sharp systems-neuroscience comparison, a large-scale brain/behavior confounding problem, and a methodological benchmark. Each has an exact published target, public archived data, substantive mathematics/statistics, and a credible extension path.
- **Alternatives considered:** Long-term manifold stability, sensory-expectation geometry, Musall et al. movement-confound analysis, and a standalone Churchland jPCA reproduction.
- **Why not selected as finalists:**
  - The exact Gallego et al. long-term stability data and code are request-only in the primary paper.
  - The 2025 sensory-expectation macaque data are public and scientifically compelling, but the full analysis code is not linked, the human arm of the study is request-only, and automated Dryad payload downloads currently require an API token. Retain as a high-priority future option.
  - Musall et al. overlaps scientifically with the better-documented Stringer dataset/code ecosystem.
  - A pure jPCA reproduction is too narrow unless embedded in the reach/grasp comparative question and modern controls.

## D-002 — Provisional Phase II recommendation

- **Date:** 2026-09-14
- **Status:** Reaffirmed after resource reassessment; still proposed and PI approval required.
- **Decision:** Recommend the Suresh et al. reach-versus-grasp project.
- **Reasoning:** It has the best combination of a crisp scientific question, exact public data, tractable CPU-only reproduction, interpretable mathematical methods, and a natural low-cost extension that asks whether external/input-related predictors improve dynamics differently across tasks. Its 2.97 GB release can be processed session-wise on the measured 8 GB laptop. The alternatives are less favorable under the same constraints: Stringer requires larger, memory-heavier decompositions, and a representative NLB model-ranking study creates stronger GPU-training pressure.
- **Strongest alternative:** Reanalyze Stringer et al. with blocked validation and the newer SVCA2 estimator, then quantify behavior-linked versus residual neural dimensionality across calcium imaging and electrophysiology.
- **Main downside:** The reach/grasp contrast is confounded across tasks, effectors, subjects, timing, condition geometry, and recording modes. Replication cannot establish different biological mechanisms or autonomous M1 dynamics.
- **Why the recommendation survives adversarial review:** The aim can be framed as testing the robustness and predictive scope of a reported dynamical-regime difference, not proving a circuit mechanism. The confounds become explicit analysis targets, and a null result after harmonization would itself be substantive.

## D-003 — Interpretation standard for dynamics

- **Date:** 2026-09-14
- **Status:** Adopted.
- **Decision:** Treat jPCA rotations, low tangling, LFADS gains, and state-prediction accuracy as descriptive/predictive properties—not as direct evidence for intrinsic recurrence, autonomy, or a specific controller.
- **Rationale:** Primary methodological and modeling studies show that simpler population structure and sensorimotor feedback can produce similar signatures. Mechanistic language requires additional identification evidence unavailable in these observational datasets.

## D-004 — Data acquisition gate

- **Date:** 2026-09-14
- **Status:** Adopted.
- **Decision:** Do not retrieve full research datasets during Phase I. Verify archives through metadata, manifests, redirect/download actions, and small representative payloads; download the selected dataset only after PI approval.
- **Rationale:** Avoids premature commitment, unnecessary storage use, and untracked raw-data copies while still testing actual availability.

## D-005 — Hard local-compute and spending envelope

- **Date:** 2026-09-14
- **Status:** Adopted for any approved phase.
- **Decision:** The substantive project must succeed on an Intel i5-11300H laptop with approximately 8 GB RAM and no usable training-class GPU. Process data one session at a time; keep ordinary working memory below 4 GB and measured peaks below 6 GB; use a bounded, checkpointable robustness design; reserve at most 20–25 GB of disk. Required paid compute/API spend is ₹0. Optional acceleration requires explicit approval and is capped at ₹2,000 all-in for the complete project.
- **Rationale:** Mathematical rigor is available from careful validation, null models, resampling, and small state-space models. None requires institutional HPC or deep-network sweeps. The lower internal paid ceiling preserves margin below the user's ₹5,000 hard limit.

## D-006 — LFADS scope boundary

- **Date:** 2026-09-14
- **Status:** Adopted for the proposed Suresh project.
- **Decision:** Exclude LFADS training, retraining, and hyperparameter optimization. Permit only CPU-based downstream verification using the released 72.27 MB `lfads_data.mat`, contingent on a successful schema audit. Label this as artifact-based verification, not independent model reproduction. If the artifact is insufficient, omit the LFADS result and substitute Gaussian-smoothed decoding, PCA/factor analysis, regularized autonomous/input-augmented state-space models, and a cheap cross-validated nonlinear baseline.
- **Rationale:** The paper trained 30-factor LFADS models with two continuous controllers and external hyperparameter tuning. That workflow is not credible on a 2 GB MX450 and is scientifically unnecessary for testing whether the reach–grasp contrast survives harmonized, transparent analyses.

## D-007 — Phase II authorization

- **Date:** 2026-09-15
- **Status:** Approved by PI.
- **Decision:** Proceed with the resource-constrained Suresh et al. project through a natural central-replication checkpoint.
- **Authorized scope:** Acquire and checksum the public data; document schemas and experimental variables; reconstruct published definitions; freeze quantitative acceptance criteria and confound controls; implement and validate a CPU-first local pipeline; reproduce the simplest central results; diagnose discrepancies; maintain reproducibility records.
- **Not authorized by this decision:** Paid compute/API use, LFADS training, speculative extensions before the central checkpoint, mechanism claims, or public release.
- **Escalation conditions:** Material feasibility/premise failure, a conclusion-changing unresolved method choice, any paid expenditure, persistent central-result failure after serious diagnosis, an important unexpected result, or another difficult-to-reverse decision.

## D-008 — Freeze unresolved reference-code and reach-unit conventions

- **Date:** 2026-09-15
- **Status:** Adopted for Phase II replication, with mandatory sensitivities.
- **Decision:** Use a half-open 700 ms window (−350 to +350 ms), within-condition forward differences, and the paper's mean-centered FVE denominator as primary. Retain the Churchland code's uncentered denominator as a compatibility result. Use the Churchland range-plus-10 normalization for jPCA and the Russo range-plus-5 normalization for tangling. For reaching, count-match the paper's N=76/N=107 by retaining the highest session mean-rate units, and always report the result using all 142/165 released motor-channel units.
- **Reasoning:** The archived primary code resolves derivative and normalization conventions while exposing a paper/code difference in the FVE denominator. The released reach files do not identify the unit subsets reported in Methods. Count matching is outcome-independent and reproducible but cannot recover the authors' exact quality selection, so an all-unit sensitivity is scientifically required.
- **Consequence:** No later choice between these variants may be based on which gives stronger reach–grasp separation. Both variants and the unit-subset limitation must appear in the checkpoint report.

## D-009 — Separate 35-object quantification from eight-cluster visualization

- **Date:** 2026-09-15
- **Status:** Adopted before pooled reach–grasp judgment.
- **Decision:** Use 35 individual grasp objects with five-fold condition cross-validation for the headline FVE replication. Use eight Ward posture clusters for jPCA visualization and as a leave-one-cluster-out control, not as the five-fold primary input.
- **Reasoning:** Figure 1—figure supplement 2F explicitly calls the 35-cluster analysis the standard five-fold (leave-seven-out) analysis and the eight-/seven-cluster variants leave-one-out analyses. This also explains the ten grasp fold points and `t(16)` degrees of freedom in the headline comparison. The general object-clustering paragraph is less precise and could otherwise be misread.
- **Consequence:** Earlier eight-cluster/five-fold diagnostic outputs are invalid for the headline endpoint and will not be reported as replication results.

## D-010 — Treat object-condition and unit-count definitions as reported ambiguities

- **Date:** 2026-09-15
- **Status:** Adopted after primary-source reconciliation; supersedes the interpretive certainty, but not the frozen primary analysis, in D-009.
- **Decision:** Retain the preregistered 35-object/five-fold analysis as primary, but report eight Ward clusters with both five-fold and explicit leave-one-cluster-out validation. Report all released grasp units (63/61) and an outcome-independent highest-rate count match to the paper's 58/53.
- **Reasoning:** The article's Object clustering Methods say eight groups were used to quantify Figure 1, while the supplementary caption calls 35 objects the standard five-fold analysis and says eight groups used leave-one-out. The release also contains more M1 units than the paper reports and gives no published unit identities or exclusion rule. These discrepancies cannot be resolved from available primary materials.
- **Consequence:** No variant may be selected because it strengthens the claimed effect. All variants are diagnostic. None recovered the published central statistic, so the ambiguity does not change the checkpoint classification.

## D-011 — Classify the central linear-dynamics endpoint as not reproduced

- **Date:** 2026-09-15
- **Status:** Checkpoint decision; PI escalation required before extension work.
- **Decision:** The central result is **not reproduced under the frozen acceptance criteria**. Stop Phase II at the central-replication checkpoint and do not begin decoding, LFADS downstream verification, null-model work, or speculative extensions until the PI chooses the next course.
- **Evidence:** With 35 objects and the Methods-count-matched reach populations, paper-equation FVE gave `t(16)=-3.99, p=0.00106` for the skew model and `t(16)=-1.64, p=0.120` for the unconstrained model, versus published `-19.44` and `-21.37`. Dataset 6 unconstrained mean FVE (0.0149) did not exceed either grasp animal. Across 100 fold seeds, the unconstrained t-statistic had median -0.39 and a 95% range of -3.24 to +1.96. Unit-count and condition-clustering variants did not rescue the endpoint.
- **Secondary evidence:** Tangling reproduced every prespecified qualitative task ordering under reference-code range scaling, but its technical-unit statistics (`df=1288`) did not reconstruct the paper's `df=2978`, and grasp ordering reverses under raw kinematic units. This corroboration cannot override the failed primary endpoint.
- **Reasoning:** Continuing directly to extensions after a failed central endpoint would violate the preregistered stopping rule and risk building novelty claims on an unresolved reproduction mismatch. The next defensible action is targeted method/code recovery or an explicitly approved re-scoping.

## D-012 — Adopt a partial, quantitatively discrepant final classification

- **Date:** 2026-09-15
- **Status:** Final Phase II decision; refines D-011 after independent audit and additive analyses.
- **Decision:** Describe the project as a partial reproduction: the condition-held-out skew direction reproduces but its magnitude does not, the condition-held-out unconstrained endpoint does not reproduce, and tangling reproduces qualitatively with material methodological caveats.
- **Reasoning:** “Not reproduced” alone hides the consistent skew direction and tangling ordering; “reproduced” would hide the failed quantitative target and unstable unconstrained result. The combined wording is the narrowest accurate conclusion.
- **Prohibited inference:** Do not say the paper is wrong, the biology is absent, or noise has been proven to cause the discrepancy.

## D-013 — Keep condition-held-out CV primary and trial-held-out CV as sensitivity

- **Date:** 2026-09-15
- **Status:** Adopted.
- **Decision:** Retain condition-held-out folds as the paper-matched endpoint. Add trial-held-out folds to quantify generalization across repeated trials of already represented conditions, fitting normalization, cross-condition mean, PCA, and dynamics on training trials only.
- **Evidence:** The exact eLife record describes Figure 1 folds as across conditions. Trial-held-out results are stable across 20 seeds (`median t=-6.12` skew and `-5.78` unconstrained) but answer an easier and scientifically different prediction question.
- **Consequence:** Trial-held-out success does not upgrade the primary replication classification.

## D-014 — Treat split-half derivative reliability as diagnostic, not causal proof

- **Date:** 2026-09-15
- **Status:** Adopted; qualifies and partially rejects the Claude audit.
- **Decision:** Report balanced, stratified split-half derivative reliability under its additive independent-noise assumptions. Reject claims that it creates a universal arithmetic ceiling on the published t statistic or proves the dominant cause of the discrepancy.
- **Evidence:** The reproducible 20-split estimates are `0.329/0.186/0.625/0.291` for Datasets 1/2/5/6, not the audit's six-split `0.341/0.218/0.670/0.407`. Both show heterogeneous trial-sampling reliability, but exact values and interpretations differ materially for Dataset 6.

## D-015 — Restrict fold statistics to descriptive technical-unit summaries

- **Date:** 2026-09-15
- **Status:** Adopted.
- **Decision:** State that the paper's and reproduction's `df=16` tests treat overlapping cross-validation folds as independent observations and are not animal-level inference. Report per-animal values and four-animal descriptive t tests, but do not use their p-values for a population claim.
- **Evidence:** There are only two animals per task, and task is confounded with animal. The animal-level values reproduce the audit (`t(2)=-1.59` skew; `-0.95` unconstrained).
- **Audit correction:** Reject the claim that `p<0.02` is mathematically impossible with `n=2` per group; an ordinary two-sample t statistic has no such bound as within-group variance approaches zero. The valid concern is instability, confounding, and lack of replication.

## D-016 — Correct tangling normalization and representation emphasis

- **Date:** 2026-09-15
- **Status:** Adopted.
- **Decision:** Make range-scaled kinematics primary, add z-scored kinematics as an independent valid control, and de-emphasize raw physical-unit tangling because the metric is unit-dependent and the reference code warns on ranges above one. Preserve the Dataset 6 endpoint-versus-stated-joint-angle mismatch.
- **Evidence:** Grasp M1 remains more tangled under both range scaling and z-scoring. Dataset 5 endpoint versus joint-angle kinematics changes Q90 by about 7% and does not approach M1, but this proxy cannot reconstruct missing Dataset 6 joint angles.
- **Qualification:** The Russo code warns rather than literally forbids raw inputs; “disallowed” is too strong.

## D-017 — Close Phase II and prepare, but do not publish, the repository

- **Date:** 2026-09-15
- **Status:** Adopted.
- **Decision:** End the Suresh scientific work after the audit additions and final report. Make the repository technically public-GitHub-ready, excluding raw data, caches, local secrets, and third-party binaries, but do not push or publish.
- **Reasoning:** Further parameter searches, LFADS training, and speculative extensions would not resolve the basic design and release limitations. The discrepancy study is now coherent, auditable, laptop-feasible, and complete.
- **Disclosure:** Record extensive OpenAI Codex use and the separate Claude audit. The latter is independent AI-assisted review, not human peer review.
