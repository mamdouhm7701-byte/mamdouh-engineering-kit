#!/usr/bin/env python3
"""Measure always-on instruction size. Does not install the kit."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def always_rules(rules_dir: Path) -> list[tuple[str, int]]:
    found = []
    for path in sorted(rules_dir.glob("*.mdc")):
        text = path.read_text(encoding="utf-8")
        front = text.split("---", 2)[1] if text.startswith("---") else ""
        if "alwaysApply: true" in front:
            found.append((path.name, len(text.encode("utf-8"))))
    return found


def main() -> None:
    rules = always_rules(ROOT / "rules")
    payload = {
        "alwaysApplyFiles": len(rules),
        "alwaysApplyBytes": sum(size for _, size in rules),
        "files": [{"name": name, "bytes": size} for name, size in rules],
        "skillDescriptions": len(list((ROOT / "skills").rglob("SKILL.md"))),
        "agents": len(list((ROOT / "agents").glob("*.md"))),
    }
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
