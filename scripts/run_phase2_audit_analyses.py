"""Run additive Phase II reliability and resampling-unit analyses on CPU."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import platform
import sys
import time
from dataclasses import asdict
from pathlib import Path

os.environ.setdefault(
    "MPLCONFIGDIR",
    str(Path(__file__).resolve().parents[1] / "data" / "processed" / "matplotlib"),
)
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import psutil
from scipy.stats import ttest_ind

from neural_population_dynamics.dynamics import (
    cross_validated_dynamics,
    fit_skew_symmetric,
    fit_unconstrained,
    forward_difference,
    fraction_variance_explained,
    train_test_dynamics,
)
from neural_population_dynamics.preprocessing import (
    apply_jpca_transform,
    fit_pca,
    kinematic_position_velocity_acceleration,
    prepare_jpca,
    prepare_tangling_state,
    zscore_features,
)
from neural_population_dynamics.reach import (
    build_reach_endpoint_kinematics,
    build_reach_trial_rates,
)
from neural_population_dynamics.resampling import (
    GraspTrialBlock,
    build_grasp_trial_rates,
    grasp_population_mean,
    grasp_split_half_populations,
    grasp_trial_cv_populations,
    reach_population_mean,
    reach_split_half_populations,
    reach_trial_cv_populations,
    split_half_derivative_ceiling,
)
from neural_population_dynamics.tangling import tangling_metric


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "suresh2020"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "results" / "tables"
FIGURES = ROOT / "results" / "figures"
AUDITS = ROOT / "audits"
BASE_SEED = 58848
SEEDS = tuple(BASE_SEED + index for index in range(20))


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"no rows for {path.name}")
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def _load_full_rates(dataset: int) -> np.ndarray:
    if dataset in (1, 2):
        path = PROCESSED / f"dataset{dataset}_grasp_m1_paper_window.npz"
    else:
        count = 76 if dataset == 5 else 107
        path = PROCESSED / f"dataset{dataset}_reach_n{count}_paper_window.npz"
    if not path.exists():
        raise FileNotFoundError(f"run scripts/run_phase2_core.py first: {path}")
    with np.load(path, allow_pickle=False) as saved:
        return saved["rates"].astype(float)


def _load_or_build_grasp_trials(dataset: int) -> list[GraspTrialBlock]:
    cache = PROCESSED / f"dataset{dataset}_grasp_m1_trials_25ms.npz"
    if cache.exists():
        with np.load(cache, allow_pickle=False) as saved:
            count = int(saved["block_count"])
            return [
                GraspTrialBlock(
                    source_file=str(saved[f"source_{index}"]),
                    session_number=int(saved[f"session_{index}"]),
                    rates=saved[f"rates_{index}"],
                    condition_ids=saved[f"labels_{index}"],
                )
                for index in range(count)
            ]
    paths = sorted(RAW.glob(f"Dataset{dataset}_*_GraspDataSequentialRecording.mat"))
    blocks, grid = build_grasp_trial_rates(paths, n_clusters=None)
    payload: dict[str, np.ndarray | int | str] = {
        "block_count": len(blocks),
        "grid": grid,
    }
    for index, block in enumerate(blocks):
        payload[f"source_{index}"] = block.source_file
        payload[f"session_{index}"] = block.session_number
        payload[f"rates_{index}"] = block.rates
        payload[f"labels_{index}"] = block.condition_ids
    np.savez_compressed(cache, **payload)
    return blocks


def _load_or_build_reach_trials(dataset: int) -> list[np.ndarray]:
    count = 76 if dataset == 5 else 107
    cache = PROCESSED / f"dataset{dataset}_reach_n{count}_trials_25ms.npz"
    if cache.exists():
        with np.load(cache, allow_pickle=False) as saved:
            return [saved[f"condition_{index}"] for index in range(8)]
    [path] = list(RAW.glob(f"Dataset{dataset}_*_ReachDataSimultaneousRecording.mat"))
    trials, grid, names = build_reach_trial_rates(path, reported_unit_count=count)
    payload: dict[str, np.ndarray] = {"grid": grid, "unit_names": np.asarray(names)}
    payload.update({f"condition_{index}": values for index, values in enumerate(trials)})
    np.savez_compressed(cache, **payload)
    return trials


def _in_sample_fve(states: np.ndarray) -> tuple[float, float]:
    x, dx = forward_difference(states)
    x = x.reshape(-1, x.shape[-1])
    dx = dx.reshape(-1, dx.shape[-1])
    skew = fit_skew_symmetric(x, dx)
    full = fit_unconstrained(x, dx)
    return (
        fraction_variance_explained(dx, x @ skew.T),
        fraction_variance_explained(dx, x @ full.T),
    )


def _group_comparison(rows: list[dict], field: str) -> dict:
    grasp = np.asarray([row[field] for row in rows if row["task"] == "grasp"])
    reach = np.asarray([row[field] for row in rows if row["task"] == "reach"])
    test = ttest_ind(grasp, reach, equal_var=True)
    return {
        "grasp_mean": float(grasp.mean()),
        "reach_mean": float(reach.mean()),
        "t_grasp_minus_reach": float(test.statistic),
        "df": int(grasp.size + reach.size - 2),
        "p_two_sided": float(test.pvalue),
    }


def _tangling(states: np.ndarray) -> np.ndarray:
    return tangling_metric(states, sampling_interval_s=0.01, alpha=0.1, time_step=2)


def _additive_tangling_controls() -> list[dict]:
    rows: list[dict] = []
    saved_q = np.load(PROCESSED / "phase2_tangling_values.npz", allow_pickle=False)
    for dataset in (1, 2):
        with np.load(
            PROCESSED / f"dataset{dataset}_grasp_kinematics_tangling_window.npz",
            allow_pickle=False,
        ) as saved:
            kinematic = saved["state"].astype(float)
        standardized, _, _ = zscore_features(kinematic)
        state, _ = fit_pca(standardized, min(20, standardized.shape[-1]))
        q_kin = _tangling(state)
        q_m1 = saved_q[f"Dataset{dataset}_m1"]
        rows.append(
            {
                "dataset": f"Dataset{dataset}",
                "task": "grasp",
                "control": "kinematics z-score before PCA",
                "m1_q90": float(np.quantile(q_m1, 0.9)),
                "kinematic_q90": float(np.quantile(q_kin, 0.9)),
                "mean_log_m1_over_kinematic": float(np.mean(np.log(q_m1 / q_kin))),
            }
        )
    [path] = list(RAW.glob("Dataset5_*_ReachDataSimultaneousRecording.mat"))
    endpoint, _ = build_reach_endpoint_kinematics(path)
    endpoint_state = kinematic_position_velocity_acceleration(endpoint, 100.0)[:, 15:45, :]
    endpoint_state, _ = prepare_tangling_state(
        endpoint_state, n_components=6, normalization_offset=0.0
    )
    q_endpoint = _tangling(endpoint_state)
    q_m1 = saved_q["Dataset5_m1"]
    rows.append(
        {
            "dataset": "Dataset5",
            "task": "reach",
            "control": "endpoint x/y instead of reported joint angles",
            "m1_q90": float(np.quantile(q_m1, 0.9)),
            "kinematic_q90": float(np.quantile(q_endpoint, 0.9)),
            "mean_log_m1_over_kinematic": float(np.mean(np.log(q_m1 / q_endpoint))),
        }
    )
    saved_q.close()
    return rows


def _make_figures(
    noise_summary: list[dict], scheme_rows: list[dict], animal_rows: list[dict]
) -> None:
    plt.style.use("seaborn-v0_8-whitegrid")
    datasets = [row["dataset"] for row in noise_summary]
    ceilings = np.asarray([row["ceiling_mean"] for row in noise_summary])
    errors = np.asarray([row["ceiling_sd"] for row in noise_summary])
    skew = np.asarray([row["in_sample_skew_fve"] for row in noise_summary])
    full = np.asarray([row["in_sample_unconstrained_fve"] for row in noise_summary])
    x = np.arange(len(datasets))
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.bar(x - 0.23, ceilings, 0.3, yerr=errors, label="derivative reliability", color="#7a9e9f")
    ax.bar(x + 0.08, skew, 0.3, label="in-sample skew FVE", color="#d17b49")
    ax.scatter(x + 0.23, full, marker="D", color="#3d5a80", label="in-sample unconstrained FVE")
    ax.set_xticks(x, datasets)
    ax.set_ylabel("fraction")
    ax.set_ylim(0, 0.8)
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Derivative reliability and fitted FVE")
    fig.tight_layout()
    fig.savefig(FIGURES / "phase2_derivative_reliability.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.9), sharey=True)
    for axis, model in zip(axes, ("skew_fve", "unconstrained_fve")):
        for scheme, color in (("condition", "#3d5a80"), ("trial", "#d17b49")):
            values = [
                row["t_grasp_minus_reach"]
                for row in scheme_rows
                if row["scheme"] == scheme and row["model"] == model
            ]
            axis.scatter(range(len(values)), values, s=18, alpha=0.8, label=scheme, color=color)
        axis.axhline(-5, color="black", linestyle="--", linewidth=1)
        axis.set_title("skew-symmetric" if model == "skew_fve" else "unconstrained")
        axis.set_xlabel("prespecified seed index")
    axes[0].set_ylabel("fold-level t (grasp − reach)")
    axes[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES / "phase2_cv_unit_sensitivity.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.9), sharey=True)
    for axis, model in zip(axes, ("skew_fve", "unconstrained_fve")):
        selected = [row for row in animal_rows if row["model"] == model]
        for task, marker, color in (("grasp", "o", "#d17b49"), ("reach", "s", "#3d5a80")):
            values = [row["mean_fve"] for row in selected if row["task"] == task]
            axis.scatter([task] * len(values), values, marker=marker, s=55, color=color)
        axis.set_title("skew-symmetric" if model == "skew_fve" else "unconstrained")
    axes[0].set_ylabel("mean condition-held-out FVE per animal")
    fig.tight_layout()
    fig.savefig(FIGURES / "phase2_animal_level_fve.png", dpi=180)
    plt.close(fig)


def main() -> None:
    started = time.time()
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    for directory in (PROCESSED, TABLES, FIGURES, AUDITS):
        directory.mkdir(parents=True, exist_ok=True)

    trial_objects: dict[int, list[GraspTrialBlock] | list[np.ndarray]] = {}
    full_states: dict[int, np.ndarray] = {}
    transforms: dict[int, dict[str, np.ndarray]] = {}
    consistency_rows: list[dict] = []
    for dataset in (1, 2, 5, 6):
        trials = (
            _load_or_build_grasp_trials(dataset)
            if dataset in (1, 2)
            else _load_or_build_reach_trials(dataset)
        )
        trial_objects[dataset] = trials
        reconstructed = (
            grasp_population_mean(trials)  # type: ignore[arg-type]
            if dataset in (1, 2)
            else reach_population_mean(trials)  # type: ignore[arg-type]
        )
        full_rates = _load_full_rates(dataset)
        consistency_rows.append(
            {
                "dataset": f"Dataset{dataset}",
                "max_abs_rate_difference_hz": float(np.max(np.abs(reconstructed - full_rates))),
                "mean_abs_rate_difference_hz": float(np.mean(np.abs(reconstructed - full_rates))),
            }
        )
        states, transform = prepare_jpca(full_rates, n_components=10, normalization_offset=10.0)
        full_states[dataset] = states
        transforms[dataset] = transform
        print(f"loaded trial-resolved data: Dataset{dataset}", flush=True)

    noise_rows: list[dict] = []
    noise_summary: list[dict] = []
    for dataset in (1, 2, 5, 6):
        for seed in SEEDS:
            if dataset in (1, 2):
                half_a, half_b = grasp_split_half_populations(
                    trial_objects[dataset], seed=seed  # type: ignore[arg-type]
                )
            else:
                half_a, half_b = reach_split_half_populations(
                    trial_objects[dataset], seed=seed  # type: ignore[arg-type]
                )
            state_a = apply_jpca_transform(half_a, transforms[dataset])
            state_b = apply_jpca_transform(half_b, transforms[dataset])
            estimate = split_half_derivative_ceiling(state_a, state_b)
            noise_rows.append(
                {"dataset": f"Dataset{dataset}", "seed": seed, **asdict(estimate)}
            )
        values = np.asarray(
            [row["ceiling"] for row in noise_rows if row["dataset"] == f"Dataset{dataset}"]
        )
        skew, full = _in_sample_fve(full_states[dataset])
        noise_summary.append(
            {
                "dataset": f"Dataset{dataset}",
                "task": "grasp" if dataset in (1, 2) else "reach",
                "splits": len(SEEDS),
                "ceiling_mean": float(values.mean()),
                "ceiling_sd": float(values.std(ddof=1)),
                "ceiling_min": float(values.min()),
                "ceiling_max": float(values.max()),
                "in_sample_skew_fve": skew,
                "in_sample_unconstrained_fve": full,
                "skew_fve_over_mean_ceiling": float(skew / values.mean()),
                "unconstrained_fve_over_mean_ceiling": float(full / values.mean()),
            }
        )
        print(f"completed derivative reliability: Dataset{dataset}", flush=True)

    condition_fold_rows: list[dict] = []
    trial_fold_rows: list[dict] = []
    scheme_rows: list[dict] = []
    for seed in SEEDS:
        condition_seed_rows: list[dict] = []
        trial_seed_rows: list[dict] = []
        for dataset in (1, 2, 5, 6):
            task = "grasp" if dataset in (1, 2) else "reach"
            splits = 5 if task == "grasp" else 4
            for outcome in cross_validated_dynamics(
                full_states[dataset], n_splits=splits, seed=seed
            ):
                row = {
                    "seed": seed,
                    "dataset": f"Dataset{dataset}",
                    "task": task,
                    "fold": outcome.fold,
                    **asdict(outcome),
                }
                row["test_conditions"] = " ".join(map(str, row["test_conditions"]))
                condition_fold_rows.append(row)
                condition_seed_rows.append(row)
            populations = (
                grasp_trial_cv_populations(
                    trial_objects[dataset], n_splits=splits, seed=seed  # type: ignore[arg-type]
                )
                if task == "grasp"
                else reach_trial_cv_populations(
                    trial_objects[dataset], n_splits=splits, seed=seed  # type: ignore[arg-type]
                )
            )
            for fold, (train_rates, test_rates) in enumerate(populations):
                train_states, train_transform = prepare_jpca(
                    train_rates, n_components=10, normalization_offset=10.0
                )
                test_states = apply_jpca_transform(test_rates, train_transform)
                outcome = train_test_dynamics(train_states, test_states)
                row = {
                    "seed": seed,
                    "dataset": f"Dataset{dataset}",
                    "task": task,
                    "fold": fold,
                    **asdict(outcome),
                }
                trial_fold_rows.append(row)
                trial_seed_rows.append(row)
        for scheme, rows in (("condition", condition_seed_rows), ("trial", trial_seed_rows)):
            for model in ("skew_fve", "unconstrained_fve"):
                scheme_rows.append(
                    {"scheme": scheme, "seed": seed, "model": model, **_group_comparison(rows, model)}
                )
        print(f"completed CV sensitivity seed {seed}", flush=True)

    primary_condition = [row for row in condition_fold_rows if row["seed"] == BASE_SEED]
    animal_rows: list[dict] = []
    animal_tests: list[dict] = []
    for model in ("skew_fve", "unconstrained_fve"):
        for dataset in (1, 2, 5, 6):
            selected = [
                row[model]
                for row in primary_condition
                if row["dataset"] == f"Dataset{dataset}"
            ]
            animal_rows.append(
                {
                    "dataset": f"Dataset{dataset}",
                    "task": "grasp" if dataset in (1, 2) else "reach",
                    "model": model,
                    "folds": len(selected),
                    "mean_fve": float(np.mean(selected)),
                }
            )
        grasp = np.asarray(
            [row["mean_fve"] for row in animal_rows if row["model"] == model and row["task"] == "grasp"]
        )
        reach = np.asarray(
            [row["mean_fve"] for row in animal_rows if row["model"] == model and row["task"] == "reach"]
        )
        test = ttest_ind(grasp, reach, equal_var=True)
        animal_tests.append(
            {
                "model": model,
                "grasp_mean": float(grasp.mean()),
                "reach_mean": float(reach.mean()),
                "mean_difference_grasp_minus_reach": float(grasp.mean() - reach.mean()),
                "t_grasp_minus_reach": float(test.statistic),
                "df": 2,
                "p_two_sided": float(test.pvalue),
                "interpretation": "descriptive only; n=2 animals per task and task is confounded with animal",
            }
        )

    tangling_controls = _additive_tangling_controls()
    _write_csv(TABLES / "trial_rate_reconstruction_check.csv", consistency_rows)
    _write_csv(TABLES / "derivative_noise_ceiling_splits.csv", noise_rows)
    _write_csv(TABLES / "derivative_noise_ceiling_summary.csv", noise_summary)
    _write_csv(TABLES / "condition_cv_seed_folds.csv", condition_fold_rows)
    _write_csv(TABLES / "trial_cv_seed_folds.csv", trial_fold_rows)
    _write_csv(TABLES / "cv_scheme_sensitivity.csv", scheme_rows)
    _write_csv(TABLES / "animal_level_fve.csv", animal_rows)
    _write_csv(TABLES / "animal_level_tests.csv", animal_tests)
    _write_csv(TABLES / "tangling_additive_controls.csv", tangling_controls)
    _make_figures(noise_summary, scheme_rows, animal_rows)

    summary = {
        "seeds": list(SEEDS),
        "trial_rate_reconstruction": consistency_rows,
        "derivative_noise_ceiling": noise_summary,
        "primary_condition_cv": {
            model: _group_comparison(primary_condition, model)
            for model in ("skew_fve", "unconstrained_fve")
        },
        "cv_scheme_sensitivity": {
            scheme: {
                model: {
                    "median_t": float(np.median([row["t_grasp_minus_reach"] for row in scheme_rows if row["scheme"] == scheme and row["model"] == model])),
                    "min_t": float(np.min([row["t_grasp_minus_reach"] for row in scheme_rows if row["scheme"] == scheme and row["model"] == model])),
                    "max_t": float(np.max([row["t_grasp_minus_reach"] for row in scheme_rows if row["scheme"] == scheme and row["model"] == model])),
                    "fraction_abs_t_at_least_5": float(np.mean([abs(row["t_grasp_minus_reach"]) >= 5 for row in scheme_rows if row["scheme"] == scheme and row["model"] == model])),
                }
                for model in ("skew_fve", "unconstrained_fve")
            }
            for scheme in ("condition", "trial")
        },
        "animal_level_tests": animal_tests,
        "tangling_controls": tangling_controls,
        "paid_compute_inr": 0,
    }
    summary_path = TABLES / "phase2_audit_additions_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    output_paths = [
        TABLES / "trial_rate_reconstruction_check.csv",
        TABLES / "derivative_noise_ceiling_splits.csv",
        TABLES / "derivative_noise_ceiling_summary.csv",
        TABLES / "condition_cv_seed_folds.csv",
        TABLES / "trial_cv_seed_folds.csv",
        TABLES / "cv_scheme_sensitivity.csv",
        TABLES / "animal_level_fve.csv",
        TABLES / "animal_level_tests.csv",
        TABLES / "tangling_additive_controls.csv",
        FIGURES / "phase2_derivative_reliability.png",
        FIGURES / "phase2_cv_unit_sensitivity.png",
        FIGURES / "phase2_animal_level_fve.png",
        summary_path,
    ]
    audit = {
        "command": "python scripts/run_phase2_audit_analyses.py",
        "started_unix": started,
        "finished_unix": time.time(),
        "elapsed_seconds": time.time() - started,
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "peak_working_set_bytes": int(psutil.Process().memory_info().peak_wset),
        "script_sha256": _sha256(Path(__file__)),
        "outputs": {str(path.relative_to(ROOT)): _sha256(path) for path in output_paths},
        "paid_compute_inr": 0,
    }
    (AUDITS / "phase2_audit_additions_run.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    main()
