"""Cross-platform, resumable downloader for the frozen Zenodo record."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _md5(path: Path) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _checked_path(value: str, *, directory: bool) -> Path:
    path = (ROOT / value).resolve()
    if not path.is_relative_to(ROOT):
        raise ValueError(f"path must remain inside repository: {path}")
    if not directory and not path.is_file():
        raise FileNotFoundError(path)
    return path


def _download(url: str, partial: Path, expected_size: int) -> None:
    offset = partial.stat().st_size if partial.exists() else 0
    if offset > expected_size:
        raise ValueError(f"partial file is larger than expected and was preserved: {partial}")
    request = urllib.request.Request(url)
    if offset:
        request.add_header("Range", f"bytes={offset}-")
    with urllib.request.urlopen(request, timeout=120) as response:
        append = offset > 0 and getattr(response, "status", None) == 206
        mode = "ab" if append else "wb"
        with partial.open(mode) as stream:
            while block := response.read(1024 * 1024):
                stream.write(block)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--record", default="audits/zenodo_record_4147456.json")
    parser.add_argument("--destination", default="data/raw/suresh2020")
    parser.add_argument("--manifest", default="audits/data_manifest.csv")
    args = parser.parse_args()
    record_path = _checked_path(args.record, directory=False)
    destination = _checked_path(args.destination, directory=True)
    destination.mkdir(parents=True, exist_ok=True)
    manifest_path = (ROOT / args.manifest).resolve()
    if not manifest_path.is_relative_to(ROOT):
        raise ValueError("manifest path must remain inside repository")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    rows = []
    for entry in sorted(record["files"], key=lambda item: item["key"]):
        target = destination / entry["key"]
        partial = target.with_name(target.name + ".part")
        expected_md5 = entry["checksum"].removeprefix("md5:").lower()
        if target.exists():
            if target.stat().st_size != entry["size"] or _md5(target) != expected_md5:
                raise ValueError(f"existing target failed checks and was preserved: {target}")
            print(f"VERIFIED existing {target.name}", flush=True)
        else:
            print(f"DOWNLOAD/RESUME {target.name}", flush=True)
            _download(entry["links"]["self"], partial, int(entry["size"]))
            if partial.stat().st_size != entry["size"]:
                raise ValueError(f"size mismatch; partial preserved: {partial}")
            if _md5(partial) != expected_md5:
                raise ValueError(f"MD5 mismatch; partial preserved: {partial}")
            partial.replace(target)
            print(f"VERIFIED new {target.name}", flush=True)
        rows.append(
            {
                "file": entry["key"],
                "source_url": entry["links"]["self"],
                "expected_bytes": entry["size"],
                "actual_bytes": target.stat().st_size,
                "expected_md5": expected_md5,
                "actual_md5": _md5(target),
                "verified_utc": datetime.now(timezone.utc).isoformat(),
                "zenodo_record": record["id"],
                "dataset_doi": record["metadata"]["doi"],
            }
        )
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"All {len(rows)} files verified; manifest: {manifest_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
