"""Run the frozen CPU-only Phase II linear-dynamics and tangling analyses."""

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

import numpy as np
import psutil
from scipy.stats import ttest_ind

from neural_population_dynamics.dynamics import cross_validated_dynamics
from neural_population_dynamics.grasp import (
    build_sequential_grasp_kinematics,
    build_sequential_grasp_population,
)
from neural_population_dynamics.preprocessing import (
    kinematic_position_velocity_acceleration,
    prepare_jpca,
    prepare_tangling_state,
)
from neural_population_dynamics.reach import build_reach_population
from neural_population_dynamics.tangling import tangling_metric


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "suresh2020"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "results" / "tables"
AUDITS = ROOT / "audits"
SEED = 58848


def _jsonable(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (np.integer, np.floating)):
        return value.item()
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, tuple):
        return [_jsonable(item) for item in value]
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_jsonable(item) for item in value]
    return value


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _save_cache(path: Path, **arrays) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def _load_or_build_grasp(dataset: int, area: str = "M1"):
    cache = PROCESSED / f"dataset{dataset}_grasp_{area.lower()}_paper_window.npz"
    if cache.exists():
        saved = np.load(cache, allow_pickle=False)
        return saved["rates"], saved["grid"], json.loads(str(saved["record"]))
    paths = sorted(RAW.glob(f"Dataset{dataset}_*_GraspDataSequentialRecording.mat"))
    rates, _, grid, record = build_sequential_grasp_population(
        paths,
        neural_area=area,
        alignment_event="MaxApp",
        window_start_s=-0.35,
        window_stop_s=0.35,
        smoothing_sigma_ms=25.0,
        n_clusters=None,
    )
    record_dict = record.to_dict()
    _save_cache(cache, rates=rates.astype(np.float32), grid=grid, record=json.dumps(record_dict))
    return rates, grid, record_dict


def _load_or_build_grasp_kinematics(dataset: int):
    cache = PROCESSED / f"dataset{dataset}_grasp_kinematics_tangling_window.npz"
    if cache.exists():
        saved = np.load(cache, allow_pickle=False)
        return saved["state"], saved["grid"]
    paths = sorted(RAW.glob(f"Dataset{dataset}_*_GraspDataSequentialRecording.mat"))
    state, grid, _ = build_sequential_grasp_kinematics(
        paths,
        alignment_event="MaxApp",
        window_start_s=-0.2,
        window_stop_s=0.1,
        n_clusters=None,
    )
    _save_cache(cache, state=state.astype(np.float32), grid=grid)
    return state, grid


def _load_or_build_reach(dataset: int, reported_unit_count: int | None):
    label = f"n{reported_unit_count}" if reported_unit_count is not None else "all"
    cache = PROCESSED / f"dataset{dataset}_reach_{label}_paper_window.npz"
    if cache.exists():
        saved = np.load(cache, allow_pickle=False)
        return (
            saved["rates"],
            saved["kinematics"],
            saved["grid"],
            json.loads(str(saved["record"])),
        )
    [path] = list(RAW.glob(f"Dataset{dataset}_*_ReachDataSimultaneousRecording.mat"))
    rates, kinematics, grid, record = build_reach_population(
        path,
        reported_unit_count=reported_unit_count,
        window_start_s=-0.35,
        window_stop_s=0.35,
        smoothing_sigma_ms=25.0,
    )
    record_dict = record.to_dict()
    _save_cache(
        cache,
        rates=rates.astype(np.float32),
        kinematics=kinematics.astype(np.float32),
        grid=grid,
        record=json.dumps(record_dict),
    )
    return rates, kinematics, grid, record_dict


def _fold_rows(dataset: str, task: str, selection: str, states: np.ndarray, splits: int):
    rows = []
    for result in cross_validated_dynamics(states, n_splits=splits, seed=SEED):
        row = asdict(result)
        row.update(dataset=dataset, task=task, unit_selection=selection)
        rows.append(row)
    return rows


def _summary(values: np.ndarray) -> dict[str, float | int]:
    return {
        "n": int(values.size),
        "mean": float(np.mean(values)),
        "median": float(np.median(values)),
        "q90": float(np.quantile(values, 0.9)),
    }


def _tangling(states: np.ndarray) -> np.ndarray:
    return tangling_metric(states, sampling_interval_s=0.01, alpha=0.1, time_step=2)


