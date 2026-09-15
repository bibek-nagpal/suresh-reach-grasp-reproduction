import numpy as np

from neural_population_dynamics.reach import DIRECTIONS_DEG


def test_reach_direction_order_is_explicit_and_complete():
    assert DIRECTIONS_DEG == (0, 45, 90, 135, 180, 225, 270, 315)
    assert len(set(DIRECTIONS_DEG)) == 8
