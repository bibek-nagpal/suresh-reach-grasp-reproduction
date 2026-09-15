"""Preprocessing primitives, including paper-compatible jPCA preparation."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.ndimage import gaussian_filter1d


def gaussian_smooth_counts(
    counts: np.ndarray,
    sigma_ms: float,
    sampling_rate_hz: float,
    *,
    axis: int = 0,
) -> np.ndarray:
    """Smooth binned counts and convert them to spikes/s."""
    counts = np.asarray(counts, dtype=float)
    sigma_bins = sigma_ms * sampling_rate_hz / 1000.0
    rates = counts * sampling_rate_hz
    return gaussian_filter1d(rates, sigma=sigma_bins, axis=axis, mode="nearest")


def common_relative_grid(
    start_s: float,
    stop_s: float,
    sampling_rate_hz: float,
) -> np.ndarray:
    """Half-open event-relative time grid with an exact integer sample count."""
    n_samples = int(round((stop_s - start_s) * sampling_rate_hz))
    return start_s + np.arange(n_samples, dtype=float) / sampling_rate_hz


def sample_event_window(
    values: np.ndarray,
    times_s: np.ndarray,
    event_s: float,
    relative_grid_s: np.ndarray,
) -> np.ndarray:
    """Linearly sample a time x feature array on an event-relative grid."""
    values = np.asarray(values, dtype=float)
    times_s = np.asarray(times_s, dtype=float).reshape(-1)
    if values.ndim == 1:
        values = values[:, None]
    if values.shape[0] != times_s.size:
        raise ValueError("values and times_s have different time-axis lengths")
    target = event_s + np.asarray(relative_grid_s, dtype=float)
    if target[0] < times_s[0] or target[-1] > times_s[-1]:
        raise ValueError("event window extends outside the recorded trial")
    sampled = np.empty((target.size, values.shape[1]), dtype=float)
    for feature in range(values.shape[1]):
        sampled[:, feature] = np.interp(target, times_s, values[:, feature])
    return sampled


def trial_average_by_condition(
    trials: list[np.ndarray], condition_ids: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return condition x time x feature means, labels, and trial counts."""
    if len(trials) != len(condition_ids):
        raise ValueError("trials and condition_ids must have equal length")
    labels = np.unique(np.asarray(condition_ids))
    means: list[np.ndarray] = []
    counts: list[int] = []
    for label in labels:
        selected = [trial for trial, trial_label in zip(trials, condition_ids) if trial_label == label]
        if not selected:
            raise RuntimeError("empty condition encountered")
        means.append(np.mean(np.stack(selected), axis=0))
        counts.append(len(selected))
    return np.stack(means), labels, np.asarray(counts, dtype=int)


def soft_normalize(data: np.ndarray, offset: float = 5.0) -> tuple[np.ndarray, np.ndarray]:
    """Normalize each feature by its across-condition/time range plus offset."""
    data = np.asarray(data, dtype=float)
    if data.ndim != 3:
        raise ValueError("expected condition x time x feature data")
    feature_range = np.ptp(data, axis=(0, 1))
    factors = feature_range + float(offset)
    if np.any(factors <= 0):
        raise ValueError("normalization factors must be positive")
    return data / factors[None, None, :], factors


