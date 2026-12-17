#!/usr/bin/env python3
"""Export FastAPI OpenAPI schema to openapi.yaml at the repo root."""

from __future__ import annotations

from pathlib import Path

import yaml

from app.main import app


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    schema = app.openapi()
    target = root / "openapi.yaml"
    target.write_text(
        yaml.safe_dump(schema, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
