#!/usr/bin/env python3
"""Strip builder for the hook-steal-engine skill.

Two jobs:
  frames         Download a public reel (or read a local video file) and
                 extract a labeled frame strip: 0s, 1s, 2s, 3s, then
                 20/40/60/80 percent of the duration.
  carousel-order Print a carousel post's child shortcodes in true slide
                 order, so the caller can download each slide and verify
                 slide 1 against the cover before shipping the strip.

Requires: yt-dlp (pip install yt-dlp) for downloads and carousel order,
ffmpeg/ffprobe on PATH for frame extraction. Missing tools produce a
clear error and a non-zero exit, never a traceback.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def fail(message):
    print(f"Error: {message}")
    sys.exit(1)


def load_ytdlp():
    try:
        from yt_dlp import YoutubeDL
    except ImportError:
        fail("yt-dlp is not installed. Run: pip install -r requirements.txt")
    return YoutubeDL


def duration_of(path):
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, check=True)
    except FileNotFoundError:
        fail("ffprobe not found. Install ffmpeg and put it on PATH.")
    except subprocess.CalledProcessError:
        fail(f"ffprobe could not read {path}.")
    return float(out.stdout.strip())


def download_reel(url, out_dir):
    YoutubeDL = load_ytdlp()
    out = Path(out_dir) / "video.mp4"
    opts = {"quiet": True, "no_warnings": True, "outtmpl": str(out)}
    try:
        with YoutubeDL(opts) as ydl:
            ydl.download([url])
    except Exception as exc:  # private, removed, or login-walled post
        fail(f"Download failed for {url}: {exc}")
    if not out.exists():
        fail(f"Download produced no file for {url}.")
    return out


def cmd_frames(args):
    src = args.source
    video = Path(src)
    if src.startswith("http"):
        video = download_reel(src, args.out)
    elif not video.exists():
        fail(f"No such file: {src}")
    dur = duration_of(video)
    stamps = [0.1, 1, 2, 3, dur * 0.2, dur * 0.4, dur * 0.6, dur * 0.8]
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    seen, made = set(), []
    for t in stamps:
        label = f"{round(t)}s"
        if label in seen or t >= dur:
            continue
        seen.add(label)
        target = out_dir / f"frame_{len(made) + 1}_{label}.jpg"
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", str(t),
                 "-i", str(video), "-frames:v", "1", "-q:v", "3", str(target)],
                check=True)
        except FileNotFoundError:
            fail("ffmpeg not found. Install ffmpeg and put it on PATH.")
        except subprocess.CalledProcessError:
            fail(f"ffmpeg failed at {label} on {video}.")
        if target.exists() and target.stat().st_size > 5000:
            made.append({"file": target.name, "label": label})
    print(json.dumps({"duration_s": round(dur, 1), "frames": made}, indent=1))
    return 0


def cmd_carousel_order(args):
    YoutubeDL = load_ytdlp()
    opts = {"quiet": True, "no_warnings": True,
            "ignore_no_formats_error": True}
    try:
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(args.url, download=False)
    except Exception as exc:
        fail(f"Could not read {args.url}: {exc}")
    entries = info.get("entries") or []
    ids = [e.get("id") for e in entries if e.get("id")]
    if not ids:
        fail("No carousel children found. The post may be a single image "
             "or video, or it may be private.")
    print(json.dumps({"count": len(ids), "child_shortcodes_in_order": ids},
                     indent=1))
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="Build frame strips and read carousel slide order "
                    "for hook-steal-engine cards.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_frames = sub.add_parser(
        "frames", help="Extract a labeled frame strip from a reel URL "
                       "or a local video file.")
    p_frames.add_argument("source", help="Reel URL or local video path.")
    p_frames.add_argument("--out", default="strips",
                          help="Output directory (default: strips).")
    p_frames.set_defaults(func=cmd_frames)

    p_order = sub.add_parser(
        "carousel-order", help="Print a carousel's child shortcodes in "
                               "true slide order.")
    p_order.add_argument("url", help="Carousel post URL.")
    p_order.set_defaults(func=cmd_carousel_order)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
