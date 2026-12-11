#!/usr/bin/env python3
"""Measure visible foreground bounds and canvas insets in a raster image."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image


def colour(value: str) -> tuple[int, int, int]:
    raw = value.removeprefix("#")
    if len(raw) != 6:
        raise argparse.ArgumentTypeError("colours must use six-digit hex, such as #dc1c1c")
    try:
        return tuple(int(raw[i : i + 2], 16) for i in (0, 2, 4))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("invalid hex colour") from exc


def region(value: str) -> tuple[int, int, int, int]:
    try:
        x, y, width, height = (int(part) for part in value.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("region must be x,y,width,height") from exc
    if min(x, y, width, height) < 0 or width == 0 or height == 0:
        raise argparse.ArgumentTypeError("region values must be non-negative with positive size")
    return x, y, width, height


def nonnegative_finite(value: str) -> float:
    try:
        number = float(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("expected a number") from exc
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("value must be finite and non-negative")
    return number


def positive_finite(value: str) -> float:
    number = nonnegative_finite(value)
    if number == 0:
        raise argparse.ArgumentTypeError("value must be greater than zero")
    return number


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Measure foreground-pixel bounds and validate canvas-edge insets."
    )
    parser.add_argument("image", type=Path)
    parser.add_argument("--region", type=region, help="Limit detection to x,y,width,height.")
    parser.add_argument("--target-colour", type=colour, action="append", required=True)
    parser.add_argument(
        "--distance",
        type=nonnegative_finite,
        default=90,
        help="Maximum Euclidean RGB distance from the target colour (default: 90).",
    )
    parser.add_argument(
        "--dpr",
        type=positive_finite,
        default=1,
        help="Image pixels per CSS pixel; expectations and region use CSS pixels (default: 1).",
    )
    parser.add_argument(
        "--alpha-min",
        type=int,
        choices=range(1, 256),
        default=1,
        metavar="1..255",
        help="Ignore pixels below this alpha value (default: 1).",
    )
    parser.add_argument("--expect-left", type=nonnegative_finite)
    parser.add_argument("--expect-right", type=nonnegative_finite)
    parser.add_argument("--expect-top", type=nonnegative_finite)
    parser.add_argument("--expect-bottom", type=nonnegative_finite)
    parser.add_argument("--tolerance", type=nonnegative_finite, default=1)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    image = Image.open(args.image).convert("RGBA")
    canvas_width, canvas_height = image.size
    if args.region:
        x, y, region_width, region_height = args.region
        x0, y0, width, height = (
            round(x * args.dpr),
            round(y * args.dpr),
            round(region_width * args.dpr),
            round(region_height * args.dpr),
        )
    else:
        x0, y0, width, height = (0, 0, canvas_width, canvas_height)
    if x0 + width > canvas_width or y0 + height > canvas_height:
        raise SystemExit("region extends beyond image bounds")

    targets = args.target_colour
    match_count = 0
    min_x = min_y = None
    max_x = max_y = None
    for y in range(y0, y0 + height):
        for x in range(x0, x0 + width):
            pixel = image.getpixel((x, y))
            if pixel[3] < args.alpha_min:
                continue
            distance = min(
                math.sqrt(sum((pixel[i] - target[i]) ** 2 for i in range(3)))
                for target in targets
            )
            if distance <= args.distance:
                match_count += 1
                min_x = x if min_x is None else min(min_x, x)
                max_x = x if max_x is None else max(max_x, x)
                min_y = y if min_y is None else min(min_y, y)
                max_y = y if max_y is None else max(max_y, y)

    if match_count == 0:
        raise SystemExit("no pixels matched the target colour and distance")

    bounds = {
        "left": min_x,
        "top": min_y,
        "right": max_x,
        "bottom": max_y,
    }
    bounds["width"] = bounds["right"] - bounds["left"] + 1
    bounds["height"] = bounds["bottom"] - bounds["top"] + 1
    margins_image = {
        "left": bounds["left"],
        "right": canvas_width - 1 - bounds["right"],
        "top": bounds["top"],
        "bottom": canvas_height - 1 - bounds["bottom"],
    }
    margins_css = {
        edge: value / args.dpr for edge, value in margins_image.items()
    }

    expected = {
        edge: getattr(args, f"expect_{edge}")
        for edge in ("left", "right", "top", "bottom")
        if getattr(args, f"expect_{edge}") is not None
    }
    deltas = {edge: margins_css[edge] - value for edge, value in expected.items()}
    violations = {
        edge: delta for edge, delta in deltas.items() if abs(delta) > args.tolerance
    }
    result = {
        "image": str(args.image.resolve()),
        "canvas": {"width": canvas_width, "height": canvas_height},
        "dpr": args.dpr,
        "region_image_px": {"x": x0, "y": y0, "width": width, "height": height},
        "target_colours": ["#%02x%02x%02x" % target for target in targets],
        "distance": args.distance,
        "alpha_min": args.alpha_min,
        "matched_pixels": match_count,
        "bounds_image_px": bounds,
        "margins_image_px": margins_image,
        "margins_css_px": margins_css,
        "expected_css_px": expected,
        "tolerance_css_px": args.tolerance,
        "deltas_css_px": deltas,
        "passes": not violations,
        "violations": violations,
    }
    print(json.dumps(result, indent=2))
    return 0 if not violations else 1


if __name__ == "__main__":
    raise SystemExit(main())
