# Independent Phase II Audit — Suresh et al. (2020) Reproduction

**Auditor:** independent reviewer agent (Claude), adversarial brief
**Date:** 15 September 2026 (Asia/Calcutta)
**Scope:** scientific and computational validity of the Phase II reproduction of the central
linear-dynamics result and the secondary tangling result. Not a continuation of the project.
**Compute:** CPU only, local device VM + session container. ₹0 paid compute.

---

## 1. Executive conclusion

**The reported numerical discrepancy survives the audit.** I independently re-derived the
pipeline from the paper equations and the released MATLAB reference code, rebuilt the
peri-event time histograms from the raw `.mat` files without touching project code, and
recovered the project's fold-level numbers to float32 precision. I found **no implementation
error capable of explaining the gap** between the reproduction (`t(16) = −3.99` skew,
`t(16) = −1.64` unconstrained) and the published values (`−19.44`, `−21.37`).

Three findings change how the result should be interpreted, however:

1. **The analysis is severely noise-limited, and the checkpoint does not say so.** Using
   split-half trial resampling I estimated the *noise ceiling* on the 10-PC derivative — the
   largest FVE any deterministic model could achieve given PETH sampling noise:
   **0.34 / 0.22 for grasp Datasets 1 / 2 and 0.67 / 0.41 for reach Datasets 5 / 6.**
   The fitted in-sample FVEs are 13–18 % of ceiling for grasp and 47–49 % for reach. The
   published effect magnitude is arithmetically unreachable on these PETHs under the stated
   25 ms smoothing. This is the single most important missing piece of evidence in the
   Phase II checkpoint and it reframes the discrepancy from "our pipeline may be wrong" to
   "the released trial counts do not support the published precision at this temporal
   resolution."

2. **The "unconstrained linear dynamics not reproduced" sub-claim is fragile to one
   underdetermined choice, but the paper settles that choice against the alternative.** Holding
   out *trials* instead of *conditions* moves the unconstrained result from `t(16) = −1.64,
   p = 0.12` to `t(16) = −5.58, p = 4.1e−5`, and the skew result from `−3.99` to `−5.88`,
   stably across 20 seeds. I then found primary-source text that contradicts the trial reading:
   Figure 1—figure supplement 2 states *"For 35 clusters, the standard fivefold (leave-7-out)
   cross-validation was used."* The project's condition-holdout implementation is therefore the
   faithful one. The fragility is a property of the **paper's** design (leave-2-of-8 reach
   directions out, fitting a 100-parameter matrix), not of the reproduction. This negative
   result is preserved in §5.3 rather than hidden.

3. **The tangling normalization caveat in the checkpoint is stronger than the evidence
   warrants.** The "raw physical units" variant that reverses the grasp ordering is explicitly
   disallowed by the reference implementation (`tangleAnalysis.m:134–136` warns when any
   feature range exceeds 1; its header instructs full normalization for non-neural signals).
   A fourth, independent convention I tested — per-feature z-scoring — agrees with the primary
   range-normalized result in both grasp animals. Two of three *legitimate* conventions support
   the published ordering.

**Classification: C + D primarily, B secondarily, F for one item. Not A. Not E.**

**Presentation:** this work can responsibly be presented as a **partial reproduction embedded
in a reproducibility/discrepancy study with an explicit statistical-power component**. It
cannot be presented as a successful reproduction, and it should not be presented as evidence
against the biological claim.

**Rerun required:** no. The frozen primary pipeline is correct as implemented. What is needed
is *additional* analysis (noise ceiling, animal-level statistics, resampling-unit sensitivity)
and four small documentation corrections, none of which alters the frozen primary numbers.

---

## 2. Audit procedure

Evidence was taken in the order mandated by the brief. Nothing below rests on
`PROJECT_STATE.md`, `DECISIONS.md`, or `reports/phase2_checkpoint.md`; those were read only to
know what claims to test.

