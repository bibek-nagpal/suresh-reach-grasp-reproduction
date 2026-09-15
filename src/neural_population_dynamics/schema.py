"""Create a compact, auditable inventory of downloaded MAT files."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import h5py
from scipy.io import loadmat, whosmat

from .io import GraspSession, is_mat_v73
from .reach import _dataset5_events, _dataset6_events, _unit_spike_times


def _inspect_reach(path: Path) -> dict:
    with h5py.File(path, "r") as handle:
        names, _ = _unit_spike_times(handle)
        dataset = "Dataset5" if path.name.startswith("Dataset5") else "Dataset6"
        events = _dataset5_events(handle) if dataset == "Dataset5" else _dataset6_events(handle)
        motor_channels = int(handle["MIchans"].size)
        top_level = sorted(key for key in handle.keys() if key != "#refs#")
    return {
        "mat_format": "7.3/HDF5",
        "dataset": dataset,
        "animal": "Monkey4" if dataset == "Dataset5" else "Monkey5",
        "top_level_variables": top_level,
        "motor_channel_count": motor_channels,
        "released_motor_unit_count": len(names),
        "successful_trials_per_direction": [int(len(values)) for values in events],
        "direction_degrees": [0, 45, 90, 135, 180, 225, 270, 315],
        "sampling_rate_neural_analysis_hz": 100,
        "sampling_rate_kinematics_raw_hz": 500,
    }


def _inspect_lfads(path: Path) -> dict:
    data = loadmat(path, simplify_cells=True, variable_names=["Data"])["Data"]
    groups = {}
    for task in ("reach", "grasp"):
        entries = data[task]
        if isinstance(entries, dict):
            entries = [entries]
        groups[task] = [
            {
                "index": index,
                "time_shape": list(entry["time"].shape),
                "inferred_rates_shape": list(entry["infRates"].shape),
                "raw_counts_shape": list(entry["rawCounts"].shape),
                "factors_shape": list(entry["factors"].shape),
                "condition_ids_shape": list(entry["conditionIDs"].shape),
                "bin_width_ms": int(entry["ninWidthMs"]),
                "factor_count": int(entry["nFactors"]),
                "neuron_count": int(entry["nNeurons"]),
                "trial_count": int(entry["nTrials"]),
            }
            for index, entry in enumerate(entries)
        ]
    return {"mat_format": "pre-7.3", "artifact": "released LFADS outputs", "groups": groups}


def inspect_file(path: Path) -> dict:
    base = {"file": path.name, "size_bytes": path.stat().st_size}
    if is_mat_v73(path):
        with h5py.File(path, "r") as handle:
            is_grasp = "TrialCount" in handle and "ObjectInd" in handle
        if not is_grasp:
            return base | _inspect_reach(path)
        with GraspSession(path) as session:
            metadata = session.metadata()
        return base | {
            "mat_format": "7.3/HDF5",
            "dataset": metadata.dataset_name,
            "animal": metadata.animal_name,
            "session_number": metadata.session_number,
            "sampling_rate_hz": metadata.sampling_rate_hz,
            "trial_count": metadata.trial_count,
            "unique_object_ids": sorted(set(int(value) for value in metadata.object_ids)),
            "event_names": list(metadata.event_names),
            "neural_areas": list(metadata.neural_areas),
            "units_per_area": metadata.units_per_area,
            "joint_count": len(metadata.joint_names),
            "muscle_count": len(metadata.muscle_names),
        }
    if path.name == "lfads_data.mat":
        return base | _inspect_lfads(path)
    variables = [
        {"name": name, "shape": list(shape), "matlab_class": matlab_class}
        for name, shape, matlab_class in whosmat(path)
    ]
    return base | {"mat_format": "pre-7.3", "variables": variables}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("data_dir", type=Path, nargs="?", default=Path("data/raw/suresh2020"))
    parser.add_argument("--output", type=Path, default=Path("audits/dataset_schema.json"))
    args = parser.parse_args()
    files = sorted(path for path in args.data_dir.glob("*.mat") if not path.name.endswith(".part"))
    inventory = {"file_count": len(files), "files": [inspect_file(path) for path in files]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(inventory, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output} ({len(files)} files)")


if __name__ == "__main__":
    main()
