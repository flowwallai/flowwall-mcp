#!/usr/bin/env python3
"""Offline repository validator and public sanitization gate for flowwallai/flowwall-mcp.

Zero external dependencies (Python 3 stdlib only). Checks:
  1. SemVer format in VERSION and parity across all manifests & SKILL.md metadata.
  2. agentskills.io SKILL.md frontmatter, directory name parity, line caps, and local links.
  3. JSON/YAML structure of server.json, glama.json, smithery.yaml, .mcp.json,
     .claude-plugin/{plugin,marketplace}.json, and manifests/mcp-contract.json.
  4. Public sanitization & anti-drift red lines (zero internal identifiers, zero positive credit prices).
  5. Backticked MCP tool reference accuracy against manifests/mcp-contract.json.
  6. Python syntax compilation of all helper scripts.
"""

from __future__ import annotations

import json
import py_compile
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_MCP_URL = "https://www.flowwall.ai/api/mcp"
SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+$")
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

FORBIDDEN_STRINGS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("internal upstream prefix", re.compile(r"\b(?:inference_ai|xolotl|google_vertex)\b", re.IGNORECASE)),
    ("internal repository path", re.compile(r"aigc_platform_website|E:\\\\?FlowWallProject|gitlab", re.IGNORECASE)),
    ("non-org personal handle", re.compile(r"\bchengcczzjj\b", re.IGNORECASE)),
    (
        "private IPv4 literal",
        re.compile(
            r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|"
            r"172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|100\.64\.\d{1,3}\.\d{1,3})\b"
        ),
    ),
    (
        "hardcoded positive credit price",
        re.compile(r"\b[1-9]\d*\s*credits?\b", re.IGNORECASE),
    ),
)

TOOL_VERB_PREFIXES = (
    "explore_",
    "list_",
    "get_",
    "create_",
    "rename_",
    "delete_",
    "inspect_",
    "add_",
    "update_",
    "connect_",
    "disconnect_",
    "move_",
    "arrange_",
    "group_",
    "ungroup_",
    "run_",
    "generate_",
    "estimate_",
    "upscale_",
    "expand_",
    "write_",
    "patch_",
    "read_",
    "set_",
    "apply_",
    "preview_",
    "chat_",
    "export_",
    "save_",
    "import_",
    "open_",
    "request_",
    "confirm_",
    "design_",
    "clone_",
    "publish_",
    "finish_",
)

NON_TOOL_SNAKE_ALLOWLIST = {
    "run_id",
    "preview_text",
    "set_overlay",
    "open_url",
    "update_mask",
    "export_handle",
    "get_async",
}


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str, list[str]]:
    errors: list[str] = []
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["Missing opening YAML frontmatter delimiter '---'."]
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text, ["Missing closing YAML frontmatter delimiter '---'."]

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    data: dict[str, Any] = {}
    current_map: str | None = None

    for raw_line in fm_lines:
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()
        if ":" not in stripped:
            errors.append(f"Invalid YAML frontmatter line: {raw_line!r}")
            continue
        key, val = stripped.split(":", 1)
        key = key.strip()
        val = val.strip()
        if indent == 0:
            if val == "":
                data[key] = {}
                current_map = key
            else:
                current_map = None
                data[key] = val.strip('"').strip("'")
        elif current_map and isinstance(data.get(current_map), dict):
            data[current_map][key] = val.strip('"').strip("'")
        else:
            errors.append(f"Unexpected indentation in YAML frontmatter: {raw_line!r}")
    return data, body, errors