| Step | What was done |
|---|---|
| A | Read all project source (`src/neural_population_dynamics/*.py`, `scripts/run_phase2_core.py`) line by line. |
| B | Read the released reference implementations in full: `literature/primary_sources/jPCA_ForDistribution/{jPCA.m, skewSymRegress.m, skewSymLSeval.m, reshapeSkew.m}` and `literature/primary_sources/tangleAnalysis.m`. |
| C | Retrieved the paper Methods, Results, Figure 1 legend and Figure 1—figure supplement 2 legend from eLife and bioRxiv v3; retrieved Supplementary File 1 Table 1 from the local `.docx`; read the Dryad `ReadMe.md`. |
| D | Wrote a **clean-room reimplementation** of the linear-dynamics pipeline (normalization → cross-condition mean subtraction → PCA → within-condition forward difference → skew / unconstrained least squares → FVE) from the paper equation and the MATLAB source, importing no project code. |
| E | **Validated that reimplementation on the Churchland lab's own `exampleData.mat`**, where the expected answer is known. |
| F | **Rebuilt the PETHs from the raw `.mat` files independently** (trial-resolved, on the user's device) and compared against the project's `data/processed/*.npz` caches. |
| G | Ran new numerical experiments: noise ceiling by split-half trial resampling; window-position search implementing the paper's stated rule; smoothing sensitivity; resampling-unit sensitivity (trials vs conditions) over 20 seeds; 8-cluster variants. |
| H | Transcribed `tangleAnalysis.m` line by line into Python and compared against the project's stored `Q` values. |
| I | Re-examined the inferential design: statistical units, degrees of freedom, pseudoreplication, hierarchical structure. |

All new code lives outside the project tree (device `~/audit/`, session scratchpad). **No project
file was modified.**

---

## 3. Primary-source reconstruction

Classified per the brief: **A** = explicitly documented, **B** = inferable with high confidence,
**C** = plausible but underdetermined, **D** = apparently unavailable.

| Item | Paper's actual specification | Class | Project's choice | Verdict |
|---|---|---|---|---|
| Datasets used for jPCA | Supplementary File 1, Table 1: Datasets 1, 2 (grasp), 5, 6 (reach) | A | same | ✅ |
| Statistical unit / df | Fig 1E–F legend: *"data points represent cross-validated results for 2 monkeys"*; 2×5 grasp + 2×4 reach folds = 18, df = 16 | A | same | ✅ |
| Folds | *"analysis of reaching data from each monkey was fourfold cross-validated, whereas analysis of grasp data was 5-fold cross-validated"* | A | 4 / 5 | ✅ |
| **What is held out** | Fig 1—fig. supp. 2: *"For 35 clusters, the standard fivefold (leave-7-out) cross-validation was used"* → **conditions** | A (via supplement) | conditions | ✅ |
| **Grasp conditions for the headline FVE** | 35 objects (same supplement sentence). The Methods' *"grouped into eight object clusters"* sentence describes the visualization/clustering analysis. | B | 35 objects primary, 8 Ward clusters as control | ✅ (project's reading is correct; the article is internally inconsistent) |
| Dimensionality | *"We used 10 dimensions instead of six"* | A | 10 | ✅ |
| Preprocessing | *"normalization of individual neuronal firing rates, subtraction of the cross-condition mean PETH …, and applying PCA"* | A (order), C (soft-norm constant) | range + 10 (Churchland default, `jPCA.m:112`) | ✅ reasonable |
| FVE equation | `FVE = 1 − ‖Ẋ − MX‖²_F / ‖Ẋ − ⟨Ẋ⟩‖²_F` (centred denominator) | A | centred primary, uncentred (`jPCA.m:307`) as compatibility | ✅ |
| Window length | *"a single time interval (averaging 700 ms) that maximized rotational variance"* | A (700 ms), C (per-dataset lengths, "averaging") | fixed 700 ms | ✅ / C |
| Window position, reach | *"data were aligned to the start of movement and the analysis window was centered on this event"* | A | centred, ±350 ms | ✅ |
| Window position, grasp | *"aligned to maximum hand aperture"* — centring not stated | C | centred, ±350 ms | acceptable; tested, immaterial (§5.4) |
| Alignment events | Dryad ReadMe: *"'MaxApp' (sic) to maximum aperture; 'FingerGrasp' to the grasp event used in the publication"* | A | `MaxApp`; clusters from posture at `FingerGrasp − 10 ms` | ✅ |
| Smoothing SD | eLife text as retrieved: 25 ms Gaussian. bioRxiv v3 as retrieved: 20 ms. | **C — version conflict** | 25 ms | see §6.4 |
| Reach unit identities | Methods report N = 76 / 107; release exposes 142 / 165 sorted units on `MIchans`, `badInd` empty, no exclusion metadata | **D** | top-N by session mean rate + all-unit sensitivity | unavoidable |
| Grasp unit identities | Methods report 58 / 53 M1; release exposes 63 / 61 | **D** | all released units | unavoidable |
| Tangling dimensionality | *"six principal components (the maximum) for reach kinematics and their associated neural responses, and … 20 for kinematics and neuronal responses during grasp"* | A | 6 reach, 20 grasp | ✅ |
| Tangling window | *"200 ms before to 100 ms after"* movement onset / maximum aperture | A | `slice(15,45)` = [−200, +100) ms at 100 Hz | ✅ |
| Tangling neural normalization | reference default `softenNorm = 5` | B | range + 5 | ✅ |
| Tangling kinematic signals | *"joint angle velocity and acceleration were computed"* — joint angles | A | Dataset 5 joint angles (`th1`,`th2`) ✅; **Dataset 6 endpoint `x`,`y`** ❌ | mismatch, tested immaterial (§6.1) |
| Tangling kinematic normalization | not stated in the paper; reference code requires range ≤ 1 and instructs `softenNorm = 0` for non-neural data | C | range, offset 0 | ✅ best-supported |
| Tangling `df = 2978` | not reconstructible | **D / F** | reports 1288 | see §7.3 |

---

## 4. Code / implementation findings

### 4.1 Verified correct

**Skew-symmetric regression** — `src/neural_population_dynamics/dynamics.py:45–54`.
The reference (`skewSymRegress.m:31`, `skewSymLSeval.m:41`) minimises `‖dX − X·M‖²_F` over skew
`M`. The project minimises `‖dX − X·Mᵀ‖²_F`. Because `M` skew ⟺ `Mᵀ` skew, the two parameterise
the same set and the attained residual is identical; the returned matrices differ by a sign
(`M_python = −M_matlab`). The prediction at `dynamics.py:104` uses `x @ skew.T`, consistently.
**No effect on FVE.** The project uses an exact linear least-squares solve over the
`n(n−1)/2` basis rather than the reference's iterative `minimize.m`; this is the *better*
numerical choice for a convex quadratic and the reference's own header says so
(`skewSymRegress.m:47–50`).

**Unconstrained fit** — `dynamics.py:28–31`. `lstsq(x, dx)` then `.T`, predicted as `x @ M.T`.
Self-consistent and equivalent to `jPCA.m:219`.

**FVE** — `dynamics.py:57–69`. Centred variant matches the published equation; uncentred
variant matches `jPCA.m:307–311` exactly. Both are reported. On the reference `exampleData.mat`
the two are numerically identical (the cross-condition mean subtraction drives `⟨Ẋ⟩ → 0`),
which is a useful sanity check that the centring term is implemented in the right axis.

