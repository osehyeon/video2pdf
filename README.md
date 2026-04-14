# video2pdf

Convert MP4 slide presentation recordings to PDF. Detects slide transitions using SSIM (Structural Similarity Index) while ignoring minor changes like mouse cursor movement.

## Installation

```bash
uv venv && uv pip install -e .
```

## Usage

```bash
uv run python video2pdf.py <input.mp4> [-o output.pdf] [options]
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `-o, --output` | `<input>.pdf` | Output PDF path |
| `--threshold` | `0.85` | SSIM threshold for slide change detection (lower = less sensitive) |
| `--sample-rate` | `1.0` | Frames per second to sample |
| `--cooldown` | `2.0` | Seconds to skip after detecting a slide change |
| `--blur-kernel` | `11` | Gaussian blur kernel size |
| `-v, --verbose` | off | Print progress info |

### Examples

```bash
# Basic usage
uv run python video2pdf.py lecture.mp4

# Custom output path with verbose logging
uv run python video2pdf.py lecture.mp4 -o slides.pdf -v

# Adjust threshold if too many/few slides are detected
uv run python video2pdf.py lecture.mp4 --threshold 0.7
```