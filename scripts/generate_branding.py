#!/usr/bin/env python3
"""Generate Hassfest-compliant brand PNG assets for DomoLink Shield."""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(__file__).resolve().parent.parent
BRAND_DIR = REPO_ROOT / "custom_components" / "domolink_shield" / "brand"


def _extract_squircle_rgba(master_path: Path) -> Image.Image:
    """Crop the squircle tightly and make the outer white margin transparent."""
    img = Image.open(master_path).convert("RGBA")
    w, h = img.size
    px = img.load()

    # Find bounding box of non-white pixels (threshold < 242 on any RGB channel)
    min_x, min_y, max_x, max_y = w, h, 0, 0
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            if r < 240 or g < 240 or b < 240:
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y

    crop = img.crop((min_x, min_y, max_x + 1, max_y + 1))
    cw, ch = crop.size
    side = max(cw, ch)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(crop, ((side - cw) // 2, (side - ch) // 2))

    # Apply smooth rounded-squircle alpha mask + flood-remove exterior white corners
    spx = square.load()
    # Flood fill from the 4 corners to remove near-white background cleanly
    visited = set()
    stack = [(0, 0), (side - 1, 0), (0, side - 1), (side - 1, side - 1)]
    while stack:
        cx, cy = stack.pop()
        if (cx, cy) in visited or not (0 <= cx < side and 0 <= cy < side):
            continue
        visited.add((cx, cy))
        r, g, b, a = spx[cx, cy]
        if a == 0 or (r > 225 and g > 225 and b > 225):
            spx[cx, cy] = (0, 0, 0, 0)
            stack.extend([(cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)])

    # Add 5% padding around the squircle to match HA brand guidelines
    pad = int(side * 0.05)
    padded = Image.new("RGBA", (side + 2 * pad, side + 2 * pad), (0, 0, 0, 0))
    padded.paste(square, (pad, pad), square)
    return padded


def _render_logo(icon_rgba: Image.Image, width: int, height: int) -> Image.Image:
    """Render horizontal Hassfest logo (icon left + DomoLink Shield HUD badge right)."""
    canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    icon_resized = icon_rgba.resize((height, height), Image.Resampling.LANCZOS)
    canvas.paste(icon_resized, (0, 0), icon_resized)

    draw = ImageDraw.Draw(canvas)
    x0 = int(height * 1.12)
    cy = height // 2

    # Accent HUD bars matching DomoLink cyan/emerald palette
    bar_colors = [
        (56, 189, 248, 245),   # #38bdf8 cyan
        (34, 211, 238, 235),   # #22d3ee bright cyan
        (16, 185, 129, 235),   # #10b981 emerald
    ]

    # Try loading a clean system sans-serif font, fallback to default
    font_lg = None
    font_sm = None
    for candidate in (
        "/System/Library/Fonts/SFNS.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(candidate).exists():
            font_lg = ImageFont.truetype(candidate, int(height * 0.28))
            font_sm = ImageFont.truetype(candidate, int(height * 0.14))
            break
    if font_lg is None:
        font_lg = ImageFont.load_default()
        font_sm = ImageFont.load_default()

    draw.text((x0, int(height * 0.20)), "DOMOLINK", fill=(14, 165, 233, 255), font=font_lg)
    draw.text((x0, int(height * 0.54)), "SHIELD", fill=(16, 185, 129, 255), font=font_sm)

    # Three sleek HUD bars underneath the subtitle
    bar_y = int(height * 0.76)
    bar_h = max(3, int(height * 0.032))
    bar_w = int((width - x0) * 0.85)
    for idx, col in enumerate(bar_colors):
        bw = int(bar_w * (1.0 - idx * 0.18))
        y = bar_y + idx * (bar_h + max(2, int(height * 0.02)))
        draw.rounded_rectangle([x0, y, x0 + bw, y + bar_h], radius=bar_h // 2, fill=col)

    return canvas


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate DomoLink Shield brand assets.")
    parser.add_argument("master", type=Path, help="Path to master square icon image")
    args = parser.parse_args()

    BRAND_DIR.mkdir(parents=True, exist_ok=True)
    icon_master = _extract_squircle_rgba(args.master)

    icon_256 = icon_master.resize((256, 256), Image.Resampling.LANCZOS)
    icon_512 = icon_master.resize((512, 512), Image.Resampling.LANCZOS)
    logo_750 = _render_logo(icon_master, 750, 240)
    logo_1500 = _render_logo(icon_master, 1500, 480)

    icon_256.save(BRAND_DIR / "icon.png", format="PNG")
    icon_512.save(BRAND_DIR / "icon@2x.png", format="PNG")
    logo_750.save(BRAND_DIR / "logo.png", format="PNG")
    logo_1500.save(BRAND_DIR / "logo@2x.png", format="PNG")

    # Root copies for HACS / GitHub
    icon_256.save(REPO_ROOT / "icon.png", format="PNG")
    logo_750.save(REPO_ROOT / "logo.png", format="PNG")
    print("Generated Hassfest brand assets in", BRAND_DIR)


if __name__ == "__main__":
    main()
