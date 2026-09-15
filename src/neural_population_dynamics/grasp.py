"""Construction of sequential-recording grasp population trajectories."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering

from .io import GraspSession
from .preprocessing import (
    common_relative_grid,
    gaussian_smooth_counts,
    sample_event_window,
    trial_average_by_condition,
)


@dataclass(frozen=True)
class GraspBuildRecord:
    animal_name: str
    dataset_name: str
    source_files: tuple[str, ...]
    session_numbers: tuple[int, ...]
    sampling_rate_hz: float
    alignment_event: str
    window_start_s: float
    window_stop_s_exclusive: float
    smoothing_sigma_ms: float
    neural_area: str
    units_per_session: tuple[int, ...]
    total_units: int
    object_ids: tuple[int, ...]
    cluster_ids: tuple[int, ...]
    cluster_sizes: tuple[int, ...]
    trials_per_cluster_per_session: tuple[tuple[int, ...], ...]
    excluded_trials_per_session: tuple[int, ...]

    def to_dict(self) -> dict:
        return asdict(self)


def _posture_by_object(paths: list[Path]) -> tuple[np.ndarray, np.ndarray]:
    posture_samples: dict[int, list[np.ndarray]] = {}
    for path in paths:
        with GraspSession(path) as session:
            metadata = session.metadata()
            contact = session.event_times("FingerGrasp") - 0.010
            for trial in range(metadata.trial_count):
                angles = session.trial_kinematics("JointAngle", trial)
                times = session.trial_times(trial)
                posture = sample_event_window(
                    angles, times, float(contact[trial]), np.array([0.0])
                )[0]
                posture_samples.setdefault(int(metadata.object_ids[trial]), []).append(posture)
    object_ids = np.asarray(sorted(posture_samples), dtype=int)
    postures = np.stack(
        [np.nanmean(np.stack(posture_samples[object_id]), axis=0) for object_id in object_ids]
    )
    if np.isnan(postures).any():
        raise ValueError("NaN encountered in object posture means")
    return object_ids, postures


def cluster_grasp_objects(paths: list[Path], n_clusters: int = 8) -> dict[int, int]:
    """Ward-cluster object mean postures 10 ms before contact."""
    object_ids, postures = _posture_by_object(paths)
    labels = AgglomerativeClustering(n_clusters=n_clusters, linkage="ward").fit_predict(postures)
    # Stabilize arbitrary estimator labels by ordering clusters on smallest object id.
    ordered_labels = sorted(np.unique(labels), key=lambda label: int(object_ids[labels == label].min()))
    relabel = {old: new for new, old in enumerate(ordered_labels)}
    return {int(object_id): relabel[int(label)] for object_id, label in zip(object_ids, labels)}


def build_sequential_grasp_population(
    paths: list[str | Path],
    *,
    neural_area: str = "M1",
    alignment_event: str = "MaxApp",
    window_start_s: float = -0.35,
    window_stop_s: float = 0.35,
    smoothing_sigma_ms: float = 25.0,
    n_clusters: int | None = 8,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, GraspBuildRecord]:
    """Pool trials within posture cluster and concatenate sequentially recorded units."""
    source_paths = sorted((Path(path) for path in paths), key=lambda path: path.name)
    if not source_paths:
        raise ValueError("at least one grasp session is required")
    if n_clusters is None:
        with GraspSession(source_paths[0]) as first_session:
            object_ids_observed = sorted(
                set(int(value) for value in first_session.metadata().object_ids)
            )
        cluster_map = {
            object_id: condition for condition, object_id in enumerate(object_ids_observed)
        }
        condition_count = len(object_ids_observed)
    else:
        cluster_map = cluster_grasp_objects(source_paths, n_clusters)
        condition_count = n_clusters
    condition_ids = np.arange(condition_count, dtype=int)
    session_rates: list[np.ndarray] = []
    session_kinematics: list[np.ndarray] = []
    session_numbers: list[int] = []
    units_per_session: list[int] = []
    trials_per_session: list[tuple[int, ...]] = []
    excluded_per_session: list[int] = []
    sampling_rate: float | None = None
    animal_name = ""
    dataset_name = ""

    for path in source_paths:
        with GraspSession(path) as session:
            metadata = session.metadata()
            if sampling_rate is None:
                sampling_rate = metadata.sampling_rate_hz
                animal_name = metadata.animal_name
                dataset_name = metadata.dataset_name
            if metadata.sampling_rate_hz != sampling_rate:
                raise ValueError("sessions have different sampling rates")
            if metadata.animal_name != animal_name or metadata.dataset_name != dataset_name:
                raise ValueError("sessions do not belong to one animal/dataset")
            relative_grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate)
            # Extract four Gaussian SDs beyond each analysis edge. Smoothing a
            # short cropped window directly would create artificial boundary
            # behavior in precisely the derivative samples being quantified.
            smoothing_pad_s = 4.0 * smoothing_sigma_ms / 1000.0
            padded_grid = common_relative_grid(
                window_start_s - smoothing_pad_s,
                window_stop_s + smoothing_pad_s,
                sampling_rate,
            )
            pad_samples = int(round(smoothing_pad_s * sampling_rate))
            alignments = session.event_times(alignment_event)
            neural_trials: list[np.ndarray] = []
            kinematic_trials: list[np.ndarray] = []
            labels: list[int] = []
            excluded = 0
            for trial in range(metadata.trial_count):
                times = session.trial_times(trial)
                event = float(alignments[trial])
                target_start = event + float(padded_grid[0])
                target_stop = event + float(padded_grid[-1])
                if target_start < times[0] or target_stop > times[-1]:
                    excluded += 1
                    continue
                neural_trials.append(
                    sample_event_window(
                        session.trial_spike_counts(neural_area, trial), times, event, padded_grid
                    )
                )
                kinematic_trials.append(
                    sample_event_window(
                        session.trial_kinematics("JointAngle", trial), times, event, padded_grid
                    )
                )
                labels.append(cluster_map[int(metadata.object_ids[trial])])
            neural_means, observed_labels, trial_counts = trial_average_by_condition(
                neural_trials, np.asarray(labels)
            )
            kinematic_means, kinematic_labels, _ = trial_average_by_condition(
                kinematic_trials, np.asarray(labels)
            )
            if not np.array_equal(observed_labels, condition_ids):
                raise ValueError(f"not all clusters occur in {path.name}")
            if not np.array_equal(kinematic_labels, condition_ids):
                raise RuntimeError("neural and kinematic condition labels differ")
            rates = gaussian_smooth_counts(
                neural_means, smoothing_sigma_ms, sampling_rate, axis=1
            )
            central = slice(pad_samples, -pad_samples)
            session_rates.append(rates[:, central, :])
            session_kinematics.append(kinematic_means[:, central, :])
            session_numbers.append(metadata.session_number)
            units_per_session.append(rates.shape[2])
            trials_per_session.append(tuple(int(value) for value in trial_counts))
            excluded_per_session.append(excluded)

    assert sampling_rate is not None
    rates = np.concatenate(session_rates, axis=2)
    kinematics = np.mean(np.stack(session_kinematics), axis=0)
    object_ids = tuple(sorted(cluster_map))
    cluster_ids = tuple(cluster_map[object_id] for object_id in object_ids)
    cluster_sizes = tuple(cluster_ids.count(cluster) for cluster in range(condition_count))
    record = GraspBuildRecord(
        animal_name=animal_name,
        dataset_name=dataset_name,
        source_files=tuple(path.name for path in source_paths),
        session_numbers=tuple(session_numbers),
        sampling_rate_hz=sampling_rate,
        alignment_event=alignment_event,
        window_start_s=window_start_s,
        window_stop_s_exclusive=window_stop_s,
        smoothing_sigma_ms=smoothing_sigma_ms,
        neural_area=neural_area,
        units_per_session=tuple(units_per_session),
        total_units=int(rates.shape[2]),
        object_ids=object_ids,
        cluster_ids=cluster_ids,
        cluster_sizes=cluster_sizes,
        trials_per_cluster_per_session=tuple(trials_per_session),
        excluded_trials_per_session=tuple(excluded_per_session),
    )
    return rates, kinematics, relative_grid, record


def build_sequential_grasp_kinematics(
    paths: list[str | Path],
    *,
    alignment_event: str = "MaxApp",
    window_start_s: float = -0.2,
    window_stop_s: float = 0.1,
    n_clusters: int | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Build trial-averaged joint angles and released joint velocities.

    Two extra samples are retained internally before differentiating velocity
    so acceleration at the reported window edges is not a padding artifact.
    """
    source_paths = sorted((Path(path) for path in paths), key=lambda path: path.name)
    if not source_paths:
        raise ValueError("at least one grasp session is required")
    with GraspSession(source_paths[0]) as first_session:
        first_metadata = first_session.metadata()
        object_ids = sorted(set(int(value) for value in first_metadata.object_ids))
        sampling_rate = first_metadata.sampling_rate_hz
    if n_clusters is None:
        condition_map = {object_id: index for index, object_id in enumerate(object_ids)}
    else:
        condition_map = cluster_grasp_objects(source_paths, n_clusters)
    condition_ids = np.arange(len(set(condition_map.values())))
    pad_s = 2.0 / sampling_rate
    padded_grid = common_relative_grid(
        window_start_s - pad_s, window_stop_s + pad_s, sampling_rate
    )
    pad_samples = 2
    session_angles: list[np.ndarray] = []
    session_velocities: list[np.ndarray] = []
    for path in source_paths:
        with GraspSession(path) as session:
            metadata = session.metadata()
            alignments = session.event_times(alignment_event)
            angle_trials: list[np.ndarray] = []
            velocity_trials: list[np.ndarray] = []
            labels: list[int] = []
            for trial in range(metadata.trial_count):
                times = session.trial_times(trial)
                event = float(alignments[trial])
                target_start = event + float(padded_grid[0])
                target_stop = event + float(padded_grid[-1])
                if target_start < times[0] or target_stop > times[-1]:
                    continue
                angle_trials.append(
                    sample_event_window(
                        session.trial_kinematics("JointAngle", trial),
                        times,
                        event,
                        padded_grid,
                    )
                )
                velocity_trials.append(
                    sample_event_window(
                        session.trial_kinematics("JointVelocity", trial),
                        times,
                        event,
                        padded_grid,
                    )
                )
                labels.append(condition_map[int(metadata.object_ids[trial])])
            angle_means, observed, _ = trial_average_by_condition(
                angle_trials, np.asarray(labels)
            )
            velocity_means, velocity_labels, _ = trial_average_by_condition(
                velocity_trials, np.asarray(labels)
            )
            if not np.array_equal(observed, condition_ids) or not np.array_equal(
                velocity_labels, condition_ids
            ):
                raise ValueError(f"not all kinematic conditions occur in {path.name}")
            session_angles.append(angle_means)
            session_velocities.append(velocity_means)
    angles = np.mean(np.stack(session_angles), axis=0)
    velocities = np.mean(np.stack(session_velocities), axis=0)
    acceleration = np.gradient(velocities, 1.0 / sampling_rate, axis=1, edge_order=2)
    central = slice(pad_samples, -pad_samples)
    state = np.concatenate(
        [angles[:, central, :], velocities[:, central, :], acceleration[:, central, :]],
        axis=2,
    )
    grid = common_relative_grid(window_start_s, window_stop_s, sampling_rate)
    return state, grid, condition_ids
