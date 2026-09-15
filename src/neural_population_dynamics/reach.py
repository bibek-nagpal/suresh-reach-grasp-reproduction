"""Readers and PETH construction for the two released reaching datasets."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import h5py
import numpy as np

from .preprocessing import common_relative_grid, gaussian_smooth_counts


DIRECTIONS_DEG = (0, 45, 90, 135, 180, 225, 270, 315)


def _flat(dataset: h5py.Dataset) -> np.ndarray:
    return np.asarray(dataset).reshape(-1, order="F")


def _text(handle: h5py.File, reference: h5py.Reference) -> str:
    values = np.asarray(handle[reference]).reshape(-1, order="F")
    return "".join(chr(int(value)) for value in values if int(value))


def _cell_numeric(handle: h5py.File, path: str) -> list[np.ndarray]:
    return [np.asarray(handle[reference]).reshape(-1, order="F") for reference in _flat(handle[path])]


def _unit_spike_times(handle: h5py.File) -> tuple[list[str], list[np.ndarray]]:
    channel_refs = _flat(handle["spikes"])
    motor_channels = _flat(handle["MIchans"]).astype(int)
    names: list[str] = []
    spikes: list[np.ndarray] = []
    for channel in motor_channels:
        channel_dataset = handle[channel_refs[channel - 1]]
        if bool(channel_dataset.attrs.get("MATLAB_empty", False)):
            continue
        for unit_ref in _flat(channel_dataset):
            unit_dataset = handle[unit_ref]
            names.append(unit_dataset.name.lstrip("/"))
            spikes.append(np.asarray(unit_dataset, dtype=float).reshape(-1, order="F"))
    return names, spikes


def _dataset5_events(handle: h5py.File) -> tuple[np.ndarray, ...]:
    events = _cell_numeric(handle, "stmv_cell")
    if len(events) != len(DIRECTIONS_DEG):
        raise ValueError("Dataset 5 does not contain eight movement-start cells")
    return tuple(events)


def _dataset6_events(handle: h5py.File) -> tuple[np.ndarray, ...]:
    labels = [_text(handle, ref) for ref in _flat(handle["events/label"])]
    event_values = {
        label: values for label, values in zip(labels, _cell_numeric(handle, "events/times"))
    }
    movement = np.asarray(event_values["sMovement"], dtype=float)
    condition_labels = [_text(handle, ref) for ref in _flat(handle["conditions/label"])]
    condition_epochs = {
        label: np.asarray(handle[ref], dtype=float).T
        for label, ref in zip(condition_labels, _flat(handle["conditions/epochs"]))
    }
    output: dict[int, list[float]] = {direction: [] for direction in DIRECTIONS_DEG}
    for direction in DIRECTIONS_DEG:
        epochs = condition_epochs[f"{direction} Succ"]
        if epochs.shape[1] != 2:
            raise ValueError("successful-trial epochs must have start and stop columns")
        for start, stop in epochs:
            candidates = movement[(movement >= start) & (movement <= stop)]
            if candidates.size != 1:
                raise ValueError(
                    f"expected one movement in Dataset 6 successful epoch, found {candidates.size}"
                )
            output[direction].append(float(candidates[0]))
    return tuple(np.asarray(output[direction], dtype=float) for direction in DIRECTIONS_DEG)


def _dataset5_kinematics(handle: h5py.File) -> tuple[np.ndarray, np.ndarray]:
    streams = []
    reference_time: np.ndarray | None = None
    for field in ("th1", "th2"):
        raw = np.asarray(handle[field])
        if raw.dtype.fields is not None:
            raw = raw["real"]
        times = np.asarray(raw[0], dtype=float)
        values = np.asarray(raw[1], dtype=float)
        if reference_time is None:
            reference_time = times
        elif not np.allclose(reference_time, times, atol=5e-4):
            raise ValueError("Dataset 5 kinematic timestamps differ between joint-angle streams")
        streams.append(values)
    assert reference_time is not None
    return reference_time, np.column_stack(streams)


def _dataset5_endpoint_kinematics(handle: h5py.File) -> tuple[np.ndarray, np.ndarray]:
    """Return Dataset 5 endpoint x/y streams for a representation control."""
    streams = []
    reference_time: np.ndarray | None = None
    for field in ("x", "y"):
        raw = np.asarray(handle[field])
        times = np.asarray(raw[0], dtype=float)
        values = np.asarray(raw[1], dtype=float)
        if reference_time is None:
            reference_time = times
        elif not np.allclose(reference_time, times, atol=5e-4):
            raise ValueError("Dataset 5 endpoint timestamps differ")
        streams.append(values)
    assert reference_time is not None
    return reference_time, np.column_stack(streams)


def _dataset6_kinematics(handle: h5py.File) -> tuple[np.ndarray, np.ndarray]:
    times = _flat(handle["kin/raw/stamps"]).astype(float)
    values = np.column_stack(
        [_flat(handle["kin/raw/x"]).astype(float), _flat(handle["kin/raw/y"]).astype(float)]
    )
    return times, values


@dataclass(frozen=True)
class ReachBuildRecord:
    source_file: str
    dataset_name: str
    animal_name: str
    sampling_rate_hz: float
    alignment_event: str
    window_start_s: float
    window_stop_s_exclusive: float
    smoothing_sigma_ms: float
    trials_per_direction: tuple[int, ...]
    available_units: int
    selected_units: int
    unit_selection_rule: str
    selected_unit_names: tuple[str, ...]
    selected_rate_threshold_hz: float

    def to_dict(self) -> dict:
        return asdict(self)


def build_reach_population(
    path: str | Path,
    *,
    reported_unit_count: int | None,
    window_start_s: float = -0.35,
    window_stop_s: float = 0.35,
    smoothing_sigma_ms: float = 25.0,
    sampling_rate_hz: float = 100.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, ReachBuildRecord]:
    """Build direction-averaged firing rates and kinematics at 100 Hz.

    When ``reported_unit_count`` is provided, the highest-session-rate units
    are retained to match the sample size stated in the paper. This is a
    reconstruction rule necessitated by the release containing more sorted
    units than the Methods report; the all-unit result must also be retained.
    """
    path = Path(path)
    dataset_name = "Dataset5" if path.name.startswith("Dataset5") else "Dataset6"
    animal_name = "Monkey4" if dataset_name == "Dataset5" else "Monkey5"
    with h5py.File(path, "r") as handle:
        event_times = _dataset5_events(handle) if dataset_name == "Dataset5" else _dataset6_events(handle)
        unit_names, spike_times = _unit_spike_times(handle)
        kinematic_times, kinematic_values = (
            _dataset5_kinematics(handle)
            if dataset_name == "Dataset5"
            else _dataset6_kinematics(handle)
        )
        session_start = min(float(times.min()) for times in event_times)
        session_stop = max(float(times.max()) for times in event_times)
        duration = max(session_stop - session_start, 1.0)
        mean_rates = np.asarray(
            [np.count_nonzero((unit >= session_start) & (unit <= session_stop)) / duration for unit in spike_times]
        )
        if reported_unit_count is None:
            selection = np.arange(len(spike_times))
            rule = "all motor-channel units in released file"
        else:
            if reported_unit_count > len(spike_times):
                raise ValueError("reported unit count exceeds released motor-channel units")
            selection = np.argsort(mean_rates, kind="stable")[-reported_unit_count:]
            selection = np.sort(selection)
            rule = f"highest session mean-rate units, count matched to Methods N={reported_unit_count}"
        selected_spikes = [spike_times[index] for index in selection]
        selected_names = tuple(unit_names[index] for index in selection)
        selected_rates = mean_rates[selection]

        grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate_hz)
        pad_s = 4.0 * smoothing_sigma_ms / 1000.0
        padded_grid = common_relative_grid(
            window_start_s - pad_s, window_stop_s + pad_s, sampling_rate_hz
        )
        pad_samples = int(round(pad_s * sampling_rate_hz))
        dt = 1.0 / sampling_rate_hz
        rates_by_direction: list[np.ndarray] = []
        kinematics_by_direction: list[np.ndarray] = []
        for movements in event_times:
            trial_counts = np.zeros((len(movements), padded_grid.size, len(selected_spikes)))
            trial_kinematics = np.zeros((len(movements), padded_grid.size, kinematic_values.shape[1]))
            for trial, event in enumerate(movements):
                right_edges = event + padded_grid
                bin_edges = np.concatenate([[right_edges[0] - dt], right_edges])
                for unit, spikes in enumerate(selected_spikes):
                    trial_counts[trial, :, unit] = np.histogram(spikes, bins=bin_edges)[0]
                targets = event + padded_grid
                for feature in range(kinematic_values.shape[1]):
                    trial_kinematics[trial, :, feature] = np.interp(
                        targets, kinematic_times, kinematic_values[:, feature]
                    )
            mean_counts = trial_counts.mean(axis=0)
            smoothed = gaussian_smooth_counts(
                mean_counts, smoothing_sigma_ms, sampling_rate_hz, axis=0
            )
            central = slice(pad_samples, -pad_samples)
            rates_by_direction.append(smoothed[central])
            kinematics_by_direction.append(trial_kinematics.mean(axis=0)[central])

    rates = np.stack(rates_by_direction)
    kinematics = np.stack(kinematics_by_direction)
    threshold = float(selected_rates.min()) if selected_rates.size else float("nan")
    record = ReachBuildRecord(
        source_file=path.name,
        dataset_name=dataset_name,
        animal_name=animal_name,
        sampling_rate_hz=sampling_rate_hz,
        alignment_event="movement onset",
        window_start_s=window_start_s,
        window_stop_s_exclusive=window_stop_s,
        smoothing_sigma_ms=smoothing_sigma_ms,
        trials_per_direction=tuple(int(len(values)) for values in event_times),
        available_units=len(spike_times),
        selected_units=len(selected_spikes),
        unit_selection_rule=rule,
        selected_unit_names=selected_names,
        selected_rate_threshold_hz=threshold,
    )
    return rates, kinematics, grid, record


def build_reach_trial_rates(
    path: str | Path,
    *,
    reported_unit_count: int | None,
    window_start_s: float = -0.35,
    window_stop_s: float = 0.35,
    smoothing_sigma_ms: float = 25.0,
    sampling_rate_hz: float = 100.0,
) -> tuple[list[np.ndarray], np.ndarray, tuple[str, ...]]:
    """Build smoothed single-trial rates grouped by reach direction.

    The unit selection and temporal binning exactly match
    :func:`build_reach_population`. Arrays are trial x time x unit.
    """
    path = Path(path)
    dataset_name = "Dataset5" if path.name.startswith("Dataset5") else "Dataset6"
    with h5py.File(path, "r") as handle:
        event_times = (
            _dataset5_events(handle) if dataset_name == "Dataset5" else _dataset6_events(handle)
        )
        unit_names, spike_times = _unit_spike_times(handle)
        session_start = min(float(times.min()) for times in event_times)
        session_stop = max(float(times.max()) for times in event_times)
        duration = max(session_stop - session_start, 1.0)
        mean_rates = np.asarray(
            [
                np.count_nonzero((unit >= session_start) & (unit <= session_stop)) / duration
                for unit in spike_times
            ]
        )
        if reported_unit_count is None:
            selection = np.arange(len(spike_times))
        else:
            if reported_unit_count > len(spike_times):
                raise ValueError("reported unit count exceeds released motor-channel units")
            selection = np.sort(
                np.argsort(mean_rates, kind="stable")[-reported_unit_count:]
            )
        selected_spikes = [spike_times[index] for index in selection]
        selected_names = tuple(unit_names[index] for index in selection)

        grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate_hz)
        pad_s = 4.0 * smoothing_sigma_ms / 1000.0
        padded_grid = common_relative_grid(
            window_start_s - pad_s, window_stop_s + pad_s, sampling_rate_hz
        )
        pad_samples = int(round(pad_s * sampling_rate_hz))
        dt = 1.0 / sampling_rate_hz
        output: list[np.ndarray] = []
        for movements in event_times:
            counts = np.zeros(
                (len(movements), padded_grid.size, len(selected_spikes)), dtype=float
            )
            for trial, event in enumerate(movements):
                right_edges = event + padded_grid
                bin_edges = np.concatenate([[right_edges[0] - dt], right_edges])
                for unit, spikes in enumerate(selected_spikes):
                    counts[trial, :, unit] = np.histogram(spikes, bins=bin_edges)[0]
            rates = gaussian_smooth_counts(
                counts, smoothing_sigma_ms, sampling_rate_hz, axis=1
            )
            central = slice(pad_samples, -pad_samples)
            output.append(rates[:, central, :].astype(np.float32))
    return output, grid, selected_names


def build_reach_endpoint_kinematics(
    path: str | Path,
    *,
    window_start_s: float = -0.35,
    window_stop_s: float = 0.35,
    sampling_rate_hz: float = 100.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Build Dataset 5 trial-averaged endpoint x/y trajectories."""
    path = Path(path)
    if not path.name.startswith("Dataset5"):
        raise ValueError("endpoint/joint representation control is defined for Dataset 5")
    with h5py.File(path, "r") as handle:
        event_times = _dataset5_events(handle)
        kinematic_times, kinematic_values = _dataset5_endpoint_kinematics(handle)
        grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate_hz)
        by_direction: list[np.ndarray] = []
        for movements in event_times:
            trials = np.empty((len(movements), grid.size, 2), dtype=float)
            for trial, event in enumerate(movements):
                targets = event + grid
                for feature in range(2):
                    trials[trial, :, feature] = np.interp(
                        targets, kinematic_times, kinematic_values[:, feature]
                    )
            by_direction.append(trials.mean(axis=0))
    return np.stack(by_direction), grid
