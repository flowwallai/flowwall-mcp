#!/usr/bin/env python3
"""Zero-dependency local media inspection and non-destructive prep planner for FlowWall MCP.

Inspects video, image, and audio files using ffprobe (when available) with lightweight
stdlib fallbacks, checks target constraints, and optionally invokes ffmpeg to write a
compliant copy into `.flowwall-tmp/` without modifying the original source file.
"""

from __future__ import annotations

import argparse
import json
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from typing import Any

RELAY_MAX_BYTES = 200 * 1024 * 1024

VIDEO_EXTS = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".heic", ".heif", ".tiff"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".opus"}


def _infer_kind(path: Path, explicit: str | None) -> str:
    if explicit and explicit != "auto":
        return explicit
    ext = path.suffix.lower()
    if ext in VIDEO_EXTS:
        return "video"
    if ext in IMAGE_EXTS:
        return "image"
    if ext in AUDIO_EXTS:
        return "audio"
    return "unknown"


def _parse_rate(rate_str: str | None) -> float | None:
    if not rate_str or "/" not in rate_str:
        try:
            val = float(rate_str) if rate_str else 0.0
            return round(val, 3) if val > 0 else None
        except (TypeError, ValueError):
            return None
    num_s, den_s = rate_str.split("/", 1)
    try:
        num = float(num_s)
        den = float(den_s)
        return round(num / den, 3) if den > 0 and num > 0 else None
    except ValueError:
        return None


def _stdlib_image_probe(path: Path) -> tuple[int | None, int | None]:
    data = path.read_bytes()[:65536]
    # PNG IHDR
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n" and data[12:16] == b"IHDR":
        w, h = struct.unpack(">II", data[16:24])
        return int(w), int(h)
    # GIF
    if len(data) >= 10 and data[:6] in {b"GIF87a", b"GIF89a"}:
        w, h = struct.unpack("<HH", data[6:10])
        return int(w), int(h)
    # JPEG SOF scan
    if len(data) >= 4 and data[:2] == b"\xff\xd8":
        i = 2
        n = len(data)
        while i + 9 < n:
            if data[i] != 0xFF:
                break
            marker = data[i + 1]
            if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return int(w), int(h)
            if i + 4 > n:
                break
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            if seg_len < 2:
                break
            i += 2 + seg_len
    return None, None


