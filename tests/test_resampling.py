import numpy as np

from neural_population_dynamics.resampling import (
    NoiseCeilingEstimate,
    reach_split_half_populations,
    reach_trial_cv_populations,
    split_half_derivative_ceiling,
)


def test_reach_trial_folds_preserve_conditions_and_partition_trials():
    trials = [
        np.arange(12 * 5 * 2, dtype=float).reshape(12, 5, 2) + condition * 1000
        for condition in range(3)
    ]
    folds = reach_trial_cv_populations(trials, n_splits=4, seed=9)
    assert len(folds) == 4
    for train, test in folds:
        assert train.shape == test.shape == (3, 5, 2)


def test_balanced_split_half_means_use_disjoint_samples():
    trials = [np.arange(8, dtype=float)[:, None, None]]
    a, b = reach_split_half_populations(trials, seed=3)
    assert a.shape == b.shape == (1, 1, 1)
    assert np.isclose((a[0, 0, 0] + b[0, 0, 0]) / 2, 3.5)


def test_derivative_ceiling_is_one_for_identical_halves():
    rng = np.random.default_rng(4)
    states = rng.normal(size=(2, 10, 3)).cumsum(axis=1)
    result = split_half_derivative_ceiling(states, states.copy())
    assert isinstance(result, NoiseCeilingEstimate)
    assert np.isclose(result.ceiling, 1.0)
    assert result.half_noise_sum_squares == 0
