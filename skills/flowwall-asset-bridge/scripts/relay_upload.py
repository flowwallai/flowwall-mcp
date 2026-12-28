#!/usr/bin/env python3
"""Zero-dependency cross-platform uploader for FlowWall MCP relay tickets.

Uploads local files to one-time `upload_url` endpoints returned by
`request_asset_upload` using `multipart/form-data` with field name `file` and
strictly NO Authorization header or cookies.

Examples:
  # Single file
  python relay_upload.py --url "https://.../api/mcp-upload/<ticket>" --file ./cat.png --staging-key mcp-staging/...

  # Batch JSON mapping: [{"staging_key": "...", "upload_url": "...", "file_path": "..."}]
  python relay_upload.py --batch-json ./upload_jobs.json
"""

from __future__ import annotations

import argparse
import http.client
import json
import mimetypes
import ssl
import sys
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


def guess_content_type(file_path: Path, explicit: str | None = None) -> str:
    if explicit and explicit.strip():
        return explicit.split(";", 1)[0].strip()
    guessed, _ = mimetypes.guess_type(str(file_path))
    if guessed:
        return guessed
    ext = file_path.suffix.lower()
    fallback = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".bmp": "image/bmp",
        ".mp4": "video/mp4",
        ".mov": "video/quicktime",
        ".webm": "video/webm",
        ".mkv": "video/x-matroska",
        ".avi": "video/x-msvideo",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".markdown": "text/markdown",
        ".srt": "text/plain",
        ".vtt": "text/vtt",
        ".json": "application/json",
        ".jsonl": "application/x-ndjson",
        ".yaml": "application/yaml",
        ".yml": "application/yaml",
        ".toml": "application/toml",
        ".csv": "text/csv",
        ".tsv": "text/tab-separated-values",
        ".xml": "application/xml",
        ".html": "text/html",
        ".htm": "text/html",
        ".rtf": "application/rtf",
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".odt": "application/vnd.oasis.opendocument.text",
        ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ".epub": "application/epub+zip",
        ".pdf": "application/pdf",
    }
    return fallback.get(ext, "application/octet-stream")


def build_multipart_body(file_path: Path, content_type: str, boundary: str) -> bytes:
    safe_name = file_path.name.replace('"', "_")
    header = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{safe_name}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode("utf-8")
    footer = f"\r\n--{boundary}--\r\n".encode("utf-8")
    data = file_path.read_bytes()
    return header + data + footer


