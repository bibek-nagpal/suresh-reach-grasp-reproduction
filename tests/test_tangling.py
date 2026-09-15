import numpy as np

from neural_population_dynamics.tangling import (
    tangling_constant,
    tangling_metric,
    within_condition_derivative,
)


def _brute(states, dt, alpha, time_step):
    derivative = within_condition_derivative(states, dt).reshape(-1, states.shape[-1])
    flat = states.reshape(-1, states.shape[-1])
    candidates = np.arange(0, len(flat), time_step)
    epsilon = tangling_constant(states, alpha)
    result = []
    for index in candidates:
        x = flat[index]
        dx = derivative[index]
        numerator = np.sum((derivative[candidates] - dx) ** 2, axis=1)
        denominator = np.sum((flat[candidates] - x) ** 2, axis=1) + epsilon
        result.append(np.max(numerator / denominator))
    return np.asarray(result)


def test_derivative_repeats_first_difference_per_condition():
    states = np.array([[[0.0], [1.0], [3.0]], [[10.0], [14.0], [19.0]]])
    derivative = within_condition_derivative(states, 0.5)
    assert np.array_equal(derivative[..., 0], [[2, 2, 4], [8, 8, 10]])


def test_chunked_tangling_matches_direct_definition():
    rng = np.random.default_rng(19)
    states = rng.normal(size=(3, 8, 4))
    expected = _brute(states, 0.01, 0.1, 2)
    actual = tangling_metric(
        states, sampling_interval_s=0.01, alpha=0.1, time_step=2, chunk_size=5
    )
    assert np.allclose(actual, expected)


def test_tangling_is_invariant_to_global_scale():
    rng = np.random.default_rng(20)
    states = rng.normal(size=(2, 12, 3))
    q1 = tangling_metric(states, sampling_interval_s=0.01)
    q2 = tangling_metric(7.5 * states, sampling_interval_s=0.01)
    assert np.allclose(q1, q2)
