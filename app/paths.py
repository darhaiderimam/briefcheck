from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES_DIR = ROOT / "examples"
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"


def resolve_safe_path(path: str) -> Path:
    """Resolve a path that must remain under examples/."""
    root = EXAMPLES_DIR.resolve()
    candidate = Path(path)
    if not candidate.is_absolute():
        candidate = root / path.replace("\\", "/").lstrip("/")

    resolved = candidate.resolve()
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError("Path must be under examples/.") from exc

    if not resolved.is_file():
        raise ValueError(f"File not found under examples/: {path}")

    return resolved


def read_json_file(path: str) -> dict:
    resolved = resolve_safe_path(path)
    data = json.loads(resolved.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("brief_path must contain a JSON object.")
    return data


def read_text_file(path: str) -> str:
    return resolve_safe_path(path).read_text(encoding="utf-8")


def load_example(relative: str) -> str:
    path = EXAMPLES_DIR / relative
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")