**Tangling** — `tangling.py:8–52`. Matches `tangleAnalysis.m` in every respect I checked:
within-condition `diff` with the first row duplicated and division by `dt`
(`tangleAnalysis.m:190–200`); `ε = 0.1·Σ var(X)` with `ddof = 1` on PC scores
(`:201–202`); subsampling of **both** query and comparison points via
`t = 1:timeStep:sum(myMask)` and `nchoosek(t,2)` (`:207, :233`); mean-centring after
normalization and before PCA (`:137, :166`); `timeStep = floor(.02/samplingRate) = 2` at 100 Hz
(`:101`). The one behavioural difference — the project's `np.max(..., axis=1)` includes the
self-pair, where MATLAB's `nchoosek` excludes it — is inert, since the self-pair evaluates to
`0/(0+ε) = 0`.

**Derivative** — `dynamics.py:11–20`. Forward difference strictly within condition, never
crossing a boundary; identical in effect to the `maskT1`/`maskT2` construction at `jPCA.m:141–143`.

**Cross-validation bookkeeping** — `run_phase2_core.py:212`. The `primary` filter
`row["unit_selection"] != "all released M1" or row["task"] == "grasp"` selects exactly the
10 grasp folds + 8 count-matched reach folds = 18 values, `df = 16`. I traced this by hand and
by recomputation; it does what it intends.

**Reach PETH construction** — `reach.py:182–200`. Spike times are histogrammed into exact
10 ms bins from real spike times, averaged across trials, smoothed with a ±4σ pad that is then
cropped (`reach.py:173–177, 198`). The pad correctly prevents `mode="nearest"` edge artefacts
from entering the analysed derivative samples.

### 4.2 Independent numerical confirmation

My clean-room implementation reproduces the project's per-dataset cross-validated means:

| Dataset | Project (`results/tables/linear_dynamics_diagnostics.csv`) | Independent reimplementation |
|---|---|---|
| Dataset 1 grasp, skew | 0.023515 | 0.024 |
| Dataset 2 grasp, skew | 0.004159 | 0.004 |
| Dataset 5 reach, skew | 0.202428 | 0.202 |
| Dataset 6 reach, skew | 0.057756 | 0.058 |

My independent rebuild of the PETHs from the raw `.mat` files (trial-resolved, different code
path) reproduces `data/processed/*.npz` to **max |Δ| ≤ 7.6 × 10⁻⁶** (float32 round-off), and my
independent transcription of `tangleAnalysis.m` reproduces the stored `Q` vectors to
**max relative difference ≤ 1.6 × 10⁻¹⁴**.

### 4.3 Reference-data validation (the key "is the code healthy?" test)

Running my implementation on the Churchland lab's released `exampleData.mat`
(108 conditions × 61 times × 218 neurons), with `softenNorm = 10`, cross-condition mean
subtraction, and the standard `−50 … 150 ms` analysis window:

| k | in-sample `R²_Mskew` | in-sample `R²_Mbest` | 4-fold condition-held-out `R²_Mskew` |
|---|---|---|---|
| 6 | 0.487 | 0.654 | 0.471 |
| 10 | 0.528 | 0.689 | 0.509 |

These are the values one expects for this dataset. Two things follow. First, **the fitting and
FVE code is correct** — it produces healthy jPCA numbers on reference data. Second, and more
usefully: **with 108 conditions, condition-held-out cross-validation costs almost nothing**
(0.487 → 0.471). The large CV penalty seen on the Suresh reach data (0.316 → 0.202 for
Dataset 5) is therefore a small-condition-count effect, not a coding defect.

### 4.4 Minor implementation deviations found (none material)

1. **Grasp spike counts are linearly interpolated, not re-binned.**
   `preprocessing.py:35–54` (`sample_event_window`) applies `np.interp` to the released 100 Hz
   `SpikeCounts` onto an event-relative grid (`grasp.py:148–152`). This is a resample of counts
   rather than a re-bin: it applies an extra triangular kernel of width ≤ 10 ms and is not
   exactly count-preserving. Relative to the 25 ms Gaussian the effect is small, but it makes
   the *grasp* PETHs marginally smoother than the *reach* PETHs, which are histogrammed from
   exact spike times (`reach.py:188`). The release contains `SpikeTimes` for the grasp sessions,
   so exact re-binning is available. Direction of bias: very slightly favourable to grasp,
   i.e. it works against the reported effect, not for it.

2. **Ward clusters are fit separately per dataset** (`grasp.py:66–73`, called per-animal at
   `grasp.py:100`). Datasets 1 and 2 receive different partitions of the same 35 objects. The
   paper describes one clustering of the object set. Affects only the secondary 8-cluster
   control.

3. **Grasp unit-count matching is configured but not executed in the primary script.**
   `configs/replication_targets.yaml` specifies `grasp_unit_selection_sensitivity`, but
   `run_phase2_core.py:172` calls `_load_or_build_grasp(dataset, "M1")` with no count-matching
   argument, so only `scripts/diagnose_linear_dynamics.py` covers it. Documentation/coverage
   gap, not an error; the diagnostic shows the effect is ≤ 0.02 in `t`.

4. **Dataset 6 tangling kinematics use endpoint position, not joint angles** — see §6.1.

---

## 5. Independent numerical checks performed

### 5.1 Noise ceiling on the 10-PC derivative *(new; the most consequential result)*

Method: within each (session, condition) stratum, trials were split at random into halves A and
B; two independent PETH sets were built, soft-normalized with the full-data factors,
cross-condition-mean-subtracted, and projected onto the full-data 10-PC basis; derivatives were
taken within condition. With `d_A = s + n_A`, `d_B = s + n_B` and independent equal-variance
noise, `Var(n_half) = ‖d_A − d_B‖²/2` and `Var(s) = ⟨d_A, d_B⟩`. The full PETH uses twice the
trials, so `Var(n_full) ≈ Var(n_half)/2`, giving
`FVE_ceiling = Var(s) / (Var(s) + Var(n_full))`. Six random splits per dataset.

