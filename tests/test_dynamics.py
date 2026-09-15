import numpy as np

from neural_population_dynamics.dynamics import (
    cross_validated_dynamics,
    fit_skew_symmetric,
    fit_unconstrained,
    forward_difference,
    fraction_variance_explained,
    train_test_dynamics,
)


def _trajectories(matrix, initial_states, n_time=80):
    output = np.empty((len(initial_states), n_time, matrix.shape[0]))
    output[:, 0] = initial_states
    transition = np.eye(matrix.shape[0]) + matrix
    for time in range(1, n_time):
        output[:, time] = output[:, time - 1] @ transition.T
    return output


def test_forward_difference_never_crosses_condition_boundary():
    states = np.array([[[0.0], [1.0], [3.0]], [[100.0], [104.0], [109.0]]])
    x, dx = forward_difference(states)
    assert np.array_equal(x[..., 0], [[0, 1], [100, 104]])
    assert np.array_equal(dx[..., 0], [[1, 2], [4, 5]])


def test_skew_regression_recovers_known_generator():
    rng = np.random.default_rng(11)
    x = rng.normal(size=(400, 4))
    true = np.array([[0, -0.1, 0, 0], [0.1, 0, 0, 0], [0, 0, 0, -0.03], [0, 0, 0.03, 0]])
    fitted = fit_skew_symmetric(x, x @ true.T)
    assert np.allclose(fitted, true, atol=1e-12)
    assert np.allclose(fitted, -fitted.T, atol=1e-12)


def test_unconstrained_fit_is_never_worse_in_sample():
    rng = np.random.default_rng(12)
    x = rng.normal(size=(200, 5))
    dx = rng.normal(size=(200, 5))
    skew = fit_skew_symmetric(x, dx)
    full = fit_unconstrained(x, dx)
    skew_error = np.sum((dx - x @ skew.T) ** 2)
    full_error = np.sum((dx - x @ full.T) ** 2)
    assert full_error <= skew_error + 1e-10


def test_centered_fve_matches_definition():
    dx = np.array([[1.0, 3.0], [3.0, 7.0], [5.0, 11.0]])
    predicted = dx.copy()
    assert fraction_variance_explained(dx, predicted) == 1.0
    baseline = np.broadcast_to(dx.mean(axis=0), dx.shape)
    assert np.isclose(fraction_variance_explained(dx, baseline), 0.0)


def test_cross_validated_oscillator_has_high_skew_fve():
    angles = np.linspace(0, 2 * np.pi, 8, endpoint=False)
    initial = np.column_stack([np.cos(angles), np.sin(angles)])
    generator = np.array([[0.0, -0.04], [0.04, 0.0]])
    states = _trajectories(generator, initial)
    folds = cross_validated_dynamics(states, n_splits=4, seed=3)
    assert min(fold.skew_fve for fold in folds) > 0.999999


def test_dissipative_system_favors_unconstrained_fit():
    rng = np.random.default_rng(3)
    initial = rng.normal(size=(12, 2))
    generator = np.diag([-0.03, -0.01])
    states = _trajectories(generator, initial)
    folds = cross_validated_dynamics(states, n_splits=4, seed=3)
    assert min(fold.unconstrained_fve for fold in folds) > 0.999999
    assert np.mean([fold.skew_fve for fold in folds]) < 0.1


def test_train_test_dynamics_recovers_shared_generator():
    rng = np.random.default_rng(22)
    generator = np.array([[0.0, -0.03], [0.03, 0.0]])
    train = _trajectories(generator, rng.normal(size=(8, 2)))
    test = _trajectories(generator, rng.normal(size=(8, 2)))
    result = train_test_dynamics(train, test)
    assert result.skew_fve > 0.999999
    assert result.unconstrained_fve > 0.999999