def post_relay_file(
    upload_url: str,
    file_path: Path,
    *,
    content_type: str | None = None,
    timeout: float = 300.0,
) -> dict[str, Any]:
    if not file_path.is_file():
        raise FileNotFoundError(f"Local file does not exist: {file_path}")

    parsed = urlparse(upload_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError(f"Invalid upload_url: {upload_url}")

    resolved_ct = guess_content_type(file_path, content_type)
    boundary = f"----FlowWallBoundary{uuid.uuid4().hex}"
    body = build_multipart_body(file_path, resolved_ct, boundary)

    path_with_query = parsed.path or "/"
    if parsed.query:
        path_with_query = f"{path_with_query}?{parsed.query}"

    # Intentionally omit Authorization and Cookie headers: relay endpoints
    # authenticate solely via the single-use ticket inside upload_url.
    headers = {
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Content-Length": str(len(body)),
        "User-Agent": "flowwall-mcp-relay-uploader/0.1.0",
    }

    if parsed.scheme == "https":
        conn: http.client.HTTPConnection = http.client.HTTPSConnection(
            parsed.hostname,
            parsed.port or 443,
            timeout=timeout,
            context=ssl.create_default_context(),
        )
    else:
        conn = http.client.HTTPConnection(
            parsed.hostname,
            parsed.port or 80,
            timeout=timeout,
        )

    try:
        conn.request("POST", path_with_query, body=body, headers=headers)
        resp = conn.getresponse()
        raw_resp = resp.read().decode("utf-8", errors="replace")
    finally:
        conn.close()

    parsed_resp: Any
    try:
        parsed_resp = json.loads(raw_resp) if raw_resp.strip() else {}
    except json.JSONDecodeError:
        parsed_resp = {"raw": raw_resp[:500]}

    return {
        "ok": 200 <= resp.status < 300,
        "status": resp.status,
        "filename": file_path.name,
        "size_bytes": file_path.stat().st_size,
        "content_type": resolved_ct,
        "response": parsed_resp,
    }


def _load_batch_jobs(batch_arg: str, files_dir: Path | None) -> list[dict[str, Any]]:
    raw_text = sys.stdin.read() if batch_arg == "-" else Path(batch_arg).read_text(encoding="utf-8")
    payload = json.loads(raw_text)

    if isinstance(payload, dict) and isinstance(payload.get("uploads"), list):
        jobs = payload["uploads"]
    elif isinstance(payload, list):
        jobs = payload
    else:
        raise ValueError("Batch JSON must be a list of job objects or an object containing an 'uploads' list.")

    resolved_jobs: list[dict[str, Any]] = []
    for item in jobs:
        if not isinstance(item, dict):
            raise ValueError("Each batch entry must be an object.")
        upload_url = item.get("upload_url")
        if not upload_url:
            raise ValueError("Batch entry missing 'upload_url'.")
        raw_path = item.get("file_path") or item.get("path")
        if not raw_path:
            fname = item.get("filename")
            if fname and files_dir is not None:
                raw_path = str(files_dir / fname)
            elif fname:
                raw_path = str(fname)
            else:
                raise ValueError("Batch entry missing 'file_path' (or 'filename' + '--files-dir').")
        resolved_jobs.append(
            {
                "upload_url": str(upload_url),
                "file_path": Path(raw_path),
                "staging_key": item.get("staging_key"),
                "filename": item.get("filename") or Path(raw_path).name,
                "content_type": item.get("content_type"),
            }
        )
    return resolved_jobs


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Upload local files to FlowWall one-time MCP relay URLs without Authorization headers."
    )
    parser.add_argument("--url", help="One-time upload_url from request_asset_upload (single file mode).")
    parser.add_argument("--file", help="Path to local file (single file mode).")
    parser.add_argument("--staging-key", help="Optional staging_key to echo in confirm_items output.")
    parser.add_argument("--content-type", help="Optional explicit MIME type override.")
    parser.add_argument(
        "--batch-json",
        help="Path to JSON batch file (or '-' for stdin) with upload_url + file_path/filename.",
    )
    parser.add_argument(
        "--files-dir",
        help="Base directory when batch JSON entries specify 'filename' without 'file_path'.",
    )
    parser.add_argument("--timeout", type=float, default=300.0, help="HTTP request timeout in seconds.")
    args = parser.parse_args(argv)

    if args.batch_json:
        files_dir = Path(args.files_dir) if args.files_dir else None
        jobs = _load_batch_jobs(args.batch_json, files_dir)
    elif args.url and args.file:
        p = Path(args.file)
        jobs = [
            {
                "upload_url": args.url,
                "file_path": p,
                "staging_key": args.staging_key,
                "filename": p.name,
                "content_type": args.content_type,
            }
        ]
    else:
        parser.error("Provide either (--url and --file) or --batch-json.")
        return 2

    results: list[dict[str, Any]] = []
    confirm_items: list[dict[str, str]] = []
    all_ok = True

    for job in jobs:
        file_path: Path = job["file_path"]
        try:
            res = post_relay_file(
                job["upload_url"],
                file_path,
                content_type=job.get("content_type"),
                timeout=args.timeout,
            )
            if job.get("staging_key"):
                res["staging_key"] = job["staging_key"]
            results.append(res)
            if res["ok"] and job.get("staging_key"):
                confirm_items.append(
                    {"staging_key": str(job["staging_key"]), "filename": str(job["filename"])}
                )
            elif not res["ok"]:
                all_ok = False
        except Exception as exc:
            all_ok = False
            results.append(
                {
                    "ok": False,
                    "filename": str(job.get("filename") or file_path.name),
                    **({"staging_key": job["staging_key"]} if job.get("staging_key") else {}),
                    "error": str(exc),
                }
            )

    output = {
        "ok": all_ok,
        "uploaded_count": sum(1 for r in results if r.get("ok")),
        "failed_count": sum(1 for r in results if not r.get("ok")),
        "confirm_items": confirm_items,
        "results": results,
    }
    print(json.dumps(output, indent=2))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
