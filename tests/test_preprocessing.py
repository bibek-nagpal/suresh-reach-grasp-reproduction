import numpy as np

from neural_population_dynamics.preprocessing import (
    apply_jpca_transform,
    common_relative_grid,
    fit_pca,
    gaussian_smooth_counts,
    kinematic_position_velocity_acceleration,
    prepare_jpca,
    sample_event_window,
    soft_normalize,
    subtract_cross_condition_mean,
    trial_average_by_condition,
    zscore_features,
)


def test_grid_is_half_open_and_exact_length():
    grid = common_relative_grid(-0.35, 0.35, 100)
    assert len(grid) == 70
    assert np.isclose(grid[0], -0.35)
    assert np.isclose(grid[-1], 0.34)


def test_event_sampling_linear_signal_is_exact():
    times = np.arange(0, 2, 0.01)
    values = np.column_stack([times, 2 * times + 1])
    grid = common_relative_grid(-0.2, 0.1, 100)
    sampled = sample_event_window(values, times, 1.0, grid)
    assert np.allclose(sampled[:, 0], 1.0 + grid)
    assert np.allclose(sampled[:, 1], 2 * (1.0 + grid) + 1)


def test_smoothing_preserves_constant_rate_and_units():
    counts = np.full((100, 2), 0.03)
    rates = gaussian_smooth_counts(counts, 25, 100)
    assert np.allclose(rates, 3.0)


def test_trial_average_labels_and_counts():
    trials = [np.full((2, 1), value) for value in [1.0, 3.0, 10.0]]
    means, labels, counts = trial_average_by_condition(trials, np.array([2, 2, 5]))
    assert np.array_equal(labels, [2, 5])
    assert np.array_equal(counts, [2, 1])
    assert np.allclose(means[:, 0, 0], [2.0, 10.0])


def test_normalization_and_cross_condition_mean_invariants():
    data = np.arange(3 * 5 * 4, dtype=float).reshape(3, 5, 4)
    normalized, factors = soft_normalize(data, 5)
    assert np.allclose(factors, np.ptp(data, axis=(0, 1)) + 5)
    residual, _ = subtract_cross_condition_mean(normalized)
    assert np.allclose(residual.mean(axis=0), 0.0, atol=1e-12)


def test_pca_scores_are_centered_and_ordered():
    rng = np.random.default_rng(7)
    data = rng.normal(size=(4, 30, 6)) @ np.diag([8, 4, 2, 1, 0.5, 0.1])
    scores, transform = fit_pca(data, 4)
    assert np.allclose(scores.reshape(-1, 4).mean(axis=0), 0, atol=1e-12)
    assert np.all(np.diff(transform.explained_variance_ratio) <= 0)


def test_kinematic_derivatives_have_expected_dimensions_and_values():
    time = np.arange(20) / 100
    position = np.stack([time**2, 3 * time**2], axis=1)[None, :, :]
    state = kinematic_position_velocity_acceleration(position, 100)
    assert state.shape == (1, 20, 6)
    assert np.allclose(state[0, 2:-2, 2:4], np.stack([2 * time, 6 * time], axis=1)[2:-2])
    assert np.allclose(state[0, 2:-2, 4:], [2, 6], atol=1e-10)


def test_fitted_jpca_transform_recreates_training_scores():
    rng = np.random.default_rng(17)
    rates = rng.uniform(0, 30, size=(5, 20, 8))
    scores, transform = prepare_jpca(rates, n_components=4)
    assert np.allclose(apply_jpca_transform(rates, transform), scores)


def test_zscore_features_has_unit_scale_and_zero_mean():
    data = np.arange(3 * 8 * 4, dtype=float).reshape(3, 8, 4)
    standardized, _, _ = zscore_features(data)
    assert np.allclose(standardized.mean(axis=(0, 1)), 0)
    assert np.allclose(standardized.std(axis=(0, 1)), 1)
