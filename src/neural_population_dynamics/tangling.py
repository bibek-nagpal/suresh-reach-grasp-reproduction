"""Memory-bounded implementation of the Russo et al. tangling metric."""

from __future__ import annotations

import numpy as np


def within_condition_derivative(states: np.ndarray, sampling_interval_s: float) -> np.ndarray:
    """Match released tangleAnalysis.m: forward diff, repeat first, divide by dt."""
    states = np.asarray(states, dtype=float)
    if states.ndim != 3:
        raise ValueError("expected condition x time x dimension states")
    derivative = np.diff(states, axis=1) / float(sampling_interval_s)
    return np.concatenate([derivative[:, :1, :], derivative], axis=1)


def tangling_constant(states: np.ndarray, alpha: float = 0.1) -> float:
    flat = np.asarray(states, dtype=float).reshape(-1, states.shape[-1])
    return float(alpha * np.sum(np.var(flat, axis=0, ddof=1)))


def tangling_metric(
    states: np.ndarray,
    *,
    sampling_interval_s: float,
    alpha: float = 0.1,
    time_step: int = 2,
    chunk_size: int = 256,
) -> np.ndarray:
    """Compute max pairwise tangling at reference-code subsampled points.

    Both query and comparison points are subsampled on the condition-major
    flattened time axis, matching ``t = 1:timeStep:sum(myMask)`` in the
    released MATLAB implementation.
    """
    states = np.asarray(states, dtype=float)
    derivative = within_condition_derivative(states, sampling_interval_s)
    flat_x = states.reshape(-1, states.shape[-1])
    flat_dx = derivative.reshape(-1, derivative.shape[-1])
    epsilon = tangling_constant(states, alpha)
    selected = np.arange(0, flat_x.shape[0], int(time_step))
    selected_x = flat_x[selected]
    selected_dx = flat_dx[selected]
    output = np.empty(selected_x.shape[0], dtype=float)
    for start in range(0, selected_x.shape[0], chunk_size):
        stop = min(start + chunk_size, selected_x.shape[0])
        x_distance = np.sum((selected_x[start:stop, None, :] - selected_x[None, :, :]) ** 2, axis=2)
        dx_distance = np.sum(
            (selected_dx[start:stop, None, :] - selected_dx[None, :, :]) ** 2, axis=2
        )
        output[start:stop] = np.max(dx_distance / (x_distance + epsilon), axis=1)
    return output
