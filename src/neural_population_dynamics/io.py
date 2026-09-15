"""Readers for the two MATLAB layouts in the Suresh et al. release.

The grasp files are MATLAB 7.3 HDF5 files. MATLAB stores array dimensions in
the reverse order exposed by h5py, so referenced numeric trial arrays are
transposed on read. The reaching files use the older MAT format and are read
with scipy.io.loadmat once their exact schema has been inspected.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterator

import h5py
import numpy as np


def _as_text(array: np.ndarray) -> str:
    values = np.asarray(array).reshape(-1, order="F")
    return "".join(chr(int(value)) for value in values if int(value) != 0)


def _flat_numeric(dataset: h5py.Dataset) -> np.ndarray:
    return np.asarray(dataset).reshape(-1, order="F")


def _references(dataset: h5py.Dataset) -> list[h5py.Reference]:
    # MATLAB may encode an empty cell-like field as a numeric vector of zeros
    # rather than an HDF5 reference dataset (for example Dataset 3 ``cut``).
    values = np.asarray(dataset).reshape(-1, order="F")
    return [value for value in values if isinstance(value, h5py.Reference) and bool(value)]


def _trial_matrix(handle: h5py.File, reference: h5py.Reference) -> np.ndarray:
    """Return one MATLAB trial array as time x feature."""
    dataset = handle[reference]
    if bool(dataset.attrs.get("MATLAB_empty", False)):
        matlab_shape = tuple(int(value) for value in np.asarray(dataset).reshape(-1))
        if len(matlab_shape) != 2:
            raise ValueError(f"unsupported empty MATLAB array shape metadata: {matlab_shape}")
        return np.empty(matlab_shape, dtype=np.float64)
    raw = np.asarray(dataset)
    return np.asarray(raw.T, dtype=np.float64)


def _trial_vector(handle: h5py.File, reference: h5py.Reference) -> np.ndarray:
    return np.asarray(handle[reference], dtype=np.float64).reshape(-1, order="F")


def _cell_strings(handle: h5py.File, dataset: h5py.Dataset) -> list[str]:
    return [_as_text(np.asarray(handle[ref])) for ref in _references(dataset)]


@dataclass(frozen=True)
class GraspMetadata:
    path: Path
    dataset_name: str
    animal_name: str
    session_number: int
    sampling_rate_hz: float
    trial_count: int
    object_ids: np.ndarray
    object_names: tuple[str, ...]
    joint_names: tuple[str, ...]
    muscle_names: tuple[str, ...]
    event_names: tuple[str, ...]
    neural_areas: tuple[str, ...]
    units_per_area: dict[str, int]


class GraspSession:
    """Lazy reader for one released grasp session."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._handle: h5py.File | None = None
        self._reference_cache: dict[str, list[h5py.Reference]] = {}

    def __enter__(self) -> "GraspSession":
        self._handle = h5py.File(self.path, "r")
        return self

    def __exit__(self, exc_type, exc, traceback) -> None:
        if self._handle is not None:
            self._handle.close()
            self._handle = None
        self._reference_cache.clear()

    @property
    def handle(self) -> h5py.File:
        if self._handle is None:
            raise RuntimeError("GraspSession must be used as a context manager")
        return self._handle

    def metadata(self) -> GraspMetadata:
        h = self.handle
        neural_areas = tuple(sorted(h["SpikeCounts"].keys()))
        units: dict[str, int] = {}
        for area in neural_areas:
            refs = _references(h["SpikeCounts"][area])
            units[area] = 0 if not refs else int(_trial_matrix(h, refs[0]).shape[1])
        return GraspMetadata(
            path=self.path,
            dataset_name=_as_text(np.asarray(h["DatasetName"])),
            animal_name=_as_text(np.asarray(h["AnimalName"])),
            session_number=int(_flat_numeric(h["SessionNumber"])[0]),
            sampling_rate_hz=float(_flat_numeric(h["SamplingRate"])[0]),
            trial_count=int(_flat_numeric(h["TrialCount"])[0]),
            object_ids=_flat_numeric(h["ObjectInd"]).astype(int),
            object_names=tuple(_cell_strings(h, h["ObjectName"])),
            joint_names=tuple(_cell_strings(h, h["JointNames"])),
            muscle_names=(
                tuple(_cell_strings(h, h["MuscleNames"])) if "MuscleNames" in h else tuple()
            ),
            event_names=tuple(sorted(h["EventTimes"].keys())),
            neural_areas=neural_areas,
            units_per_area=units,
        )

    def _refs(self, path: str) -> list[h5py.Reference]:
        if path not in self._reference_cache:
            self._reference_cache[path] = _references(self.handle[path])
        return self._reference_cache[path]

    def event_times(self, event: str) -> np.ndarray:
        return _flat_numeric(self.handle["EventTimes"][event]).astype(float)

    def trial_times(self, trial: int) -> np.ndarray:
        ref = self._refs("TimeBins")[trial]
        return _trial_vector(self.handle, ref)

    def trial_kinematics(self, field: str, trial: int) -> np.ndarray:
        if field not in {"JointAngle", "JointVelocity", "MuscleLength", "MuscleRate"}:
            raise ValueError(f"Unsupported kinematic field: {field}")
        ref = self._refs(field)[trial]
        return _trial_matrix(self.handle, ref)

    def trial_spike_counts(self, area: str, trial: int) -> np.ndarray:
        ref = self._refs(f"SpikeCounts/{area}")[trial]
        return _trial_matrix(self.handle, ref)

    def iter_trials(self) -> Iterator[int]:
        yield from range(self.metadata().trial_count)


def is_mat_v73(path: str | Path) -> bool:
    return h5py.is_hdf5(Path(path))