| Dataset | Noise ceiling | Observed in-sample skew FVE | Fraction of ceiling attained |
|---|---:|---:|---:|
| Dataset 1 (grasp) | **0.341** ± 0.011 | 0.045 | 13 % |
| Dataset 2 (grasp) | **0.218** ± 0.019 | 0.039 | 18 % |
| Dataset 5 (reach) | **0.670** ± 0.008 | 0.316 | 47 % |
| Dataset 6 (reach) | **0.407** ± 0.015 | 0.201 | 49 % |

Interpretation. The 10 ms derivative of a 25 ms-smoothed PETH is dominated by trial-sampling
noise in every dataset, and catastrophically so for grasp, where each of the 35 objects is seen
≈ 11 times per session and the M1 units fire at ≈ 2 spikes/s. A *perfect* dynamical model could
not exceed 0.34 on Dataset 1. There is no arrangement of the stated preprocessing under which
the reproduction reaches values compatible with `t(16) = −19.44`. The gap is a
signal-to-noise gap, not (so far as I can establish) a coding gap.

### 5.2 Smoothing sensitivity *(diagnostic — explicitly NOT a proposed correction)*

Because the limiting factor is noise in the derivative, `σ` is the dominant lever:

| σ (ms) | condition-held-out skew / unconstrained `t` | trial-held-out skew / unconstrained `t` | reach mean FVE (skew, cond-CV) |
|---:|---:|---:|---:|
| **25 (paper)** | **−3.99 / −1.64** | −5.88 / −5.58 | 0.130 |
| 40 | −4.59 / −1.32 | −7.83 / −7.45 | 0.213 |
| 60 | −5.36 / −1.22 | −11.44 / −10.20 | 0.284 |
| 80 | −5.43 / −0.82 | −13.39 / −11.90 | 0.315 |

At σ = 60–80 ms with trial-held-out folds, `|t|` approaches the published magnitude. **I am not
recommending this**: 25 ms (or 20 ms, §6.4) is what the paper states, and tuning σ upward until
the target appears is exactly the search the brief forbids. The table is reported as evidence
that the discrepancy is a temporal-resolution/SNR phenomenon and that the published magnitude
is reachable only by departing from the stated preprocessing.

Note also the column that does **not** move: under condition-held-out folds the unconstrained
`t` stays between −0.8 and −1.6 at every smoothing level. Its failure is not a noise
phenomenon — see next.

### 5.3 Resampling unit: trials vs conditions *(hypothesis tested, then rejected on primary-source evidence)*

I hypothesised that "fourfold cross-validated" referred to trials, not conditions — motivated by
the paper's own wording for its *other* cross-validation (*"10-fold cross-validation in which we
trained the parameters of the filter on a randomly selected 90 % of the trials and tested the
model using the remaining 10 % of trials"*). I implemented it properly: fold assignment
stratified within (session, condition); train PETH from the in-fold trials; normalization factors,
cross-condition mean and PCA basis fit on train only and applied to the held-out PETH; `M` fit
on train, FVE evaluated on the held-out PETH derivative.

| Scheme | skew | unconstrained | animal-level ordering (both classes) |
|---|---:|---:|---|
| Conditions held out (project, paper-matched) | `t(16) = −3.99`, p = 1.1e−3 | `t(16) = −1.64`, p = 0.12 | **fails** for unconstrained (Dataset 6 = 0.0149) |
| Trials held out (alternative) | `t(16) = −5.88`, p = 2.3e−5 | `t(16) = −5.58`, p = 4.1e−5 | **holds** for both |
| Trials held out, 20 seeds | median −5.95, range [−6.85, −5.00], 95 % with \|t\| ≥ 5 | median −5.71, range [−6.81, −4.71], 90 % with \|t\| ≥ 5 | — |
| Trials held out, 8 Ward clusters | `t(16) = −4.20` | `t(16) = −4.31` | — |

Under the trial-holdout reading, the reproduction meets the project's own frozen
`directional_but_discrepant` criteria (`|t| ≥ 5`, `p ≤ 1e−4`, animal-level ordering in both
model classes), which under `decision_rule` would make the central result
"credibly reproduced" rather than "not reproduced".

**However** — Figure 1—figure supplement 2 states *"For 35 clusters, the standard fivefold
(leave-7-out) cross-validation was used"*, and *"For 8 and 7 clusters, cross validation was
achieved on a leave-one-out basis."* That is unambiguous condition holdout, and it also
independently confirms that 35 objects (not 8 clusters) is the headline condition set.
**The project's implementation is the faithful one; my alternative is wrong as a reconstruction.**

What survives is a conditional statement of real scientific value: *the published unconstrained
result is not robust to the resampling unit*, and the reproduction's inability to recover it is
attributable to a design property of the paper — fitting a 100-parameter matrix on 6 of 8 reach
directions and testing on the remaining 2. Fold standard deviations under condition holdout are
0.121 (Dataset 5) and 0.075 (Dataset 6) for the unconstrained model, against means of 0.141 and
0.015. No effect of that mean size can produce `t = −21.37` with that spread.

### 5.4 The paper's window-selection rule *(implemented; immaterial)*

The project fixed the window at ±350 ms. The paper says the interval was chosen to maximise
rotational variance. I rebuilt both tasks on wide windows (grasp −800 … +500 ms, reach
−600 … +600 ms) and searched, in 10 ms steps, for the 700 ms sub-window maximising in-sample
rotational FVE — the paper's stated criterion, applied identically to both tasks and blind to
the reach–grasp contrast:

