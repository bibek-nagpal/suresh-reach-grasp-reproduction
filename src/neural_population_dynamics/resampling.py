"""Trial-resampling utilities for reliability and sensitivity analyses."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .grasp import cluster_grasp_objects
from .io import GraspSession
from .preprocessing import (
    common_relative_grid,
    gaussian_smooth_counts,
    sample_event_window,
)


@dataclass(frozen=True)
class GraspTrialBlock:
    """One sequential-recording session's aligned single-trial rates."""

    source_file: str
    session_number: int
    rates: np.ndarray
    condition_ids: np.ndarray


@dataclass(frozen=True)
class NoiseCeilingEstimate:
    """Split-half derivative reliability components."""

    ceiling: float
    signal_sum_squares: float
    half_noise_sum_squares: float
    full_mean_noise_sum_squares: float


def build_grasp_trial_rates(
    paths: list[str | Path],
    *,
    neural_area: str = "M1",
    alignment_event: str = "MaxApp",
    window_start_s: float = -0.35,
    window_stop_s: float = 0.35,
    smoothing_sigma_ms: float = 25.0,
    n_clusters: int | None = None,
) -> tuple[list[GraspTrialBlock], np.ndarray]:
    """Build smoothed single-trial rates for sequential grasp sessions."""
    source_paths = sorted((Path(path) for path in paths), key=lambda path: path.name)
    if not source_paths:
        raise ValueError("at least one grasp session is required")
    with GraspSession(source_paths[0]) as first:
        first_metadata = first.metadata()
        object_ids = sorted(set(int(value) for value in first_metadata.object_ids))
        sampling_rate = first_metadata.sampling_rate_hz
    if n_clusters is None:
        condition_map = {object_id: index for index, object_id in enumerate(object_ids)}
    else:
        condition_map = cluster_grasp_objects(source_paths, n_clusters)
    expected = np.arange(len(set(condition_map.values())), dtype=int)
    grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate)
    pad_s = 4.0 * smoothing_sigma_ms / 1000.0
    padded_grid = common_relative_grid(
        window_start_s - pad_s, window_stop_s + pad_s, sampling_rate
    )
    pad_samples = int(round(pad_s * sampling_rate))
    blocks: list[GraspTrialBlock] = []
    for path in source_paths:
        with GraspSession(path) as session:
            metadata = session.metadata()
            if metadata.sampling_rate_hz != sampling_rate:
                raise ValueError("sessions have different sampling rates")
            alignments = session.event_times(alignment_event)
            trials: list[np.ndarray] = []
            labels: list[int] = []
            for trial in range(metadata.trial_count):
                times = session.trial_times(trial)
                event = float(alignments[trial])
                if (
                    event + float(padded_grid[0]) < times[0]
                    or event + float(padded_grid[-1]) > times[-1]
                ):
                    continue
                trials.append(
                    sample_event_window(
                        session.trial_spike_counts(neural_area, trial),
                        times,
                        event,
                        padded_grid,
                    )
                )
                labels.append(condition_map[int(metadata.object_ids[trial])])
            label_array = np.asarray(labels, dtype=int)
            if not np.array_equal(np.unique(label_array), expected):
                raise ValueError(f"not all conditions occur in {path.name}")
            rates = gaussian_smooth_counts(
                np.stack(trials), smoothing_sigma_ms, sampling_rate, axis=1
            )
            blocks.append(
                GraspTrialBlock(
                    source_file=path.name,
                    session_number=metadata.session_number,
                    rates=rates[:, pad_samples:-pad_samples, :].astype(np.float32),
                    condition_ids=label_array,
                )
            )
    return blocks, grid


def _fold_tests(
    indices: np.ndarray, n_splits: int, seed_parts: tuple[int, ...]
) -> list[np.ndarray]:
    if indices.size < n_splits:
        raise ValueError("each condition must have at least n_splits trials")
    rng = np.random.default_rng(np.random.SeedSequence(seed_parts))
    return [np.asarray(part, dtype=int) for part in np.array_split(rng.permutation(indices), n_splits)]


def _grasp_mean(
    blocks: list[GraspTrialBlock], selections: list[np.ndarray]
) -> np.ndarray:
    condition_count = len(np.unique(blocks[0].condition_ids))
    session_means: list[np.ndarray] = []
    for block, selection in zip(blocks, selections):
        selected = np.asarray(selection, dtype=int)
        means = []
        for condition in range(condition_count):
            keep = selected[block.condition_ids[selected] == condition]
            if keep.size == 0:
                raise ValueError("trial selection produced an empty grasp condition")
            means.append(block.rates[keep].mean(axis=0))
        session_means.append(np.stack(means))
    return np.concatenate(session_means, axis=2)


def grasp_population_mean(blocks: list[GraspTrialBlock]) -> np.ndarray:
    """Return the all-trial sequential pseudo-population mean."""
    return _grasp_mean(
        blocks, [np.arange(block.rates.shape[0]) for block in blocks]
    )