def check_manifests(expected_version: str) -> tuple[list[str], set[str], set[str]]:
    errors: list[str] = []

    def _load_json(rel: str) -> Any:
        p = REPO_ROOT / rel
        if not p.is_file():
            errors.append(f"Missing required file: {rel}")
            return None
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")
            return None

    server = _load_json("server.json")
    if isinstance(server, dict):
        if server.get("version") != expected_version:
            errors.append(f"server.json version {server.get('version')!r} != VERSION {expected_version!r}")
        if "packages" in server:
            errors.append("server.json must omit 'packages' for a purely remote MCP server.")
        remotes = server.get("remotes") or []
        if not remotes or not isinstance(remotes, list):
            errors.append("server.json must declare a non-empty 'remotes' array.")
        else:
            r0 = remotes[0]
            if r0.get("type") != "streamable-http":
                errors.append(f"server.json remotes[0].type must be 'streamable-http', got {r0.get('type')!r}")
            if r0.get("url") != EXPECTED_MCP_URL:
                errors.append(f"server.json remotes[0].url must be {EXPECTED_MCP_URL!r}, got {r0.get('url')!r}")

    glama = _load_json("glama.json")
    if isinstance(glama, dict):
        maintainers = glama.get("maintainers")
        if not isinstance(maintainers, list) or not maintainers or any(not str(m).strip() for m in maintainers):
            errors.append("glama.json 'maintainers' must be a non-empty list of GitHub usernames.")

    mcp_json = _load_json(".mcp.json")
    if isinstance(mcp_json, dict):
        fw = (mcp_json.get("mcpServers") or {}).get("flowwall")
        if not isinstance(fw, dict):
            errors.append(".mcp.json missing mcpServers.flowwall object.")
        else:
            if fw.get("type") not in {"http", "streamable-http"}:
                errors.append(".mcp.json mcpServers.flowwall MUST explicitly declare 'type': 'http'.")
            if fw.get("url") != EXPECTED_MCP_URL:
                errors.append(f".mcp.json url must be {EXPECTED_MCP_URL!r}, got {fw.get('url')!r}")

    plugin = _load_json(".claude-plugin/plugin.json")
    if isinstance(plugin, dict):
        if plugin.get("version") != expected_version:
            errors.append(f"plugin.json version {plugin.get('version')!r} != VERSION {expected_version!r}")
        if plugin.get("skills") != "./skills":
            errors.append("plugin.json 'skills' should be './skills'.")
        p_fw = (plugin.get("mcpServers") or {}).get("flowwall") if isinstance(plugin.get("mcpServers"), dict) else None
        if not p_fw or p_fw.get("type") not in {"http", "streamable-http"} or p_fw.get("url") != EXPECTED_MCP_URL:
            errors.append("plugin.json mcpServers.flowwall must use type='http' and official remote URL.")

    marketplace = _load_json(".claude-plugin/marketplace.json")
    if isinstance(marketplace, dict):
        meta_ver = (marketplace.get("metadata") or {}).get("version")
        if meta_ver != expected_version:
            errors.append(f"marketplace.json metadata.version {meta_ver!r} != VERSION {expected_version!r}")
        plugins = marketplace.get("plugins") or []
        if not plugins or not isinstance(plugins, list):
            errors.append("marketplace.json must define at least one plugin entry.")
        else:
            p0 = plugins[0]
            if p0.get("source") != "./":
                errors.append(f"marketplace.json plugins[0].source must be './', got {p0.get('source')!r}")
            if p0.get("version") != expected_version:
                errors.append(f"marketplace.json plugins[0].version {p0.get('version')!r} != VERSION {expected_version!r}")

    smithery_path = REPO_ROOT / "smithery.yaml"
    if not smithery_path.is_file():
        errors.append("Missing required file: smithery.yaml")
    else:
        s_text = smithery_path.read_text(encoding="utf-8")
        if not re.search(r'type:\s*["\']?http["\']?', s_text):
            errors.append("smithery.yaml must specify type: \"http\".")
        if EXPECTED_MCP_URL not in s_text:
            errors.append(f"smithery.yaml must reference {EXPECTED_MCP_URL}.")

    contract = _load_json("manifests/mcp-contract.json")
    valid_tools: set[str] = set()
    valid_error_codes: set[str] = set()
    if isinstance(contract, dict):
        if contract.get("version") != expected_version:
            errors.append(f"mcp-contract.json version {contract.get('version')!r} != VERSION {expected_version!r}")
        tools = contract.get("tools") or []
        if len(tools) != 66:
            errors.append(f"mcp-contract.json expected 66 tools, found {len(tools)}.")
        valid_tools = {str(t) for t in tools}
        valid_error_codes = {str(e) for e in (contract.get("error_codes") or [])}

    return errors, valid_tools, valid_error_codes


