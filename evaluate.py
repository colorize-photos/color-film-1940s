# /// script
# requires-python = ">=3.10"
# dependencies = ["pillow>=10", "numpy>=1.24"]
# ///
"""Score a colorization model against real color film.

    python evaluate.py my-results/

`my-results/` holds one picture per photo, named like the files in `gray/` (JPG, PNG or WebP).
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
SUFFIXES = (".png", ".jpg", ".jpeg", ".webp")


def to_lab(rgb: np.ndarray) -> np.ndarray:
    """sRGB (0-255) to CIELAB, D65."""
    c = rgb.astype(np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = c @ np.array([[0.4124564, 0.3575761, 0.1804375],
                        [0.2126729, 0.7151522, 0.0721750],
                        [0.0193339, 0.1191920, 0.9503041]]).T / [0.95047, 1.0, 1.08883]
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], axis=-1)


def score(result: Image.Image, truth: Image.Image) -> dict[str, float]:
    """Compare one result with the film scan. The result is resized to the size of the scan if needed."""
    result, truth = result.convert("RGB"), truth.convert("RGB")
    if abs(result.width / result.height - truth.width / truth.height) > 0.02:
        raise ValueError(f"different shape: {result.size} against {truth.size}")
    if result.size != truth.size:
        result = result.resize(truth.size, Image.Resampling.LANCZOS)
    ours, real = to_lab(np.asarray(result)), to_lab(np.asarray(truth))
    chroma, real_chroma = np.hypot(ours[..., 1], ours[..., 2]), np.hypot(real[..., 1], real[..., 2])
    return {
        "color_error": float(np.hypot(ours[..., 1] - real[..., 1], ours[..., 2] - real[..., 2]).mean()),
        "color_strength": float(chroma.mean() / max(real_chroma.mean(), 1e-6)),
        "lightness_change": float(np.abs(ours[..., 0] - real[..., 0]).mean()),
    }


def find(folder: Path, name: str) -> Path | None:
    return next((folder / (name + s) for s in SUFFIXES if (folder / (name + s)).is_file()), None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score a colorization model against real color film.")
    parser.add_argument("results", type=Path, help="folder with one colorized picture per photo")
    parser.add_argument("--json", type=Path, metavar="FILE", help="also write the score of every photo")
    args = parser.parse_args(argv)

    with open(ROOT / "metadata.csv", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    scores, missing = {}, []
    for row in rows:
        name = Path(row["file_name"]).stem
        path = find(args.results, name)
        if path is None:
            missing.append(name)
            continue
        with Image.open(path) as result, Image.open(ROOT / row["file_name"]) as truth:
            scores[name] = {"category": row["category"], **score(result, truth)}
    if not scores:
        print(f"No results found in {args.results}. Name them like the files in gray/.", file=sys.stderr)
        return 1

    print(f"{'':12}{'photos':>8}{'color error':>13}{'strength':>10}{'lightness':>11}")
    groups = sorted({s["category"] for s in scores.values()})
    for group in [*groups, "all"]:
        picked = [s for s in scores.values() if group in ("all", s["category"])]
        error, strength, light = (np.mean([s[k] for s in picked]) for k in ("color_error", "color_strength", "lightness_change"))
        print(f"{group:12}{len(picked):>8}{error:>13.1f}{strength:>10.2f}{light:>11.1f}")
    if missing:
        print(f"\n{len(missing)} of {len(rows)} photos have no result, so this score is not comparable: {', '.join(missing[:5])}"
              + (" ..." if len(missing) > 5 else ""), file=sys.stderr)
    if args.json:
        args.json.write_text(json.dumps(scores, indent=2), encoding="utf-8")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