def probe_media(path: Path, *, kind: str = "auto") -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")

    size_bytes = path.stat().st_size
    inferred = _infer_kind(path, kind)
    ffprobe_bin = shutil.which("ffprobe")
    ffmpeg_bin = shutil.which("ffmpeg")

    info: dict[str, Any] = {
        "path": str(path),
        "filename": path.name,
        "kind": inferred,
        "extension": path.suffix.lower(),
        "size_bytes": size_bytes,
        "size_mb": round(size_bytes / (1024 * 1024), 2),
        "exceeds_relay_200mb": size_bytes > RELAY_MAX_BYTES,
        "ffprobe_available": bool(ffprobe_bin),
        "ffmpeg_available": bool(ffmpeg_bin),
    }

    if ffprobe_bin:
        cmd = [
            ffprobe_bin,
            "-v",
            "error",
            "-show_format",
            "-show_streams",
            "-of",
            "json",
            str(path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if proc.returncode == 0 and proc.stdout.strip():
            data = json.loads(proc.stdout)
            fmt = data.get("format") or {}
            streams = data.get("streams") or []
            v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
            a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
            if fmt.get("duration"):
                try:
                    info["duration_seconds"] = round(float(fmt["duration"]), 2)
                except (TypeError, ValueError):
                    pass
            info["container"] = fmt.get("format_name")
            if v_stream:
                info["width"] = v_stream.get("width")
                info["height"] = v_stream.get("height")
                info["video_codec"] = v_stream.get("codec_name")
                fps = _parse_rate(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate"))
                if fps:
                    info["fps"] = fps
                pix_fmt = str(v_stream.get("pix_fmt") or "")
                if pix_fmt:
                    info["pixel_format"] = pix_fmt
                    if "a" in pix_fmt and inferred == "image":
                        info["may_have_alpha"] = True
            if a_stream:
                info["audio_codec"] = a_stream.get("codec_name")
                info["sample_rate"] = int(a_stream["sample_rate"]) if a_stream.get("sample_rate") else None
                info["channels"] = a_stream.get("channels")
            return info

    # Pure-stdlib fallbacks when ffprobe is unavailable
    if inferred == "image":
        w, h = _stdlib_image_probe(path)
        if w and h:
            info["width"] = w
            info["height"] = h
    elif inferred == "audio" and path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path), "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                info["channels"] = wf.getnchannels()
                info["sample_rate"] = rate
                if rate > 0:
                    info["duration_seconds"] = round(frames / float(rate), 2)
        except Exception:
            pass
    return info


def evaluate_and_build_command(
    meta: dict[str, Any],
    *,
    max_mb: float,
    max_width: int | None,
    max_height: int | None,
    max_fps: float | None,
    max_duration: float | None,
    start_seconds: float,
    target_format: str | None,
    flatten_alpha_bg: str | None,
    out_dir: Path,
) -> dict[str, Any]:
    src = Path(meta["path"])
    kind = meta["kind"]
    issues: list[str] = []

    if meta["size_mb"] > max_mb:
        issues.append(f"size {meta['size_mb']} MB exceeds {max_mb} MB target")
    if max_width and meta.get("width") and int(meta["width"]) > max_width:
        issues.append(f"width {meta['width']}px exceeds {max_width}px")
    if max_height and meta.get("height") and int(meta["height"]) > max_height:
        issues.append(f"height {meta['height']}px exceeds {max_height}px")
    if max_fps and meta.get("fps") and float(meta["fps"]) > max_fps:
        issues.append(f"fps {meta['fps']} exceeds {max_fps}")
    if max_duration and meta.get("duration_seconds") and float(meta["duration_seconds"]) > max_duration:
        issues.append(f"duration {meta['duration_seconds']}s exceeds {max_duration}s")
    if flatten_alpha_bg and meta.get("may_have_alpha"):
        issues.append("image may include alpha transparency while opaque background was requested")

    default_ext = {"video": "mp4", "image": "jpg" if flatten_alpha_bg else "png", "audio": "mp3"}.get(
        kind, src.suffix.lstrip(".") or "bin"
    )
    out_ext = (target_format or default_ext).lstrip(".").lower()
    if kind == "video" and src.suffix.lower() not in {".mp4", ".mov"} and not target_format:
        issues.append(f"video container {src.suffix.lower()} should be normalized to .{out_ext}")
    if kind == "audio" and src.suffix.lower() not in {".wav", ".mp3"} and not target_format:
        issues.append(f"audio container {src.suffix.lower()} should be normalized to .{out_ext}")

    out_path = out_dir / f"{src.stem}_prepared.{out_ext}"
    cmd: list[str] = ["ffmpeg", "-y"]

    if kind == "video":
        if start_seconds > 0:
            cmd.extend(["-ss", str(start_seconds)])
        cmd.extend(["-i", str(src)])
        if max_duration:
            cmd.extend(["-t", str(max_duration)])
        vf_parts: list[str] = []
        if max_width or max_height:
            mw = max_width or 1920
            mh = max_height or 1920
            vf_parts.append(f"scale='min({mw},iw)':'min({mh},ih)':force_original_aspect_ratio=decrease")
        # Ensure even dimensions for H.264 compatibility
        vf_parts.append("pad=ceil(iw/2)*2:ceil(ih/2)*2")
        if vf_parts:
            cmd.extend(["-vf", ",".join(vf_parts)])
        if max_fps:
            cmd.extend(["-r", str(int(max_fps) if float(max_fps).is_integer() else max_fps)])
        cmd.extend(["-c:v", "libx264", "-preset", "medium", "-pix_fmt", "yuv420p"])
        # Target bitrate when squeezing for size, otherwise clean CRF
        duration_est = max_duration or meta.get("duration_seconds")
        if meta["size_mb"] > max_mb and duration_est and float(duration_est) > 0:
            target_kbps = max(400, int((max_mb * 8192 * 0.85) / float(duration_est)) - 128)
            cmd.extend(["-b:v", f"{target_kbps}k", "-maxrate", f"{int(target_kbps * 1.25)}k", "-bufsize", f"{target_kbps * 2}k"])
        else:
            cmd.extend(["-crf", "22"])
        cmd.extend(["-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(out_path)])

    elif kind == "image":
        cmd.extend(["-i", str(src)])
        vf_parts = []
        if max_width or max_height:
            mw = max_width or 2048
            mh = max_height or 2048
            vf_parts.append(f"scale='min({mw},iw)':'min({mh},ih)':force_original_aspect_ratio=decrease")
        if flatten_alpha_bg:
            bg = flatten_alpha_bg
            fc = (
                f"color=c={bg}:s=16x16[bg];"
                + (f"[0:v]{','.join(vf_parts)}[fg];" if vf_parts else "[0:v]null[fg];")
                + "[bg][fg]scale2ref[bg2][fg2];[bg2][fg2]overlay=shortest=1:format=auto"
            )
            cmd.extend(["-filter_complex", fc])
        elif vf_parts:
            cmd.extend(["-vf", ",".join(vf_parts)])
        cmd.extend(["-frames:v", "1", str(out_path)])

    elif kind == "audio":
        if start_seconds > 0:
            cmd.extend(["-ss", str(start_seconds)])
        cmd.extend(["-i", str(src)])
        if max_duration:
            cmd.extend(["-t", str(max_duration)])
        cmd.extend(["-vn", "-ar", "44100", "-ac", "1"])
        if out_ext == "wav":
            cmd.extend(["-c:a", "pcm_s16le"])
        else:
            cmd.extend(["-c:a", "libmp3lame", "-b:a", "192k"])
        cmd.append(str(out_path))
    else:
        cmd = []

    return {
        "needs_prep": bool(issues) or start_seconds > 0 or bool(target_format),
        "issues": issues,
        "source": meta,
        "output_path": str(out_path),
        "ffmpeg_command": cmd,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Probe and non-destructively prepare media for FlowWall MCP.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_probe = sub.add_parser("probe", help="Inspect file metadata as JSON.")
    p_probe.add_argument("file", help="Path to local media file.")
    p_probe.add_argument("--kind", default="auto", choices=["auto", "video", "image", "audio"])

    for sub_name in ("plan", "prepare"):
        p = sub.add_parser(sub_name, help="Evaluate limits and optionally write prepared copy to .flowwall-tmp/.")
        p.add_argument("file", help="Path to original media file (never modified).")
        p.add_argument("--kind", default="auto", choices=["auto", "video", "image", "audio"])
        p.add_argument("--max-mb", type=float, default=180.0, help="Target max MB (default 180, safely under 200 MB relay cap).")
        p.add_argument("--max-width", type=int, default=None)
        p.add_argument("--max-height", type=int, default=None)
        p.add_argument("--max-fps", type=float, default=None)
        p.add_argument("--max-duration", type=float, default=None, help="Maximum duration in seconds.")
        p.add_argument("--start", type=float, default=0.0, help="Trim start offset in seconds.")
        p.add_argument("--format", dest="target_format", default=None, help="Target extension, e.g. mp4 / jpg / png / wav / mp3.")
        p.add_argument("--flatten-alpha-bg", default=None, help="Optional hex/color (e.g. #FFFFFF) to flatten image alpha.")
        p.add_argument("--out-dir", default=".flowwall-tmp", help="Directory for prepared output copies.")
        p.add_argument("--apply", action="store_true", help="Actually invoke ffmpeg to create the prepared copy.")

    args = parser.parse_args(argv)
    src = Path(args.file)
    meta = probe_media(src, kind=args.kind)

    if args.command == "probe":
        print(json.dumps(meta, indent=2))
        return 0

    out_dir = Path(args.out_dir)
    plan = evaluate_and_build_command(
        meta,
        max_mb=args.max_mb,
        max_width=args.max_width,
        max_height=args.max_height,
        max_fps=args.max_fps,
        max_duration=args.max_duration,
        start_seconds=args.start,
        target_format=args.target_format,
        flatten_alpha_bg=args.flatten_alpha_bg,
        out_dir=out_dir,
    )

    if not args.apply:
        print(json.dumps(plan, indent=2))
        return 0

    if not plan["ffmpeg_command"]:
        plan["ok"] = False
        plan["error"] = f"Unsupported media kind '{meta['kind']}' for automatic ffmpeg preparation."
        print(json.dumps(plan, indent=2))
        return 1

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        plan["ok"] = False
        plan["error"] = "ffmpeg is not installed on PATH. Install ffmpeg or transcode externally before re-running."
        print(json.dumps(plan, indent=2))
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(plan["ffmpeg_command"], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        plan["ok"] = False
        plan["error"] = proc.stderr[-800:] if proc.stderr else f"ffmpeg exited with code {proc.returncode}"
        print(json.dumps(plan, indent=2))
        return 1

    prepared_path = Path(plan["output_path"])
    plan["ok"] = True
    plan["prepared"] = probe_media(prepared_path, kind=meta["kind"])
    print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