| Dataset | Best 700 ms window start | In-sample rot. FVE there | Centred-window FVE |
|---|---:|---:|---:|
| Dataset 1 (grasp) | −550 ms | 0.057 | 0.045 |
| Dataset 2 (grasp) | −300 ms | 0.044 | 0.039 |
| Dataset 5 (reach) | −500 ms | 0.346 | 0.316 |
| Dataset 6 (reach) | −550 ms | 0.216 | 0.201 |

Gains are ≤ 0.03 and are in the *same direction for both tasks*. Window placement is not the
explanation. (Negative result preserved per the brief.)

### 5.5 Window-length scan *(negative)*

FVE across eight sub-windows of the cached ±350 ms data, in-sample and cross-validated, for all
four datasets: in-sample skew FVE never exceeds 0.50 (reach Dataset 5, −200 … +100 ms) or 0.11
(grasp Dataset 1). No window makes the grasp fits substantial or the reach fits comparable to
reference-quality jPCA. Consistent with §5.1.

### 5.6 Reach unit selection *(negative)*

`badInd` in Dataset 6 is an empty MATLAB array. Units are named `ChanNNNa…e`, i.e. sorted units;
there is no unsorted-hash channel to exclude. Dataset 5: 142 units over 72 `MIchans`;
Dataset 6: 165 over 83. The paper's 76 / 107 imply an exclusion the release does not encode.
The project's highest-rate rule is outcome-independent and defensible, but it is not neutral:
for Dataset 5 the *all-unit* result is higher than the count-matched one (CV skew 0.281 vs 0.202),
so the rule costs signal. Both are reported in `linear_dynamics_folds.csv`, which is correct
practice. No selection I could justify from released materials rescues the endpoint.

---

## 6. Bugs and mismatches found

### 6.1 Dataset 6 tangling kinematics use endpoint position instead of joint angles — **mismatch, immaterial**

The paper states *"Joint angles were collected for both hand and arm data. For this analysis,
joint angle velocity and acceleration were computed."* `reach.py:97–102` (`_dataset6_kinematics`)
reads `kin/raw/x` and `kin/raw/y` — Cartesian endpoint position — while `reach.py:79–94`
(`_dataset5_kinematics`) correctly reads `th1`, `th2` (planar shoulder and elbow angles). The two
reach animals are therefore treated in different kinematic coordinate systems. Dataset 6 does
contain the limb lengths needed for inverse kinematics (`kin/info/upperarm = 139`,
`kin/info/lowerarm = 204`), though not the shoulder origin, so an exact conversion is not
recoverable from the release alone.

**Materiality: negligible.** Dataset 5 provides both representations, so I computed reach
kinematic tangling both ways on the same trials: `Q₉₀ = 26 284` (joint angles) vs `24 529`
(endpoint) — a 7 % difference against an M1-to-kinematics ratio of ≈ 50×. The reach conclusion
does not depend on it. Fix the documentation; do not rerun on this account.

### 6.2 Grasp spike counts interpolated rather than re-binned — **minor, adverse to the hypothesis**

See §4.4 item 1. Recommend re-binning from the released `SpikeTimes` in any future revision,
and noting in the meantime that the deviation biases *against* the reported effect.

### 6.3 Per-dataset Ward clustering — **minor, secondary analysis only**

See §4.4 item 2.

### 6.4 Smoothing standard deviation: 20 ms or 25 ms? — **unresolved version conflict**

Retrieval of the eLife text returned *"Gaussian (25 ms S.D.)"*; retrieval of bioRxiv v3 returned
*"smoothed by convolution with a Gaussian (20 ms S.D.)"*. Both retrievals were mediated by a
summarising model and either could be a transcription artefact; the versions may also genuinely
differ. The project uses 25 ms. Direction of consequence: 20 ms would *lower* FVE and *widen*
the discrepancy, so this cannot rescue the endpoint — but the value of record should be confirmed
against the eLife PDF, since 25 ms is currently asserted in
`configs/phase2_core.yaml:preprocessing.neural_gaussian_sigma_ms` without a quoted source.

### 6.5 No error found in any of the following

Dataset loading; session selection; condition construction; trial averaging; time windows;
smoothing padding; centring; normalization; PCA; derivative estimation; skew-symmetric fitting;
unconstrained fitting; FVE; cross-validation bookkeeping; tangling; the `t`-test calls; the
degrees-of-freedom arithmetic. Array orientations, MATLAB-vs-h5py transposition
(`io.py:35–44`), and axis conventions were checked individually and are correct.

---

## 7. Unresolved methodological ambiguities

1. **Neuron identities (D).** 63 / 61 released grasp M1 units vs 58 / 53 reported; 142 / 165
   released reach units vs 76 / 107 reported. No exclusion rule, isolation metric, or unit list
   is published. Irreducible.
2. **Per-dataset window lengths (C).** *"averaging 700 ms"* implies unequal lengths; only the
   mean is given, and only the reach window is stated to be centred. Tested (§5.4); immaterial.
3. **Tangling `df = 2978` (D/F).** Not reconstructible. 2980 = 2²·5·149; there is no integer
   `T` for which `(2 × 8 + 2 × 35)·T = 2980`, nor any consistent split with different `T` for
   the two tasks that corresponds to a 300 ms window at 100 Hz with the reference `timeStep`.
   The reproduction's `df = 1288` follows exactly from 35 objects × 30 samples ÷ 2 × 2 animals
   plus 8 directions × 30 ÷ 2 × 2 animals. Either a different window, a different subsampling,
   or an unstated sample mask was used. **Unresolved.**
4. **The 35-objects vs 8-clusters inconsistency in the article itself (documented, not resolved).**
   The Object clustering Methods paragraph says eight clusters were used to quantify Figure 1;
   Figure 1—figure supplement 2 says the 35-cluster analysis was the standard fivefold one. The
   project resolved this in favour of the supplement, which I judge correct, and reported the
   alternative. The article remains internally inconsistent.
