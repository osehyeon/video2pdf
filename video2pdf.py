#!/usr/bin/env python3
"""Convert an MP4 slide presentation recording to PDF."""

import argparse
import io
import sys
from pathlib import Path

import cv2
import img2pdf
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity as ssim


def extract_slide_frames(
    video_path: str,
    threshold: float = 0.85,
    sample_rate: float = 1.0,
    blur_kernel: int = 11,
    cooldown: float = 2.0,
    verbose: bool = False,
) -> list[np.ndarray]:
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"Error: Cannot open video file: {video_path}", file=sys.stderr)
        sys.exit(1)

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps if fps > 0 else 0
    frame_interval = max(1, int(fps / sample_rate))
    cooldown_skip = max(1, int(cooldown * sample_rate))

    if verbose:
        print(f"Video: {fps:.1f} fps, {total_frames} frames, {duration:.0f}s")
        print(f"Sampling every {frame_interval} frames (~{sample_rate} fps)")
        print(f"Threshold: {threshold}, Cooldown: {cooldown}s")

    slides: list[np.ndarray] = []
    prev_blurred = None
    cooldown_counter = 0
    frame_idx = 0
    sampled = 0
    next_progress = 0.1

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        if frame_idx % frame_interval != 0:
            frame_idx += 1
            continue

        sampled += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (blur_kernel, blur_kernel), 0)

        if prev_blurred is None:
            slides.append(frame)
            prev_blurred = blurred
            if verbose:
                print(f"  Slide 1 captured at {frame_idx / fps:.1f}s")
            frame_idx += 1
            continue

        if cooldown_counter > 0:
            cooldown_counter -= 1
            frame_idx += 1
            continue

        score = ssim(prev_blurred, blurred)

        if score < threshold:
            slides.append(frame)
            prev_blurred = blurred
            cooldown_counter = cooldown_skip
            if verbose:
                print(
                    f"  Slide {len(slides)} captured at {frame_idx / fps:.1f}s"
                    f" (SSIM={score:.3f})"
                )

        if verbose and total_frames > 0:
            progress = frame_idx / total_frames
            if progress >= next_progress:
                print(f"  Progress: {progress:.0%}")
                next_progress += 0.1

        frame_idx += 1

    cap.release()
    return slides


def create_pdf(slides: list[np.ndarray], output_path: str) -> None:
    jpeg_bytes_list = []
    for frame in slides:
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        img = Image.fromarray(rgb)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95)
        jpeg_bytes_list.append(buf.getvalue())

    pdf_bytes = img2pdf.convert(jpeg_bytes_list)
    with open(output_path, "wb") as f:
        f.write(pdf_bytes)


def main():
    parser = argparse.ArgumentParser(
        description="Convert an MP4 slide presentation recording to PDF."
    )
    parser.add_argument("input", help="Path to the MP4 video file")
    parser.add_argument(
        "-o", "--output", help="Output PDF path (default: <input>.pdf)"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.85,
        help="SSIM threshold for slide change detection (default: 0.85)",
    )
    parser.add_argument(
        "--sample-rate",
        type=float,
        default=1.0,
        help="Frames per second to sample (default: 1)",
    )
    parser.add_argument(
        "--cooldown",
        type=float,
        default=2.0,
        help="Seconds to skip after detecting a slide change (default: 2)",
    )
    parser.add_argument(
        "--blur-kernel",
        type=int,
        default=11,
        help="Gaussian blur kernel size (default: 11)",
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="Print progress info"
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: File not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    output_path = args.output or str(input_path.with_suffix(".pdf"))

    print(f"Processing: {input_path}")
    slides = extract_slide_frames(
        str(input_path),
        threshold=args.threshold,
        sample_rate=args.sample_rate,
        blur_kernel=args.blur_kernel,
        cooldown=args.cooldown,
        verbose=args.verbose,
    )

    if not slides:
        print("No slides detected.", file=sys.stderr)
        sys.exit(1)

    print(f"Detected {len(slides)} slides. Creating PDF...")
    create_pdf(slides, output_path)
    print(f"Done: {output_path}")


if __name__ == "__main__":
    main()