def main() -> None:
    started = time.time()
    os.environ.setdefault("OMP_NUM_THREADS", "4")
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
    os.environ.setdefault("MKL_NUM_THREADS", "4")
    for directory in (PROCESSED, TABLES, AUDITS):
        directory.mkdir(parents=True, exist_ok=True)

    fold_rows: list[dict] = []
    records: dict[str, dict] = {}
    prepared: dict[str, np.ndarray] = {}

    for dataset in (1, 2):
        rates, _, record = _load_or_build_grasp(dataset, "M1")
        states, transform = prepare_jpca(rates, n_components=10, normalization_offset=10.0)
        key = f"Dataset{dataset}"
        prepared[key] = states
        records[key] = {
            "build": record,
            "pca_variance_10": float(np.sum(transform["explained_variance_ratio"])),
        }
        fold_rows.extend(_fold_rows(key, "grasp", "all released M1", states, 5))
        print(f"completed linear dynamics: {key}", flush=True)

    reach_kinematics: dict[str, np.ndarray] = {}
    for dataset, count in ((5, 76), (6, 107)):
        key = f"Dataset{dataset}"
        for label, selected_count in (("Methods-count matched", count), ("all released M1", None)):
            rates, kinematics, _, record = _load_or_build_reach(dataset, selected_count)
            states, transform = prepare_jpca(rates, n_components=10, normalization_offset=10.0)
            if selected_count == count:
                prepared[key] = states
                reach_kinematics[key] = kinematics
                records[key] = {
                    "build": record,
                    "pca_variance_10": float(np.sum(transform["explained_variance_ratio"])),
                }
            fold_rows.extend(_fold_rows(key, "reach", label, states, 4))
        print(f"completed linear dynamics: {key}", flush=True)

    fieldnames = [
        "dataset", "task", "unit_selection", "fold", "test_conditions",
        "skew_fve", "unconstrained_fve", "skew_fve_uncentered",
        "unconstrained_fve_uncentered",
    ]
    with (TABLES / "linear_dynamics_folds.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        for row in fold_rows:
            row = row.copy()
            row["test_conditions"] = " ".join(map(str, row["test_conditions"]))
            writer.writerow(row)

    primary = [row for row in fold_rows if row["unit_selection"] != "all released M1" or row["task"] == "grasp"]
    comparisons = {}
    for field in ("skew_fve", "unconstrained_fve", "skew_fve_uncentered", "unconstrained_fve_uncentered"):
        grasp = np.asarray([row[field] for row in primary if row["task"] == "grasp"])
        reach = np.asarray([row[field] for row in primary if row["task"] == "reach"])
        test = ttest_ind(grasp, reach, equal_var=True)
        comparisons[field] = {
            "grasp_mean": float(grasp.mean()),
            "reach_mean": float(reach.mean()),
            "t_grasp_minus_reach": float(test.statistic),
            "df": int(grasp.size + reach.size - 2),
            "p_two_sided": float(test.pvalue),
        }

    tangling_rows = []
    tangling_sensitivity_rows = []
    tangling_arrays: dict[str, np.ndarray] = {}
    for dataset in (1, 2):
        key = f"Dataset{dataset}"
        neural_rates, _, _ = _load_or_build_grasp(dataset, "M1")
        sensory_rates, _, sensory_record = _load_or_build_grasp(dataset, "S1")
        kin_state, _ = _load_or_build_grasp_kinematics(dataset)
        crop = slice(15, 45)
        neural_state, _ = prepare_tangling_state(
            neural_rates[:, crop, :], n_components=20, normalization_offset=5.0
        )
        sensory_state, _ = prepare_tangling_state(
            sensory_rates[:, crop, :], n_components=20, normalization_offset=5.0
        )
        kin_state, _ = prepare_tangling_state(
            kin_state, n_components=20, normalization_offset=0.0
        )
        q_m1, q_s1, q_kin = _tangling(neural_state), _tangling(sensory_state), _tangling(kin_state)
        tangling_arrays[f"{key}_m1"] = q_m1
        tangling_arrays[f"{key}_s1"] = q_s1
        tangling_arrays[f"{key}_kinematics"] = q_kin
        records[key]["sensory_build"] = sensory_record
        for signal, values in (("M1", q_m1), ("SCx", q_s1), ("kinematics", q_kin)):
            tangling_rows.append({"dataset": key, "task": "grasp", "signal": signal, **_summary(values)})
        raw_kin_state, _ = prepare_tangling_state(
            _load_or_build_grasp_kinematics(dataset)[0],
            n_components=20,
            normalization_offset=None,
        )
        soft_kin_state, _ = prepare_tangling_state(
            _load_or_build_grasp_kinematics(dataset)[0],
            n_components=20,
            normalization_offset=5.0,
        )
        for label, values in (
            ("range scaling (offset 0; primary)", q_kin),
            ("raw physical units", _tangling(raw_kin_state)),
            ("range plus 5", _tangling(soft_kin_state)),
        ):
            tangling_sensitivity_rows.append(
                {
                    "dataset": key,
                    "task": "grasp",
                    "kinematic_normalization": label,
                    "m1_q90": float(np.quantile(q_m1, 0.9)),
                    "kinematic_q90": float(np.quantile(values, 0.9)),
                    "mean_log_m1_over_kinematic": float(np.mean(np.log(q_m1 / values))),
                }
            )
        print(f"completed tangling: {key}", flush=True)

    for dataset in (5, 6):
        key = f"Dataset{dataset}"
        rates, kinematics, _, _ = _load_or_build_reach(dataset, 76 if dataset == 5 else 107)
        crop = slice(15, 45)
        neural_state, _ = prepare_tangling_state(
            rates[:, crop, :], n_components=6, normalization_offset=5.0
        )
        # Two pad samples prevent edge derivatives from entering the analysis window.
        kinematic_wide = kinematic_position_velocity_acceleration(kinematics, 100.0)
        kin_state, _ = prepare_tangling_state(
            kinematic_wide[:, crop, :], n_components=6, normalization_offset=0.0
        )
        q_m1, q_kin = _tangling(neural_state), _tangling(kin_state)
        tangling_arrays[f"{key}_m1"] = q_m1
        tangling_arrays[f"{key}_kinematics"] = q_kin
        for signal, values in (("M1", q_m1), ("kinematics", q_kin)):
            tangling_rows.append({"dataset": key, "task": "reach", "signal": signal, **_summary(values)})
        raw_kin_state, _ = prepare_tangling_state(
            kinematic_wide[:, crop, :], n_components=6, normalization_offset=None
        )
        soft_kin_state, _ = prepare_tangling_state(
            kinematic_wide[:, crop, :], n_components=6, normalization_offset=5.0
        )
        for label, values in (
            ("range scaling (offset 0; primary)", q_kin),
            ("raw physical units", _tangling(raw_kin_state)),
            ("range plus 5", _tangling(soft_kin_state)),
        ):
            tangling_sensitivity_rows.append(
                {
                    "dataset": key,
                    "task": "reach",
                    "kinematic_normalization": label,
                    "m1_q90": float(np.quantile(q_m1, 0.9)),
                    "kinematic_q90": float(np.quantile(values, 0.9)),
                    "mean_log_m1_over_kinematic": float(np.mean(np.log(q_m1 / values))),
                }
            )
        print(f"completed tangling: {key}", flush=True)

    with (TABLES / "tangling_summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=["dataset", "task", "signal", "n", "mean", "median", "q90"])
        writer.writeheader()
        writer.writerows(tangling_rows)
    with (TABLES / "tangling_normalization_sensitivity.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "dataset", "task", "kinematic_normalization", "m1_q90",
                "kinematic_q90", "mean_log_m1_over_kinematic",
            ],
        )
        writer.writeheader()
        writer.writerows(tangling_sensitivity_rows)
    np.savez_compressed(PROCESSED / "phase2_tangling_values.npz", **tangling_arrays)

    grasp_log_m1_kin = np.concatenate([
        np.log(tangling_arrays[f"Dataset{dataset}_m1"] / tangling_arrays[f"Dataset{dataset}_kinematics"])
        for dataset in (1, 2)
    ])
    reach_log_m1_kin = np.concatenate([
        np.log(tangling_arrays[f"Dataset{dataset}_m1"] / tangling_arrays[f"Dataset{dataset}_kinematics"])
        for dataset in (5, 6)
    ])
    grasp_log_m1_s1 = np.concatenate([
        np.log(tangling_arrays[f"Dataset{dataset}_m1"] / tangling_arrays[f"Dataset{dataset}_s1"])
        for dataset in (1, 2)
    ])
    tangling_comparisons = {}
    for label, left, right in (
        ("reach_m1_to_kin_vs_grasp_m1_to_kin", reach_log_m1_kin, grasp_log_m1_kin),
        ("reach_m1_to_kin_vs_grasp_m1_to_scx", reach_log_m1_kin, grasp_log_m1_s1),
    ):
        test = ttest_ind(left, right, equal_var=True)
        tangling_comparisons[label] = {
            "left_mean_log_ratio": float(left.mean()),
            "right_mean_log_ratio": float(right.mean()),
            "t_left_minus_right": float(test.statistic),
            "df": int(left.size + right.size - 2),
            "p_two_sided": float(test.pvalue),
        }

    summary = {
        "protocol": "configs/replication_targets.yaml",
        "random_seed": SEED,
        "linear_dynamics": comparisons,
        "tangling": tangling_comparisons,
        "dataset_records": records,
        "elapsed_seconds": time.time() - started,
    }
    (TABLES / "phase2_core_summary.json").write_text(
        json.dumps(_jsonable(summary), indent=2) + "\n", encoding="utf-8"
    )
    audit = {
        "started_unix": started,
        "finished_unix": time.time(),
        "command": "python scripts/run_phase2_core.py",
        "python": sys.version,
        "platform": platform.platform(),
        "cpu_count_logical": os.cpu_count(),
        "peak_working_set_bytes": int(psutil.Process().memory_info().peak_wset),
        "raw_data_bytes": int(sum(path.stat().st_size for path in RAW.glob("*") if path.is_file())),
        "processed_cache_bytes": int(
            sum(path.stat().st_size for path in PROCESSED.glob("*") if path.is_file())
        ),
        "script_sha256": _sha256(Path(__file__)),
        "outputs": {
            str(path.relative_to(ROOT)): _sha256(path)
            for path in (
                TABLES / "linear_dynamics_folds.csv",
                TABLES / "tangling_summary.csv",
                TABLES / "tangling_normalization_sensitivity.csv",
                TABLES / "phase2_core_summary.json",
            )
        },
        "paid_compute_inr": 0,
    }
    (AUDITS / "phase2_core_run.json").write_text(
        json.dumps(audit, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary["linear_dynamics"], indent=2), flush=True)
    print(json.dumps(summary["tangling"], indent=2), flush=True)


if __name__ == "__main__":
    main()