5. **Kinematic normalization for tangling (C, but see §8).** Never stated in the paper.
6. **Whether normalization factors were computed over the full trial or only the analysis
   window.** `jPCA.m:155` is explicit that normalization uses *all* supplied data, not only the
   analysed segment; `run_phase2_core.py:235–243` passes only the cropped tangling window. Minor;
   affects only the tangling soft-norm denominators.

---

## 8. Tangling sensitivity assessment

The checkpoint reports that the reach-vs-grasp tangling ordering "appears sensitive to kinematic
normalization" and treats this as materially limiting. I re-ran the sensitivity with an
independent implementation and added a fourth convention:

| Dataset | convention | `Q₉₀` M1 | `Q₉₀` kinematics | mean `log(Q_M1 / Q_kin)` | grasp ordering |
|---|---|---:|---:|---:|---|
| 1 | range, offset 0 **(primary)** | 1 296 | 920 | **+0.367** | M1 ≥ kin ✅ |
| 1 | raw physical units | 1 296 | 5 763 | −1.167 | reversed ❌ |
| 1 | range + 5 | 1 296 | 2 079 | −0.281 | reversed ❌ |
| 1 | per-feature z-score | 1 296 | 800 | **+0.456** | M1 ≥ kin ✅ |
| 2 | range, offset 0 **(primary)** | 1 514 | 634 | **+0.795** | M1 ≥ kin ✅ |
| 2 | raw physical units | 1 514 | 2 161 | −0.408 | reversed ❌ |
| 2 | range + 5 | 1 514 | 1 073 | +0.304 | M1 ≥ kin ✅ |
| 2 | per-feature z-score | 1 514 | 608 | **+0.812** | M1 ≥ kin ✅ |

Assessment:

- **The primary choice is the best-supported one.** `tangleAnalysis.m:134–136` issues an
  explicit warning when any input feature's range exceeds 1, and the header (`:53–57`) instructs
  full normalization (`softenNorm = 0`) for non-neural signals. Joint angles in degrees,
  angular velocities and accelerations have ranges of order 10²–10⁴. **"Raw physical units" is
  not a legitimate alternative** — it is the case the reference implementation tells you not to
  run. The checkpoint gives it equal standing; it should not.
- **`range + 5` is also weakly justified**, since 5 is calibrated for spikes/s and is
  meaningless applied to degrees or deg/s². It reverses Dataset 1 only.
- **Z-scoring is an independent, defensible convention** and agrees with the primary in both
  animals, with a slightly larger effect.
- **Residual genuine sensitivity.** `Q` is *not* invariant to the relative scaling of state and
  derivative, and the grasp comparison places a soft-normalized neural space (range + 5, which
  shrinks low-range units) against a fully normalized kinematic space (range + 0). That asymmetry
  is prescribed by the reference code, but it means the M1-vs-kinematics *ratio* for grasp is a
  convention-dependent quantity in a way the reach comparison (ratio ≈ 50–100×) is not.

**Verdict: this is genuine analytic sensitivity (D) of bounded scope, not implementation error,
and the checkpoint over-weights it.** Recommended wording: the grasp ordering holds under both
conventions the reference implementation sanctions and under an independent standardisation, and
reverses only under a scaling the reference implementation explicitly warns against. The reach
ordering is robust under every convention tested.

---

## 9. Statistical-validity assessment

The brief's two questions must be separated, and they have different answers.

### 9.1 Did the reproduction reproduce the paper's statistical procedure correctly? — **Yes.**

Two-sample, two-sided, equal-variance `t`-test on 10 grasp folds against 8 reach folds,
`df = 16`, grasp minus reach (`run_phase2_core.py:217–223`). This matches the Figure 1E–F legend
(*"data points represent cross-validated results for 2 monkeys"*), the stated fold counts, and
the reported `df`. The arithmetic is correct; I recomputed it independently.

### 9.2 Is that procedure scientifically defensible? — **No, not as inference.**

- **The observational units are not independent.** The 18 values are cross-validation folds
  computed from four trial-averaged datasets. Within a dataset, folds share the same neurons,
  the same PETHs, the same soft-normalization factors, and the same PCA basis (fit on **all**
  conditions before the split — `run_phase2_core.py:173, 188`, and the design note at
  `dynamics.py:89–93`). Leave-`k`-out training sets additionally overlap in `(n−k)/n` of their
  data. Fold-to-fold variability measures partition noise, not sampling variability of the
  quantity of interest.
- **`df = 16` is pseudoreplication.** It counts folds as replicates. The biological replicates
  are four animals, two per group. This is a property of the **published** analysis that the
  reproduction faithfully inherits; it is a criticism of the original design, not of the
  reproduction.
- **Animal-level inference is not available from this design.** Using animal means as the units:

  | model | grasp mean (n = 2) | reach mean (n = 2) | `t(2)` | `p` |
  |---|---:|---:|---:|---:|
  | skew | 0.0138 | 0.1301 | −1.59 | 0.25 |
  | unconstrained | 0.0180 | 0.0781 | −0.95 | 0.44 |

  With two animals per group, no reach-grasp contrast can attain `p < 0.02` no matter how large
  the effect. The honest summary is a descriptive effect size with an animal-level ordering
  statement, not a `p`-value.
- **Task is fully confounded with animal, effector, array type, recording mode (sequential
  pseudo-population vs simultaneous), condition geometry, condition count and kinematic
  dimensionality.** `configs/confounds.yaml` records this; it is not resolvable by any
  reanalysis of these data and it bounds what either the paper or the reproduction can conclude.
