#!/usr/bin/env python3
"""Re-extract day-01..day-25 PNGs from the two source grids (white background)."""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = Path("/Users/Tian/.cursor/projects/Users-Tian-sutra/assets")
SRC1 = ASSETS / "Screenshot_2026-11-30_at_00.31.24-3a267972-7460-4d62-88b0-4226da86c393.png"
SRC2 = ASSETS / "Screenshot_2026-11-30_at_00.31.40-489fa68d-506d-40ba-a8d2-90ae3c88b352.png"
OUT = ROOT / "images"


def to_white_bg(im: Image.Image, light: int = 175) -> Image.Image:
    im = im.convert("RGB")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            lum = (r + g + b) / 3
            if lum >= light or (lum >= 150 and max(r, g, b) - min(r, g, b) < 30):
                px[x, y] = (255, 255, 255)
            elif lum < 140:
                px[x, y] = (0, 0, 0)
    return im


def extract_grid(path: Path, rows: int, cols: int, skip_cells=None) -> list[Image.Image]:
    skip_cells = skip_cells or set()
    im = Image.open(path)
    w, h = im.size
    margin_x = int(w * 0.015)
    margin_y = int(h * 0.015)
    cell_w = (w - 2 * margin_x) / cols
    cell_h = (h - 2 * margin_y) / rows
    pad = int(min(cell_w, cell_h) * 0.05)
    cells = []
    for row in range(rows):
        for col in range(cols):
            if (row, col) in skip_cells:
                continue
            x0 = margin_x + col * cell_w + pad
            y0 = margin_y + row * cell_h + pad
            x1 = margin_x + (col + 1) * cell_w - pad
            y1 = margin_y + (row + 1) * cell_h - pad
            cells.append(to_white_bg(im.crop((int(x0), int(y0), int(x1), int(y1)))))
    return cells


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cells = extract_grid(SRC1, 4, 5) + extract_grid(
        SRC2, 4, 5, skip_cells={(3, 3), (3, 4)}
    )
    for i, cell in enumerate(cells[:25], start=1):
        cell.save(OUT / f"day-{i:02d}.png", "PNG")
    print(f"Wrote {min(25, len(cells))} images to {OUT}")


if __name__ == "__main__":
    main()