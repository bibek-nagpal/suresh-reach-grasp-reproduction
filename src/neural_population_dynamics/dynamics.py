"""Linear and skew-symmetric dynamical-system fits for trial-averaged data."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from sklearn.model_selection import KFold


def forward_difference(states: np.ndarray, dt_s: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Return current states and their forward differences, within condition."""
    states = np.asarray(states, dtype=float)
    if states.ndim != 3:
        raise ValueError("expected condition x time x dimension states")
    x = states[:, :-1, :]
    dx = states[:, 1:, :] - x
    if dt_s is not None:
        dx = dx / float(dt_s)
    return x, dx


def _flatten_conditions(data: np.ndarray, indices: np.ndarray | list[int] | None = None) -> np.ndarray:
    selected = data if indices is None else data[np.asarray(indices)]
    return selected.reshape(-1, selected.shape[-1])


def fit_unconstrained(x: np.ndarray, dx: np.ndarray) -> np.ndarray:
    """Fit dx = x @ M.T by ordinary least squares."""
    coefficients, _, _, _ = np.linalg.lstsq(np.asarray(x), np.asarray(dx), rcond=None)
    return coefficients.T


def _skew_basis(dimension: int) -> np.ndarray:
    basis = []
    for i in range(dimension - 1):
        for j in range(i + 1, dimension):
            matrix = np.zeros((dimension, dimension), dtype=float)
            matrix[i, j] = 1.0
            matrix[j, i] = -1.0
            basis.append(matrix)
    return np.stack(basis)


def fit_skew_symmetric(x: np.ndarray, dx: np.ndarray) -> np.ndarray:
    """Least-squares fit of dx = x @ M.T subject to M = -M.T."""
    x = np.asarray(x, dtype=float)
    dx = np.asarray(dx, dtype=float)
    if x.shape != dx.shape:
        raise ValueError("x and dx must have the same shape")
    basis = _skew_basis(x.shape[1])
    design = np.stack([(x @ matrix.T).reshape(-1) for matrix in basis], axis=1)
    weights, _, _, _ = np.linalg.lstsq(design, dx.reshape(-1), rcond=None)
    return np.tensordot(weights, basis, axes=(0, 0))


def fraction_variance_explained(
    dx: np.ndarray,
    predicted: np.ndarray,
    *,
    center_derivative: bool = True,
) -> float:
    """FVE using the paper equation, or uncentered official-code variant."""
    dx = np.asarray(dx, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    residual_ss = np.sum((dx - predicted) ** 2)
    reference = dx - dx.mean(axis=0, keepdims=True) if center_derivative else dx
    denominator = np.sum(reference**2)
    return float(1.0 - residual_ss / denominator) if denominator > 0 else float("nan")


@dataclass(frozen=True)
class FoldResult:
    fold: int
    test_conditions: tuple[int, ...]
    skew_fve: float
    unconstrained_fve: float
    skew_fve_uncentered: float
    unconstrained_fve_uncentered: float


@dataclass(frozen=True)
class TrainTestResult:
    skew_fve: float
    unconstrained_fve: float
    skew_fve_uncentered: float
    unconstrained_fve_uncentered: float


def train_test_dynamics(
    train_states: np.ndarray,
    test_states: np.ndarray,
    *,
    dt_s: float | None = None,
) -> TrainTestResult:
    """Fit dynamics on one set of trajectories and score another."""
    train_states = np.asarray(train_states, dtype=float)
    test_states = np.asarray(test_states, dtype=float)
    if train_states.shape != test_states.shape:
        raise ValueError("train and test states must have the same shape")
    x_train, dx_train = forward_difference(train_states, dt_s)
    x_test, dx_test = forward_difference(test_states, dt_s)
    x_train = _flatten_conditions(x_train)
    dx_train = _flatten_conditions(dx_train)
    x_test = _flatten_conditions(x_test)
    dx_test = _flatten_conditions(dx_test)
    skew = fit_skew_symmetric(x_train, dx_train)
    full = fit_unconstrained(x_train, dx_train)
    pred_skew = x_test @ skew.T
    pred_full = x_test @ full.T
    return TrainTestResult(
        skew_fve=fraction_variance_explained(dx_test, pred_skew),
        unconstrained_fve=fraction_variance_explained(dx_test, pred_full),
        skew_fve_uncentered=fraction_variance_explained(
            dx_test, pred_skew, center_derivative=False
        ),
        unconstrained_fve_uncentered=fraction_variance_explained(
            dx_test, pred_full, center_derivative=False
        ),
    )


def cross_validated_dynamics(
    states: np.ndarray,
    *,
    n_splits: int,
    seed: int,
    dt_s: float | None = None,
) -> list[FoldResult]:
    """Cross-validate model fitting across experimental conditions.

    PCA/preprocessing must be performed before calling this function, matching
    the paper's approach. Only the dynamical-system matrix is fit in each fold.
    """
    x_by_condition, dx_by_condition = forward_difference(states, dt_s)
    splitter = KFold(n_splits=n_splits, shuffle=True, random_state=seed)
    outcomes: list[FoldResult] = []
    for fold, (train, test) in enumerate(splitter.split(np.arange(states.shape[0]))):
        x_train = _flatten_conditions(x_by_condition, train)
        dx_train = _flatten_conditions(dx_by_condition, train)
        x_test = _flatten_conditions(x_by_condition, test)
        dx_test = _flatten_conditions(dx_by_condition, test)
        skew = fit_skew_symmetric(x_train, dx_train)
        full = fit_unconstrained(x_train, dx_train)
        pred_skew = x_test @ skew.T
        pred_full = x_test @ full.T
        outcomes.append(
            FoldResult(
                fold=fold,
                test_conditions=tuple(int(index) for index in test),
                skew_fve=fraction_variance_explained(dx_test, pred_skew),
                unconstrained_fve=fraction_variance_explained(dx_test, pred_full),
                skew_fve_uncentered=fraction_variance_explained(
                    dx_test, pred_skew, center_derivative=False
                ),
                unconstrained_fve_uncentered=fraction_variance_explained(
                    dx_test, pred_full, center_derivative=False
                ),
            )
        )
    return outcomes