- **The tangling statistics are worse still.** The units are condition-time points: 2 978
  (published) or 1 288 (reproduced), drawn from four animals, strongly autocorrelated in time
  (10 ms spacing, 25 ms smoothing) and, because `Q` is a maximum over pairs drawn from the same
  pooled set, statistically coupled *across* points. `p = 1.03e−130` is not an inferential
  statement. The reproduction's `t = −125.5` is, if anything, a reductio: it is *more* extreme
  than the published value while resting on *fewer* nominal observations, which is what one
  expects when the `df` is fictitious. The project's own caveat in
  `configs/replication_targets.yaml:secondary_tangling.caveat` is correct and should be promoted
  from a caveat to a headline statement.
- **Multiple comparisons.** Four FVE definitions × several condition and unit-selection variants
  are reported. The project reports all of them, which is the right practice, but the primary
  endpoint must stay the pre-registered one and the others must not be read as independent
  confirmations.
- **Robustness to resampling scheme.** The project's own 100-seed analysis (condition folds) and
  my 20-seed analysis (trial folds) agree on the key point: under condition folds the
  unconstrained statistic is unstable enough to change sign; under trial folds both statistics
  are stable. A statistic whose sign depends on an arbitrary partition should not be reported as
  a primary endpoint by anyone — including the original authors.

---

## 10. Classification

| Class | Applies | Basis |
|---|---|---|
| **A — Major implementation error** | **No** | Clean-room reimplementation reproduces the project's numbers; PETH rebuild matches to 7.6e−6; tangling matches to 1.6e−14; the pipeline returns healthy, expected values on the reference `exampleData.mat`. Nothing found that materially explains the gap. |
| **B — Methodological mismatch** | **Yes, minor** | Dataset 6 tangling kinematics use endpoint position where the paper specifies joint angles (§6.1, tested immaterial); the paper's "window maximising rotational variance" rule was not implemented (§5.4, tested immaterial); grasp counts interpolated rather than re-binned (§6.2); per-dataset Ward clustering (§6.3); unresolved 20-vs-25 ms smoothing (§6.4). None is capable of explaining the discrepancy. |
| **C — Reproducibility limitation** | **Yes, dominant** | Neuron identities and the exclusion rule behind 58/53 and 76/107 are unavailable; per-dataset window lengths are given only as an average; grasp window centring, the soft-norm constants, and the kinematic normalization are unstated; the article is internally inconsistent about grasp conditions; no executable author code was released. |
| **D — Analytic sensitivity** | **Yes, dominant** | The unconstrained result moves from `t = −1.64` to `t = −5.58` on the resampling unit alone; the skew statistic ranges over `|t| ≈ 2.4–4.9` across condition-fold seeds and `≈ 5.0–6.9` across trial-fold seeds; `|t|` rises to 11–13 at σ = 60–80 ms; the grasp tangling ratio reverses under a (disallowed) raw-unit scaling. |
| **E — Substantial reproduction** | **No** | The qualitative ordering reproduces in both model classes at the animal level for the skew fit and (under trial folds) for both; the published magnitude does not, and the paper-matched unconstrained endpoint fails as implemented. |
| **F — Unresolved** | **Yes, one item** | The tangling `df = 2978` cannot be reconstructed from any stated combination of window, sampling rate, subsampling and condition count. |

---

## 11. Confidence levels

| Conclusion | Confidence | Why |
|---|---|---|
| No major implementation error in the linear-dynamics pipeline | **High** | Two independent code paths agree; reference-data validation passes. |
| No implementation error in the tangling pipeline | **Very high** | Line-by-line transcription agrees to 1.6e−14. |
| PETH construction is faithfully reproducible | **Very high** | Independent rebuild from raw `.mat`, max \|Δ\| ≤ 7.6e−6. |
| The analysis is noise-ceiling-limited and this is the dominant cause of low absolute FVE | **High** | Split-half estimator is standard and the six-split variance is small; conclusion is robust to the estimator's assumptions. |
| The paper's CV holds out conditions, and 35 objects is the headline condition set | **High** | Direct quotation from Figure 1—figure supplement 2, plus the fold-count arithmetic (35/5 = 7, 8/4 = 2) and `df = 16`. |
| The unconstrained failure is an artefact of leave-2-of-8-conditions-out rather than of the data | **Moderate–high** | Demonstrated across 20 seeds and four smoothing levels; the counterfactual scheme is not the paper's, so this is inference about *why* the paper's scheme fails here. |
| The published `t ≈ −19` / `−21` cannot be reached on the released data under the stated preprocessing | **Moderate** | Follows from the noise ceilings and fold variances, but I could not read the paper's own FVE values off Figure 1E–F, so I cannot exclude that the authors' PETHs were materially cleaner for reasons the release does not expose (unit selection being the obvious candidate). |
| Tangling `df = 2978` is unreconstructible | **Moderate–high** | Exhaustive over the plausible integer factorisations; an unstated mask would explain it. |
| The published statistical procedure is pseudoreplicated | **Very high** | Structural; does not depend on any numerical result. |

---

## 12. Exact corrections recommended to the lead agent

**None of these changes the frozen primary numbers. No rerun of the frozen endpoint is required.**

**Must do (interpretation-changing):**

1. **Add the noise-ceiling analysis (§5.1) to the checkpoint** and report the four ceilings
   alongside the four FVE means. Reframe "Serious discrepancy diagnosis" to lead with
   signal-to-noise rather than with unit counts and fold assignments. This is the single most
   important change; without it the checkpoint invites the reader to conclude the pipeline is
   suspect.
2. **Add the animal-level statistics** (`t(2) = −1.59, p = 0.25` skew; `t(2) = −0.95, p = 0.44`
   unconstrained) next to the fold-level ones, with one sentence stating that `df = 16` — in the
   paper and in the reproduction — treats cross-validation folds as independent replicates and
   therefore overstates the evidence relative to the four animals.