def subtract_cross_condition_mean(data: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    data = np.asarray(data, dtype=float)
    mean = np.mean(data, axis=0)
    return data - mean[None, :, :], mean


@dataclass(frozen=True)
class PCATransform:
    components: np.ndarray
    mean: np.ndarray
    explained_variance_ratio: np.ndarray

    def transform(self, data: np.ndarray) -> np.ndarray:
        shape = data.shape
        flat = np.asarray(data, dtype=float).reshape(-1, shape[-1])
        scores = (flat - self.mean) @ self.components.T
        return scores.reshape(*shape[:-1], self.components.shape[0])


def fit_pca(data: np.ndarray, n_components: int) -> tuple[np.ndarray, PCATransform]:
    """Fit deterministic SVD PCA to condition x time x feature data."""
    data = np.asarray(data, dtype=float)
    flat = data.reshape(-1, data.shape[-1])
    mean = flat.mean(axis=0)
    centered = flat - mean
    _, singular_values, vt = np.linalg.svd(centered, full_matrices=False)
    if n_components > vt.shape[0]:
        raise ValueError("more PCA components requested than data rank allows")
    total = np.sum(singular_values**2)
    ratio = singular_values[:n_components] ** 2 / total if total > 0 else np.zeros(n_components)
    transform = PCATransform(vt[:n_components], mean, ratio)
    return transform.transform(data), transform


def prepare_jpca(
    rates: np.ndarray,
    *,
    n_components: int = 10,
    normalization_offset: float = 10.0,
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    normalized, factors = soft_normalize(rates, normalization_offset)
    residual, cross_condition_mean = subtract_cross_condition_mean(normalized)
    scores, pca = fit_pca(residual, n_components)
    return scores, {
        "normalization_factors": factors,
        "cross_condition_mean": cross_condition_mean,
        "pca_components": pca.components,
        "pca_mean": pca.mean,
        "explained_variance_ratio": pca.explained_variance_ratio,
    }


def apply_jpca_transform(
    rates: np.ndarray, transform: dict[str, np.ndarray]
) -> np.ndarray:
    """Apply a previously fitted jPCA preprocessing transform.

    This is used for trial-held-out sensitivity analyses: normalization,
    cross-condition means, and PCA are estimated from training-trial PETHs
    and then applied unchanged to test-trial PETHs.
    """
    rates = np.asarray(rates, dtype=float)
    factors = np.asarray(transform["normalization_factors"], dtype=float)
    cross_condition_mean = np.asarray(transform["cross_condition_mean"], dtype=float)
    components = np.asarray(transform["pca_components"], dtype=float)
    pca_mean = np.asarray(transform["pca_mean"], dtype=float)
    if rates.ndim != 3:
        raise ValueError("expected condition x time x feature data")
    if rates.shape[-1] != factors.size:
        raise ValueError("rates and fitted normalization have different feature counts")
    if rates.shape[1:] != cross_condition_mean.shape:
        raise ValueError("rates and fitted cross-condition mean have different shapes")
    residual = rates / factors[None, None, :] - cross_condition_mean[None, :, :]
    flat = residual.reshape(-1, residual.shape[-1])
    scores = (flat - pca_mean) @ components.T
    return scores.reshape(*residual.shape[:-1], components.shape[0])


def zscore_features(data: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Z-score features across conditions and time, rejecting constants."""
    data = np.asarray(data, dtype=float)
    if data.ndim != 3:
        raise ValueError("expected condition x time x feature data")
    mean = data.mean(axis=(0, 1))
    scale = data.std(axis=(0, 1))
    if np.any(scale <= 0):
        raise ValueError("cannot z-score constant features")
    return (data - mean[None, None, :]) / scale[None, None, :], mean, scale


def kinematic_position_velocity_acceleration(
    position: np.ndarray, sampling_rate_hz: float
) -> np.ndarray:
    """Concatenate position, velocity, and acceleration per kinematic DoF."""
    position = np.asarray(position, dtype=float)
    if position.ndim != 3:
        raise ValueError("expected condition x time x kinematic-DoF data")
    dt = 1.0 / float(sampling_rate_hz)
    velocity = np.gradient(position, dt, axis=1, edge_order=2)
    acceleration = np.gradient(velocity, dt, axis=1, edge_order=2)
    return np.concatenate([position, velocity, acceleration], axis=2)


def prepare_tangling_state(
    data: np.ndarray,
    *,
    n_components: int,
    normalization_offset: float | None,
) -> tuple[np.ndarray, dict[str, np.ndarray]]:
    """Mean-center and PCA-project data for tangling.

    Neural data pass an offset of five for the paper-matched analysis. The
    reference tangleAnalysis code expects non-neural inputs to have ranges no
    larger than one, so kinematics pass an offset of zero for range scaling.
    Passing ``None`` preserves raw units for the required sensitivity analysis.
    """
    if normalization_offset is None:
        prepared = np.asarray(data, dtype=float)
        factors = np.ones(prepared.shape[-1], dtype=float)
    else:
        prepared, factors = soft_normalize(data, normalization_offset)
    scores, pca = fit_pca(prepared, n_components)
    return scores, {
        "normalization_factors": factors,
        "pca_components": pca.components,
        "pca_mean": pca.mean,
        "explained_variance_ratio": pca.explained_variance_ratio,
    }
