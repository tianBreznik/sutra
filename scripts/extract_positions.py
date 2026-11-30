#!/usr/bin/env python3
"""Crop silhouette grid cells onto pure white PNGs."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path(
    "/Users/Tian/.cursor/projects/Users-Tian-sutra/assets"
)
OUT = ROOT / "images"

SHEET_A = ASSETS / (
    "Screenshot_2026-11-30_at_00.31.24-3a267972-7460-4d-f4b9b50f-f36a-41d6-b581-8c0efa310e37.png"
)
SHEET_B = ASSETS / (
    "Screenshot_2026-11-30_at_00.31.40-489fa68d-506d-40-c3f3b59c-0558-4231-8146-fe3e2651650a.png"
)

DARK_LUMA = 200
CELL_PAD = 10
CANVAS_PAD = 0.14
OUTPUT_SIDE = 640
MASK_BLUR = 1.1
SUPERSAMPLE = 2


def luma(rgb: tuple[int, int, int]) -> float:
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def tight_crop_white(cell: Image.Image) -> Image.Image:
    rgb = cell.convert("RGB")
    w, h = rgb.size
    mask_bbox = None
    px = rgb.load()
    for y in range(h):
        for x in range(w):
            if luma(px[x, y]) < DARK_LUMA:
                if mask_bbox is None:
                    mask_bbox = [x, y, x, y]
                else:
                    mask_bbox[0] = min(mask_bbox[0], x)
                    mask_bbox[1] = min(mask_bbox[1], y)
                    mask_bbox[2] = max(mask_bbox[2], x)
                    mask_bbox[3] = max(mask_bbox[3], y)
    if mask_bbox is None:
        return Image.new("RGB", (64, 64), (255, 255, 255))

    x0, y0, x1, y1 = mask_bbox
    x0 = max(0, x0 - CELL_PAD)
    y0 = max(0, y0 - CELL_PAD - 12)
    x1 = min(w - 1, x1 + CELL_PAD)
    y1 = min(h - 1, y1 + CELL_PAD)
    cropped = rgb.crop((x0, y0, x1 + 1, y1 + 1))

    cw, ch = cropped.size
    side = int(max(cw, ch) * (1 + CANVAS_PAD * 2))
    ox = (side - cw) // 2
    oy = (side - ch) // 2

    mask = Image.new("L", (side, side), 0)
    mask_px = mask.load()
    cr_px = cropped.load()
    for y in range(ch):
        for x in range(cw):
            if luma(cr_px[x, y]) < DARK_LUMA:
                mask_px[ox + x, oy + y] = 255

    return compose_smooth(mask, side)


def compose_smooth(mask: Image.Image, side: int) -> Image.Image:
    hi = side * SUPERSAMPLE
    mask_hi = mask.resize((hi, hi), Image.Resampling.NEAREST)
    blur = max(MASK_BLUR * SUPERSAMPLE, 1.0)
    mask_hi = mask_hi.filter(ImageFilter.GaussianBlur(radius=blur))
    mask = mask_hi.resize((side, side), Image.Resampling.LANCZOS)

    white = Image.new("RGB", (side, side), (255, 255, 255))
    black = Image.new("RGB", (side, side), (0, 0, 0))
    white.paste(black, (0, 0), mask)
    return white


def grid_cells(
    im: Image.Image, rows: int, cols: int, skip: set[tuple[int, int]] | None = None
) -> list[Image.Image]:
    skip = skip or set()
    w, h = im.size
    out: list[Image.Image] = []
    for row in range(rows):
        for col in range(cols):
            if (row, col) in skip:
                continue
            x0 = col * w // cols
            x1 = (col + 1) * w // cols
            y0 = row * h // rows
            y1 = (row + 1) * h // rows
            cell = im.crop((x0, y0, x1, y1))
            out.append(tight_crop_white(cell))
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)

    sheet_a = Image.open(SHEET_A)
    sheet_b = Image.open(SHEET_B)

    cells_a = grid_cells(sheet_a, rows=4, cols=5)
    empty_b = {(3, 3), (3, 4)}
    cells_b = grid_cells(sheet_b, rows=4, cols=5, skip=empty_b)

    ordered = cells_a + cells_b[:5]
    if len(ordered) < 25:
        raise SystemExit(f"Need 25 cells, got {len(ordered)}")

    ordered = ordered[:25]

    # 1-based day -> cells_b index (unused alternatives from sheet B)
    day_swaps = {
        1: 8,
        21: 9,
        24: 13,
    }
    for day, b_index in day_swaps.items():
        if b_index >= len(cells_b):
            raise SystemExit(f"cells_b[{b_index}] missing for day {day}")
        ordered[day - 1] = cells_b[b_index]
    paths: list[str] = []
    for i, img in enumerate(ordered, start=1):
        name = f"day-{i:02d}.png"
        path = OUT / name
        if img.size[0] != OUTPUT_SIDE:
            img = img.resize((OUTPUT_SIDE, OUTPUT_SIDE), Image.Resampling.LANCZOS)
        img.save(path, optimize=True)
        paths.append(f"images/{name}")

    manifest = ROOT / "positions.json"
    manifest.write_text(
        json.dumps([{"src": p, "alt": f"Position {i}"} for i, p in enumerate(paths, 1)], indent=2)
        + "\n",
        encoding="utf-8",
    )

    js_path = ROOT / "positions.js"
    js_path.write_text(
        "const POSITIONS = "
        + json.dumps(
            [{"src": p, "alt": f"Day {i}"} for i, p in enumerate(paths, 1)],
            indent=2,
        )
        + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(paths)} images to {OUT}")


if __name__ == "__main__":
    main()