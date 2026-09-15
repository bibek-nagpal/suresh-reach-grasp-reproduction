"""Prespecified diagnosis of condition, unit-count, and fold-split ambiguities."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import ttest_ind

from neural_population_dynamics.dynamics import cross_validated_dynamics
from neural_population_dynamics.grasp import build_sequential_grasp_population
from neural_population_dynamics.preprocessing import prepare_jpca


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "suresh2020"
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "results" / "tables"
BASE_SEED = 58848


def _grasp_rates(dataset: int, clusters: int | None) -> np.ndarray:
    label = "35objects" if clusters is None else f"{clusters}ward"
    cache = PROCESSED / f"dataset{dataset}_grasp_m1_{label}_paper_window.npz"
    if cache.exists():
        return np.load(cache, allow_pickle=False)["rates"]
    paths = sorted(RAW.glob(f"Dataset{dataset}_*_GraspDataSequentialRecording.mat"))
    rates, _, grid, record = build_sequential_grasp_population(
        paths,
        neural_area="M1",
        alignment_event="MaxApp",
        window_start_s=-0.35,
        window_stop_s=0.35,
        smoothing_sigma_ms=25.0,
        n_clusters=clusters,
    )
    np.savez_compressed(
        cache,
        rates=rates.astype(np.float32),
        grid=grid,
        record=json.dumps(record.to_dict()),
    )
    return rates


def _count_match(rates: np.ndarray, count: int) -> np.ndarray:
    mean_rates = np.mean(rates, axis=(0, 1))
    selected = np.sort(np.argsort(mean_rates, kind="stable")[-count:])
    return rates[:, :, selected]


def _states(rates: np.ndarray) -> np.ndarray:
    return prepare_jpca(rates, n_components=10, normalization_offset=10.0)[0]


def _means(states: np.ndarray, splits: int, seed: int) -> tuple[float, float]:
    folds = cross_validated_dynamics(states, n_splits=splits, seed=seed)
    return (
        float(np.mean([fold.skew_fve for fold in folds])),
        float(np.mean([fold.unconstrained_fve for fold in folds])),
    )


def main() -> None:
    TABLES.mkdir(parents=True, exist_ok=True)
    reach_rows = list(csv.DictReader((TABLES / "linear_dynamics_folds.csv").open(encoding="utf-8")))
    reach_by_dataset = {
        dataset: [
            row for row in reach_rows
            if row["dataset"] == dataset and row["unit_selection"] == "Methods-count matched"
        ]
        for dataset in ("Dataset5", "Dataset6")
    }
    reach_states = {}
    for dataset, count in ((5, 76), (6, 107)):
        cached = np.load(
            PROCESSED / f"dataset{dataset}_reach_n{count}_paper_window.npz",
            allow_pickle=False,
        )
        reach_states[dataset] = _states(cached["rates"])

    specifications = []
    for clusters, condition_label in ((None, "35 individual objects"), (8, "8 Ward clusters")):
        for count_matched in (False, True):
            states_by_dataset = {}
            for dataset, reported_count in ((1, 58), (2, 53)):
                rates = _grasp_rates(dataset, clusters)
                if count_matched:
                    rates = _count_match(rates, reported_count)
                states_by_dataset[dataset] = _states(rates)
            specifications.append(
                {
                    "condition_label": condition_label,
                    "unit_label": "Methods-count matched" if count_matched else "all released M1",
                    "splits": 5,
                    "states": states_by_dataset,
                }
            )
    # The supplement explicitly describes this one as leave-one-cluster-out.
    specifications.append(
        {
            "condition_label": "8 Ward clusters",
            "unit_label": "all released M1",
            "splits": 8,
            "states": {dataset: _states(_grasp_rates(dataset, 8)) for dataset in (1, 2)},
        }
    )

    output_rows = []
    seed_summaries = []
    for spec in specifications:
        grasp_folds = []
        reach_folds = []
        animal_means = {}
        for dataset, states in spec["states"].items():
            folds = cross_validated_dynamics(states, n_splits=spec["splits"], seed=BASE_SEED)
            grasp_folds.extend(folds)
            animal_means[f"Dataset{dataset}"] = {
                "skew": float(np.mean([fold.skew_fve for fold in folds])),
                "unconstrained": float(np.mean([fold.unconstrained_fve for fold in folds])),
            }
        for dataset, states in reach_states.items():
            reach_folds.extend(cross_validated_dynamics(states, n_splits=4, seed=BASE_SEED))
        for model, field in (("skew", "skew_fve"), ("unconstrained", "unconstrained_fve")):
            grasp_values = np.asarray([getattr(fold, field) for fold in grasp_folds])
            reach_values = np.asarray([getattr(fold, field) for fold in reach_folds])
            test = ttest_ind(grasp_values, reach_values, equal_var=True)
            output_rows.append(
                {
                    "conditions": spec["condition_label"],
                    "grasp_unit_selection": spec["unit_label"],
                    "grasp_splits": spec["splits"],
                    "model": model,
                    "grasp_mean": float(grasp_values.mean()),
                    "reach_mean": float(reach_values.mean()),
                    "t_grasp_minus_reach": float(test.statistic),
                    "df": int(grasp_values.size + reach_values.size - 2),
                    "p_two_sided": float(test.pvalue),
                    "animal_means": json.dumps(animal_means, sort_keys=True),
                }
            )

        # Quantify arbitrary split dependence without selecting a favorable seed.
        seed_tests = {"skew": [], "unconstrained": []}
        for seed in range(100):
            grasp_seed = []
            reach_seed = []
            for states in spec["states"].values():
                grasp_seed.extend(cross_validated_dynamics(states, n_splits=spec["splits"], seed=seed))
            for states in reach_states.values():
                reach_seed.extend(cross_validated_dynamics(states, n_splits=4, seed=seed))
            for model, field in (("skew", "skew_fve"), ("unconstrained", "unconstrained_fve")):
                test = ttest_ind(
                    [getattr(fold, field) for fold in grasp_seed],
                    [getattr(fold, field) for fold in reach_seed],
                    equal_var=True,
                )
                seed_tests[model].append(float(test.statistic))
        for model, values in seed_tests.items():
            array = np.asarray(values)
            seed_summaries.append(
                {
                    "conditions": spec["condition_label"],
                    "grasp_unit_selection": spec["unit_label"],
                    "grasp_splits": spec["splits"],
                    "model": model,
                    "seed_count": int(array.size),
                    "t_median": float(np.median(array)),
                    "t_q025": float(np.quantile(array, 0.025)),
                    "t_q975": float(np.quantile(array, 0.975)),
                    "fraction_abs_t_at_least_5": float(np.mean(np.abs(array) >= 5.0)),
                }
            )
        print(f"completed: {spec['condition_label']}, {spec['unit_label']}, {spec['splits']} folds", flush=True)

    with (TABLES / "linear_dynamics_diagnostics.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(output_rows[0]))
        writer.writeheader()
        writer.writerows(output_rows)
    (TABLES / "linear_dynamics_seed_sensitivity.json").write_text(
        json.dumps(seed_summaries, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(output_rows, indent=2), flush=True)
    print(json.dumps(seed_summaries, indent=2), flush=True)


if __name__ == "__main__":
    main()
