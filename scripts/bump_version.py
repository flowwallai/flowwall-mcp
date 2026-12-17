#!/usr/bin/env python3
"""Synchronize SemVer across VERSION, registry manifests, and all SKILL.md files.

Usage:
  python scripts/bump_version.py --check
  python scripts/bump_version.py 0.2.0
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")


def _read_version_file() -> str:
    return (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()


def _collect_versions() -> dict[str, str]:
    found: dict[str, str] = {"VERSION": _read_version_file()}
    found["server.json"] = json.loads((REPO_ROOT / "server.json").read_text(encoding="utf-8")).get("version", "")
    found[".claude-plugin/plugin.json"] = json.loads(
        (REPO_ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8")
    ).get("version", "")
    mkt = json.loads((REPO_ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    found[".claude-plugin/marketplace.json#metadata"] = (mkt.get("metadata") or {}).get("version", "")
    plugins = mkt.get("plugins") or []
    found[".claude-plugin/marketplace.json#plugins[0]"] = plugins[0].get("version", "") if plugins else ""
    found["manifests/mcp-contract.json"] = json.loads(
        (REPO_ROOT / "manifests/mcp-contract.json").read_text(encoding="utf-8")
    ).get("version", "")

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    rm = re.search(r"img\.shields\.io/badge/version-([0-9]+\.[0-9]+\.[0-9]+)-blue\.svg", readme)
    if rm:
        found["README.md#badge"] = rm.group(1)

    for skill_md in sorted((REPO_ROOT / "skills").glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8")
        rel = skill_md.relative_to(REPO_ROOT).as_posix()
        m = re.search(r'(?m)^\s+version:\s*["\']?([^"\'\r\n]+)["\']?\s*$', text)
        found[rel] = m.group(1).strip() if m else ""
        inline_m = re.search(r"newer `recommended_skills_version` than `([0-9]+\.[0-9]+\.[0-9]+)`", text)
        if inline_m:
            found[f"{rel}#inline"] = inline_m.group(1)
    return found


def bump_all(new_version: str) -> list[str]:
    if not SEMVER_RE.match(new_version):
        raise ValueError(f"Version must follow X.Y.Z SemVer, got {new_version!r}")

    updated: list[str] = []
    (REPO_ROOT / "VERSION").write_text(new_version + "\n", encoding="utf-8")
    updated.append("VERSION")

    for rel in ("server.json", ".claude-plugin/plugin.json", "manifests/mcp-contract.json"):
        p = REPO_ROOT / rel
        obj = json.loads(p.read_text(encoding="utf-8"))
        obj["version"] = new_version
        p.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        updated.append(rel)

    mkt_path = REPO_ROOT / ".claude-plugin/marketplace.json"
    mkt = json.loads(mkt_path.read_text(encoding="utf-8"))
    if isinstance(mkt.get("metadata"), dict):
        mkt["metadata"]["version"] = new_version
    for item in mkt.get("plugins") or []:
        if isinstance(item, dict):
            item["version"] = new_version
    mkt_path.write_text(json.dumps(mkt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    updated.append(".claude-plugin/marketplace.json")

    readme_path = REPO_ROOT / "README.md"
    if readme_path.is_file():
        readme_raw = readme_path.read_text(encoding="utf-8")
        readme_new = re.sub(
            r"(img\.shields\.io/badge/version-)[0-9]+\.[0-9]+\.[0-9]+(-blue\.svg)",
            rf"\g<1>{new_version}\g<2>",
            readme_raw,
        )
        readme_new = re.sub(
            r'(alt="Version )[0-9]+\.[0-9]+\.[0-9]+(")',
            rf"\g<1>{new_version}\g<2>",
            readme_new,
        )
        if readme_new != readme_raw:
            readme_path.write_text(readme_new, encoding="utf-8", newline="\n")
            updated.append("README.md")

    for skill_md in sorted((REPO_ROOT / "skills").glob("*/SKILL.md")):
        raw = skill_md.read_text(encoding="utf-8")
        new_raw, count = re.subn(
            r'(?m)^(\s+version:\s*)(["\']?)[^"\'\r\n]+\2(\s*)$',
            rf'\g<1>"{new_version}"\g<3>',
            raw,
            count=1,
        )
        if count != 1:
            raise RuntimeError(f"Could not update metadata.version in {skill_md}")
        new_raw = re.sub(
            r"(newer `recommended_skills_version` than `)[0-9]+\.[0-9]+\.[0-9]+(`)",
            rf"\g<1>{new_version}\g<2>",
            new_raw,
        )
        skill_md.write_text(new_raw, encoding="utf-8", newline="\n")
        updated.append(skill_md.relative_to(REPO_ROOT).as_posix())

    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check or bump synchronized version across flowwall-mcp.")
    parser.add_argument("version", nargs="?", help="New SemVer string, e.g. 0.2.0")
    parser.add_argument("--check", action="store_true", help="Verify all version strings match VERSION.")
    args = parser.parse_args(argv)

    if args.check:
        versions = _collect_versions()
        expected = versions["VERSION"]
        mismatches = {k: v for k, v in versions.items() if v != expected}
        if mismatches or not SEMVER_RE.match(expected):
            print(f"[FAIL] Expected version {expected!r}; mismatches: {json.dumps(mismatches, indent=2)}")
            return 1
        print(f"[PASS] All {len(versions)} targets match VERSION {expected}")
        return 0

    if not args.version:
        parser.error("Provide a target version (e.g. 0.2.0) or --check.")
        return 2

    updated = bump_all(args.version)
    print(f"Bumped {len(updated)} files to {args.version}. Remember to update CHANGELOG.md before tagging.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
