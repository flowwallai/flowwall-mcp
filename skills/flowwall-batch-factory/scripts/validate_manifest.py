#!/usr/bin/env python3
"""Zero-dependency batch production ledger initializer & validator for FlowWall MCP.

Usage:
  # Bootstrap a manifest from a CSV input table
  python validate_manifest.py --init-from-csv skus.csv --out batch-manifest.json --id-col sku_id

  # Validate an existing manifest and print resume/status counts
  python validate_manifest.py --validate batch-manifest.json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

VALID_STATUSES = {"pending", "uploaded", "running", "needs_export", "completed", "failed"}
VALID_MODES = {"template", "lanes"}


def init_from_csv(
    csv_path: Path,
    out_path: Path,
    *,
    id_col: str,
    mode: str,
    campaign: str | None,
) -> dict[str, Any]:
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("CSV file has no header row.")
        if id_col not in reader.fieldnames:
            raise ValueError(f"ID column '{id_col}' not found in CSV headers: {reader.fieldnames}")

        rows: list[dict[str, Any]] = []
        seen_ids: set[str] = set()
        for idx, raw_row in enumerate(reader, start=1):
            row_id = str(raw_row.get(id_col) or "").strip()
            if not row_id:
                raise ValueError(f"CSV row {idx} has an empty '{id_col}' value.")
            if row_id in seen_ids:
                raise ValueError(f"Duplicate '{id_col}' value found in CSV: '{row_id}'.")
            seen_ids.add(row_id)

            inputs = {
                str(k): (v.strip() if isinstance(v, str) else v)
                for k, v in raw_row.items()
                if k is not None and k != id_col and str(v or "").strip() != ""
            }
            rows.append(
                {
                    "row_id": row_id,
                    "status": "pending",
                    "inputs": inputs,
                    "uploaded_assets": {},
                    "flow_id": None,
                    "target_node_ids": [],
                    "run_id": None,
                    "output_urls": {},
                    "local_deliverable": None,
                    "credits_spent": None,
                    "error": None,
                }
            )

    manifest = {
        "schema_version": "1.0",
        "campaign": campaign or csv_path.stem,
        "mode": mode,
        "flow_id": None,
        "template_id": None,
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "assets_cache": {},
        "rows": rows,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def validate_manifest(manifest_path: Path) -> dict[str, Any]:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Manifest file not found: {manifest_path}")

    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {"ok": False, "errors": ["Manifest root must be a JSON object."], "warnings": []}

    mode = data.get("mode")
    if mode not in VALID_MODES:
        errors.append(f"Invalid or missing 'mode': {mode!r} (expected one of {sorted(VALID_MODES)}).")

    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        errors.append("'rows' must be a non-empty JSON array.")
        rows = []

    seen_ids: set[str] = set()
    counts: dict[str, int] = {s: 0 for s in sorted(VALID_STATUSES)}
    resume_run_ids: list[dict[str, str]] = []
    top_flow_id = data.get("flow_id")

    for idx, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"rows[{idx}] must be an object.")
            continue
        rid = str(row.get("row_id") or "").strip()
        if not rid:
            errors.append(f"rows[{idx}] is missing non-empty 'row_id'.")
        elif rid in seen_ids:
            errors.append(f"Duplicate row_id {rid!r} at rows[{idx}].")
        else:
            seen_ids.add(rid)

        status = str(row.get("status") or "").strip()
        if status not in VALID_STATUSES:
            errors.append(f"Row {rid or idx}: invalid status {status!r} (expected {sorted(VALID_STATUSES)}).")
        else:
            counts[status] += 1

        row_flow_id = row.get("flow_id") or top_flow_id
        run_id = row.get("run_id")

        if status == "running":
            if not run_id:
                errors.append(f"Row {rid or idx}: status is 'running' but 'run_id' is missing.")
            if not row_flow_id:
                errors.append(f"Row {rid or idx}: status is 'running' but 'flow_id' is missing.")
            if run_id and row_flow_id:
                resume_run_ids.append({"row_id": rid, "flow_id": str(row_flow_id), "run_id": str(run_id)})

        if status == "completed" and not row.get("output_urls") and not row.get("local_deliverable"):
            warnings.append(f"Row {rid or idx}: marked 'completed' without 'output_urls' or 'local_deliverable'.")

        if status == "uploaded" and not row.get("target_node_ids"):
            warnings.append(f"Row {rid or idx}: status is 'uploaded' but 'target_node_ids' is empty.")

    return {
        "ok": len(errors) == 0,
        "manifest": str(manifest_path),
        "mode": mode,
        "total_rows": len(rows),
        "status_counts": counts,
        "active_runs_to_poll": resume_run_ids,
        "errors": errors,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize or validate FlowWall batch-manifest.json ledgers.")
    parser.add_argument("--init-from-csv", help="Path to CSV input table.")
    parser.add_argument("--out", help="Output path for initialized manifest JSON.")
    parser.add_argument("--id-col", default="sku_id", help="CSV column name used as unique row_id (default: sku_id).")
    parser.add_argument("--mode", default="template", choices=sorted(VALID_MODES), help="Batch mode: template or lanes.")
    parser.add_argument("--campaign", default=None, help="Optional campaign label.")
    parser.add_argument("--validate", help="Path to existing batch-manifest.json to validate.")
    args = parser.parse_args(argv)

    if args.init_from_csv:
        if not args.out:
            parser.error("--out is required when using --init-from-csv.")
        manifest = init_from_csv(
            Path(args.init_from_csv),
            Path(args.out),
            id_col=args.id_col,
            mode=args.mode,
            campaign=args.campaign,
        )
        print(
            json.dumps(
                {
                    "ok": True,
                    "created": str(args.out),
                    "mode": manifest["mode"],
                    "total_rows": len(manifest["rows"]),
                },
                indent=2,
            )
        )
        return 0

    if args.validate:
        report = validate_manifest(Path(args.validate))
        print(json.dumps(report, indent=2))
        return 0 if report["ok"] else 1

    parser.error("Provide either --init-from-csv or --validate.")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