3. **Add the resampling-unit sensitivity (§5.3)**, *with* the Figure 1—figure supplement 2
   quotation that settles the question in favour of the implemented scheme. Frame it as: the
   published unconstrained endpoint is not robust to the resampling unit, and the reproduction's
   failure to recover it is traceable to fitting 100 parameters on 6 of 8 reach directions.
4. **Revise the tangling-normalization caveat (§8).** State that "raw physical units" is
   disallowed by `tangleAnalysis.m:134–136` and the header at `:53–57`, add the z-scored control,
   and downgrade the caveat from "materially limits the evidential weight" to "the grasp ordering
   is convention-dependent in a bounded way; it holds under every sanctioned convention."

**Should do (documentation-level):**

5. **Correct the Dataset 6 tangling-kinematics description** and either recompute with joint
   angles (needs a shoulder-origin assumption, since only limb lengths are released) or record
   the Dataset 5 both-ways control (`Q₉₀` 26 284 joint vs 24 529 endpoint) as evidence of
   immateriality. I recommend the latter.
6. **Record §5.4** (the paper's window-selection rule implemented; gains ≤ 0.03, same direction
   for both tasks) as a preserved negative check, so a future reader does not re-litigate it.
7. **Confirm the smoothing SD against the eLife PDF of record** and cite the exact sentence in
   `configs/phase2_core.yaml`. If it is 20 ms, note that the reproduction used 25 ms and that
   the correction widens rather than narrows the discrepancy.
8. **Note the grasp count-interpolation deviation (§6.2)** with its direction of bias, and note
   that `run_phase2_core.py:172` does not exercise the grasp unit-count sensitivity that
   `configs/replication_targets.yaml` specifies (it lives only in
   `scripts/diagnose_linear_dynamics.py`).
9. **Record the σ-sensitivity table (§5.2) as a diagnostic**, with an explicit statement that it
   was not adopted and why.

**Must not do:**

- Do not adopt trial-held-out cross-validation as the primary scheme. The supplement contradicts
  it.
- Do not raise σ toward 60–80 ms. That is target-chasing.
- Do not re-run the frozen endpoint with any of the above substituted in.

---

## 13. How this work can responsibly be presented

**Recommended: a partial reproduction presented within a reproducibility / discrepancy study,
with an explicit statistical-power and analytic-sensitivity component.**

Defensible claims:

- The qualitative contrast reproduces. Rotational and linear dynamics fit reach-task M1 activity
  better than grasp-task M1 activity, in every dataset, under the paper-matched pipeline, at the
  animal level for the skew model.
- The tangling contrast reproduces, robustly for reach and under every sanctioned normalization
  for grasp.
- The published *magnitude* of the central linear-dynamics statistic does not reproduce, and the
  paper-matched unconstrained endpoint fails.
- The released data are noise-limited at the 10 ms derivative scale to a degree that bounds the
  attainable FVE well below what the published statistic implies, and this bound — not any
  identified coding defect — is the leading explanation.
- The inferential procedure used in the paper, and faithfully reproduced here, is
  pseudoreplicated; both the published and the reproduced statistics should be read as
  descriptive effect sizes over four animals.

Claims that must **not** be made:

- That the biological finding is false or unsupported. The direction reproduces everywhere.
- That the reproduction is a successful replication of the central quantitative result.
- That the discrepancy is attributable to author error. Unit identities, exclusion criteria,
  per-dataset windows and fold assignments are unavailable; the article is internally
  inconsistent on one point; none of that establishes error.

**Not applicable:** "successful reproduction"; "not yet scientifically interpretable" (it is
interpretable, subject to the caveats above).

---

## 14. Verification map

Project files and lines cited: `src/neural_population_dynamics/dynamics.py:11–20, 28–31, 45–54,
57–69, 82–119`; `preprocessing.py:11–22, 25–32, 35–54, 75–84, 87–90, 106–136, 139–176`;
`tangling.py:8–52`; `grasp.py:44–73, 76–205, 208–292`; `reach.py:30–43, 46–76, 79–102, 126–221`;
`io.py:19–44`; `scripts/run_phase2_core.py:70–104, 137–143, 171–224, 226–360`;
`configs/phase2_core.yaml`; `configs/replication_targets.yaml`;
`results/tables/linear_dynamics_folds.csv`; `results/tables/linear_dynamics_diagnostics.csv`;
`results/tables/phase2_core_summary.json`; `data/processed/*.npz`.

Primary sources cited: Suresh et al., *eLife* 9:e58848, Materials and methods (jPCA /
linear-dynamics preprocessing, dimensionality, window, cross-validation, FVE equation; tangling
dimensionality, window, kinematics), Figure 1 legend panels E and F, Figure 1—figure supplement 2
legend, Supplementary File 1 Table 1 (`literature/primary_sources/elife-58848-supp1-v2.docx`);
bioRxiv 10.1101/667196v3 full text; Dryad `ReadMe.md`
(`literature/primary_sources/suresh2020_dataset_readme.md`); Churchland lab jPCA distribution
`jPCA.m:112, 141–143, 155–159, 178–219, 300–311`, `skewSymRegress.m:31–74`,
`skewSymLSeval.m:31–48`, `reshapeSkew.m`, `exampleData.mat`; Russo et al.
`tangleAnalysis.m:53–57, 93–116, 130–137, 160–207, 232–284`.

Audit code (outside the project tree, device `~/audit/`): `build_trials.py`,
`build_trials_wide.py`, `build_reach_trials.py`, `build_reach_wide.py`, `analysis.py`,
`check1.py` (cache verification), `check2.py` (noise ceiling), `check3.py` (trial-held-out CV),
`check4.py` (seed and cluster sensitivity), `check5.py` (window-selection rule), `check6.py`
(smoothing sensitivity), `check7.py` (tangling transcription, Dataset 5 kinematic control);
session container: `indep.py` (clean-room linear-dynamics implementation and reference-data
validation).