def grasp_trial_cv_populations(
    blocks: list[GraspTrialBlock], *, n_splits: int, seed: int
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return train/test PETH populations for stratified trial folds."""
    per_block_tests: list[list[list[np.ndarray]]] = []
    for block_index, block in enumerate(blocks):
        condition_tests: list[list[np.ndarray]] = []
        for condition in np.unique(block.condition_ids):
            indices = np.flatnonzero(block.condition_ids == condition)
            condition_tests.append(
                _fold_tests(indices, n_splits, (seed, block_index, int(condition)))
            )
        per_block_tests.append(condition_tests)
    outcomes = []
    for fold in range(n_splits):
        train_selections: list[np.ndarray] = []
        test_selections: list[np.ndarray] = []
        for block, condition_tests in zip(blocks, per_block_tests):
            test = np.concatenate([parts[fold] for parts in condition_tests])
            train = np.setdiff1d(np.arange(block.rates.shape[0]), test, assume_unique=False)
            train_selections.append(train)
            test_selections.append(test)
        outcomes.append(
            (_grasp_mean(blocks, train_selections), _grasp_mean(blocks, test_selections))
        )
    return outcomes


def grasp_split_half_populations(
    blocks: list[GraspTrialBlock], *, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return balanced, condition-stratified split-half grasp PETHs."""
    a_selections: list[np.ndarray] = []
    b_selections: list[np.ndarray] = []
    for block_index, block in enumerate(blocks):
        a_parts = []
        b_parts = []
        for condition in np.unique(block.condition_ids):
            indices = np.flatnonzero(block.condition_ids == condition)
            rng = np.random.default_rng(
                np.random.SeedSequence((seed, block_index, int(condition)))
            )
            shuffled = rng.permutation(indices)
            half = shuffled.size // 2
            if half == 0:
                raise ValueError("split-half reliability needs at least two trials per stratum")
            a_parts.append(shuffled[:half])
            b_parts.append(shuffled[half : 2 * half])
        a_selections.append(np.concatenate(a_parts))
        b_selections.append(np.concatenate(b_parts))
    return _grasp_mean(blocks, a_selections), _grasp_mean(blocks, b_selections)


def _reach_mean(condition_trials: list[np.ndarray], selections: list[np.ndarray]) -> np.ndarray:
    means = []
    for trials, selection in zip(condition_trials, selections):
        selected = np.asarray(selection, dtype=int)
        if selected.size == 0:
            raise ValueError("trial selection produced an empty reach condition")
        means.append(trials[selected].mean(axis=0))
    return np.stack(means)


def reach_population_mean(condition_trials: list[np.ndarray]) -> np.ndarray:
    """Return all-trial means for each reach direction."""
    return _reach_mean(
        condition_trials, [np.arange(trials.shape[0]) for trials in condition_trials]
    )


def reach_trial_cv_populations(
    condition_trials: list[np.ndarray], *, n_splits: int, seed: int
) -> list[tuple[np.ndarray, np.ndarray]]:
    """Return train/test PETH populations for stratified reach trial folds."""
    condition_tests = [
        _fold_tests(np.arange(trials.shape[0]), n_splits, (seed, condition))
        for condition, trials in enumerate(condition_trials)
    ]
    outcomes = []
    for fold in range(n_splits):
        test = [parts[fold] for parts in condition_tests]
        train = [
            np.setdiff1d(np.arange(trials.shape[0]), held_out, assume_unique=False)
            for trials, held_out in zip(condition_trials, test)
        ]
        outcomes.append(
            (_reach_mean(condition_trials, train), _reach_mean(condition_trials, test))
        )
    return outcomes


def reach_split_half_populations(
    condition_trials: list[np.ndarray], *, seed: int
) -> tuple[np.ndarray, np.ndarray]:
    """Return balanced, direction-stratified split-half reach PETHs."""
    a = []
    b = []
    for condition, trials in enumerate(condition_trials):
        rng = np.random.default_rng(np.random.SeedSequence((seed, condition)))
        shuffled = rng.permutation(trials.shape[0])
        half = shuffled.size // 2
        if half == 0:
            raise ValueError("split-half reliability needs at least two trials per condition")
        a.append(shuffled[:half])
        b.append(shuffled[half : 2 * half])
    return _reach_mean(condition_trials, a), _reach_mean(condition_trials, b)


def split_half_derivative_ceiling(
    states_a: np.ndarray, states_b: np.ndarray
) -> NoiseCeilingEstimate:
    """Estimate full-PETH derivative reliability from balanced split halves.

    Under an additive, independent, equal-variance half-sample noise model,
    the cross-half inner product estimates signal sum of squares and half the
    squared half-difference estimates the noise of one half. Averaging both
    halves halves that noise again. This is a reliability diagnostic, not a
    model-free causal explanation or a guaranteed bound under every noise
    model.
    """
    states_a = np.asarray(states_a, dtype=float)
    states_b = np.asarray(states_b, dtype=float)
    if states_a.shape != states_b.shape:
        raise ValueError("split-half states must have the same shape")
    derivative_a = np.diff(states_a, axis=1).reshape(-1, states_a.shape[-1])
    derivative_b = np.diff(states_b, axis=1).reshape(-1, states_b.shape[-1])
    derivative_a -= derivative_a.mean(axis=0, keepdims=True)
    derivative_b -= derivative_b.mean(axis=0, keepdims=True)
    signal = float(np.sum(derivative_a * derivative_b))
    half_noise = float(0.5 * np.sum((derivative_a - derivative_b) ** 2))
    full_noise = half_noise / 2.0
    denominator = signal + full_noise
    ceiling = signal / denominator if denominator > 0 else float("nan")
    return NoiseCeilingEstimate(ceiling, signal, half_noise, full_noise)