def check_skills(expected_version: str, valid_tools: set[str], valid_error_codes: set[str]) -> list[str]:
    errors: list[str] = []
    skills_dir = REPO_ROOT / "skills"
    if not skills_dir.is_dir():
        return ["Missing skills/ directory."]

    skill_dirs = sorted([d for d in skills_dir.iterdir() if d.is_dir()])
    if not skill_dirs:
        return ["skills/ contains no skill subdirectories."]

    for sdir in skill_dirs:
        skill_md = sdir / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"Missing SKILL.md in {sdir.relative_to(REPO_ROOT)}")
            continue
        raw = skill_md.read_text(encoding="utf-8")
        lines = raw.splitlines()
        if len(lines) >= 500:
            errors.append(f"{skill_md.relative_to(REPO_ROOT)} has {len(lines)} lines (must stay < 500).")

        fm, body, fm_errs = _parse_frontmatter(raw)
        for err in fm_errs:
            errors.append(f"{skill_md.relative_to(REPO_ROOT)}: {err}")

        name = fm.get("name", "")
        if name != sdir.name:
            errors.append(f"{skill_md.relative_to(REPO_ROOT)}: frontmatter name {name!r} != folder name {sdir.name!r}")
        if not SKILL_NAME_RE.match(name) or len(name) > 64:
            errors.append(f"{skill_md.relative_to(REPO_ROOT)}: invalid skill name {name!r}")

        desc = fm.get("description", "")
        if not desc or len(desc) > 1024:
            errors.append(f"{skill_md.relative_to(REPO_ROOT)}: description missing or exceeds 1024 chars ({len(desc)}).")

        meta = fm.get("metadata") if isinstance(fm.get("metadata"), dict) else {}
        if meta.get("version") != expected_version:
            errors.append(
                f"{skill_md.relative_to(REPO_ROOT)}: metadata.version {meta.get('version')!r} != VERSION {expected_version!r}"
            )

        # Verify local markdown / script links exist
        for link_target in re.findall(r"\[[^\]]+\]\(((?:references|scripts)/[^)#]+)\)", body):
            if not (sdir / link_target).is_file():
                errors.append(f"{skill_md.relative_to(REPO_ROOT)}: broken local link {link_target!r}")

    # Verify backticked MCP tool references across all skill markdown files
    if valid_tools:
        for md_file in sorted(skills_dir.rglob("*.md")):
            text = md_file.read_text(encoding="utf-8")
            rel = md_file.relative_to(REPO_ROOT)
            # Explicit function call syntax: `identifier(...)`
            for fn in re.findall(r"`([a-z][a-z0-9_]+)\([^`]*\)`", text):
                if fn not in valid_tools and fn not in NON_TOOL_SNAKE_ALLOWLIST:
                    errors.append(f"{rel}: unknown MCP tool call `{fn}(...)` not in mcp-contract.json")
            # Bare verb-prefixed snake_case identifiers
            for tok in re.findall(r"`([a-z][a-z0-9_]+)`", text):
                if (
                    tok in NON_TOOL_SNAKE_ALLOWLIST
                    or tok in valid_error_codes
                    or tok.endswith(("_id", "_ids", "_url", "_urls", "_mode", "_count", "_spent"))
                ):
                    continue
                if any(tok.startswith(prefix) for prefix in TOOL_VERB_PREFIXES) and tok not in valid_tools:
                    errors.append(f"{rel}: unknown tool-like token `{tok}` not in mcp-contract.json")

    return errors


def check_sanitization_and_python() -> list[str]:
    errors: list[str] = []
    skip_dirs = {".git", "__pycache__", ".flowwall-tmp", "node_modules"}
    text_exts = {".md", ".json", ".yaml", ".yml", ".py", ".csv", ".txt", ".toml"}

    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in skip_dirs for part in path.parts):
            continue
        rel = path.relative_to(REPO_ROOT)
        if rel.as_posix() == "scripts/validate_repo.py":
            continue
        if path.suffix.lower() in text_exts or path.name in {"VERSION", "LICENSE", ".gitignore"}:
            content = path.read_text(encoding="utf-8", errors="replace")
            for label, pattern in FORBIDDEN_STRINGS:
                hits = pattern.findall(content)
                if hits:
                    errors.append(f"{rel}: sanitization failure ({label}): {hits[:3]}")
        if path.suffix.lower() == ".py":
            try:
                py_compile.compile(str(path), doraise=True)
            except py_compile.PyCompileError as exc:
                errors.append(f"{rel}: Python syntax error: {exc}")

    # Compile validate_repo.py itself too
    try:
        py_compile.compile(str(Path(__file__).resolve()), doraise=True)
    except py_compile.PyCompileError as exc:
        errors.append(f"scripts/validate_repo.py: Python syntax error: {exc}")

    return errors


def main() -> int:
    version_path = REPO_ROOT / "VERSION"
    if not version_path.is_file():
        print("[FAIL] Missing VERSION file.")
        return 1
    expected_version = version_path.read_text(encoding="utf-8").strip()
    if not SEMVER_RE.match(expected_version):
        print(f"[FAIL] Invalid SemVer in VERSION: {expected_version!r}")
        return 1

    manifest_errors, valid_tools, valid_error_codes = check_manifests(expected_version)
    skill_errors = check_skills(expected_version, valid_tools, valid_error_codes)
    lint_errors = check_sanitization_and_python()

    checks = {
        "manifests_and_parity": manifest_errors,
        "skills_spec_and_tools": skill_errors,
        "sanitization_and_python": lint_errors,
    }
    total = sum(len(v) for v in checks.values())
    for name, errs in checks.items():
        status = "PASS" if not errs else f"FAIL ({len(errs)})"
        print(f"[{status}] {name}")
        for err in errs:
            print(f"  - {err}")
    print(f"Summary (v{expected_version}): {'ALL PASSED' if total == 0 else f'{total} issue(s) found'}")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
