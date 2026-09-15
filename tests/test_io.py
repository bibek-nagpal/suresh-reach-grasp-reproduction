import h5py
import numpy as np

from neural_population_dynamics.io import _references


def test_numeric_zero_encoding_is_treated_as_empty_reference_list(tmp_path):
    path = tmp_path / "empty_numeric_cell.mat"
    with h5py.File(path, "w") as handle:
        handle.create_dataset("empty", data=np.zeros(2, dtype=np.uint64))
    with h5py.File(path, "r") as handle:
        assert _references(handle["empty"]) == []
