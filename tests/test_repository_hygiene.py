import re
import os
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def _versioned_text_files():
    prune_names = {
        ".git",
        ".venv",
        ".pytest_cache",
        ".uv-cache",
        "__pycache__",
        "jPCA_ForDistribution",
    }
    allowed = {".md", ".py", ".toml", ".yaml", ".yml", ".csv", ".json"}
    for directory, names, files in os.walk(ROOT):
        directory_path = Path(directory)
        names[:] = [
            name
            for name in names
            if name not in prune_names
            and (directory_path / name) not in {ROOT / "data" / "raw", ROOT / "data" / "processed"}
        ]
        for name in files:
            path = directory_path / name
            if path.suffix.lower() in allowed:
                yield path


def test_markdown_local_links_resolve():
    failures = []
    for path in _versioned_text_files():
        if path.suffix.lower() != ".md":
            continue
        text = path.read_text(encoding="utf-8")
        for target in MARKDOWN_LINK.findall(text):
            target = target.strip("<>").split("#", 1)[0]
            if not target or "://" in target or target.startswith("mailto:"):
                continue
            resolved = (path.parent / target).resolve()
            if not resolved.exists():
                failures.append(f"{path.relative_to(ROOT)} -> {target}")
    assert not failures, "broken local links:\n" + "\n".join(failures)


def test_release_text_has_no_local_home_paths_or_secret_assignments():
    home_patterns = ("c:/users/", "c:\\users\\", "/home/")
    secret_assignment = re.compile(
        r"(?i)(api[_-]?key|access[_-]?token|password|private[_-]?key)\s*[:=]\s*['\"][^'\"]+"
    )
    failures = []
    for path in _versioned_text_files():
        if path == Path(__file__).resolve():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        lowered = text.lower()
        if any(pattern in lowered for pattern in home_patterns) or secret_assignment.search(text):
            failures.append(str(path.relative_to(ROOT)))
    assert not failures, "machine paths or possible secrets: " + ", ".join(failures)
