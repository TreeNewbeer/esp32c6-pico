#!/usr/bin/env python3
"""Generate a high-resolution 3D hand-soldering reference image for ESP32-C6 Pico Rev B.

Reads exact component positions from esp32-c6-pico.kicad_pcb, cross-checks against
output/bom.csv, overlays crisp silkscreen-style Ref + Value + 0201 + polarity cues
on output/board-3d-top.png (plus a compact bottom-view inset from board-3d-bottom.png),
and renders to output/board-3d-solder-guide.png via headless Google Chrome at 2x scale.
"""

from __future__ import annotations

import base64
import csv
import html
import io
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import kicad_sexpr  # noqa: E402

PCB_FILE = ROOT / "esp32-c6-pico.kicad_pcb"
BOM_FILE = ROOT / "output" / "bom.csv"
IMG_TOP = ROOT / "output" / "board-3d-top.png"
IMG_BOT = ROOT / "output" / "board-3d-bottom.png"
OUT_PNG = ROOT / "output" / "board-3d-solder-guide.png"

# Verified board outline in esp32-c6-pico.kicad_pcb
BOARD_X0_MM = 101.0
BOARD_Y0_MM = 110.0
BOARD_W_MM = 18.0
BOARD_H_MM = 28.0

# Verified orthographic pixel bounds in board-3d-top.png / board-3d-bottom.png (1120x1624, zoom=0.80)
CROP_X0 = 145
CROP_X1 = 950  # width = 805
CROP_Y0 = 174
CROP_Y1_TOP = 1462  # height = 1288 (includes USB-C overhang below y=1425)
CROP_Y1_BOT = 1460  # height = 1286
BOARD_PX_X0 = 145.0
BOARD_PX_W = 805.0
BOARD_PX_Y0 = 174.0
BOARD_PX_H = 1252.0

# Canvas & board scale (CSS px, rendered at 2x -> 3120 x 2440 physical px)
VIEW_W = 1560
VIEW_H = 1220
SCALE = 36.0  # CSS px per mm
SVG_W = 812
SVG_H = 1054
BX0 = (SVG_W - BOARD_W_MM * SCALE) / 2.0  # 82.0
BY0 = 16.0

# Pin header labels (verified against netlist.xml and board-3d-bottom.png)
# Top view: J2 is LEFT (X=102.15), J3 is RIGHT (X=117.85), Pin 1 at Y=114, Pin 12 at Y=136
J2_PINS = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "14", "3V3", "G"]
J3_PINS = ["0", "23", "22", "21", "20", "19", "18", "TX", "RX", "15", "5V", "G"]

# Category color tokens
COLORS = {
    "cap": {"border": "#38BDF8", "ref": "#E0F2FE", "val": "#7DD3FC", "bg": "rgba(12, 24, 38, 0.88)"},
    "res": {"border": "#FBBF24", "ref": "#FEF3C7", "val": "#FDE68A", "bg": "rgba(30, 22, 10, 0.88)"},
    "ind": {"border": "#A78BFA", "ref": "#EDE9FE", "val": "#C4B5FD", "bg": "rgba(24, 16, 40, 0.88)"},
    "rf0201": {"border": "#F472B6", "ref": "#FCE7F3", "val": "#F9A8D4", "bg": "rgba(42, 12, 28, 0.90)"},
    "ic": {"border": "#34D399", "ref": "#ECFDF5", "val": "#A7F3D0", "bg": "rgba(10, 26, 22, 0.88)"},
    "diode": {"border": "#FB7185", "ref": "#FFE4E6", "val": "#FDA4AF", "bg": "rgba(38, 12, 20, 0.88)"},
}


def find_all(node: list, tag: str) -> list:
    return [x for x in node if isinstance(x, list) and x and x[0] == tag]


def find_one(node: list, tag: str) -> list | None:
    for x in node:
        if isinstance(x, list) and x and x[0] == tag:
            return x
    return None


def parse_pcb_and_bom() -> tuple[dict[str, dict], dict[str, dict]]:
    tree = kicad_sexpr.parse(PCB_FILE.read_text(encoding="utf-8"))
    front: dict[str, dict] = {}
    back: dict[str, dict] = {}
    for fp in find_all(tree, "footprint"):
        layer = find_one(fp, "layer")[1]
        at = find_one(fp, "at")
        fx, fy = float(at[1]), float(at[2])
        frot = float(at[3]) if len(at) > 3 else 0.0
        ref = val = ""
        for prop in find_all(fp, "property"):
            if prop[1] == "Reference":
                ref = prop[2]
            elif prop[1] == "Value":
                val = prop[2]
        rec = {
            "ref": ref,
            "val": val,
            "pkg": fp[1],
            "layer": layer,
            "x": fx,
            "y": fy,
            "rot": frot,
        }
        if layer == "F.Cu":
            front[ref] = rec
        else:
            back[ref] = rec

    assert len(front) == 42, f"Expected 42 front footprints, got {len(front)}"
    assert len(back) == 2, f"Expected 2 back footprints, got {len(back)}"

    # Cross-check against output/bom.csv
    bom_map: dict[str, dict] = {}
    with BOM_FILE.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            bom_map[row["Reference"].strip()] = row

    all_pcb = {**front, **back}
    assert set(all_pcb.keys()) == set(bom_map.keys()), (
        f"PCB/BOM ref mismatch: {set(all_pcb.keys()) ^ set(bom_map.keys())}"
    )
    for ref, rec in all_pcb.items():
        bval = bom_map[ref]["Value"].strip()
        assert rec["val"] == bval, f"Value mismatch for {ref}: PCB={rec['val']} vs BOM={bval}"
        rec["mpn"] = bom_map[ref]["MPN"].strip()
        rec["note"] = bom_map[ref]["Note"].strip()

    return front, back


def detect_board_bounds(im: Image.Image) -> tuple[int, int, int, int, int]:
    """Auto-detect the exact green PCB rectangle (bx0, by0, bx1, by1) and USB-C bottom y."""
    arr = np.array(im.convert("RGB"))
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int)
    green = (g > r + 10) & (g > b + 8) & (g < 120)
    gx = np.where(green.sum(axis=0) > h * 0.15)[0]
    gy = np.where(green.sum(axis=1) > w * 0.15)[0]
    if len(gx) == 0 or len(gy) == 0:
        raise RuntimeError("Failed to detect green PCB area in 3D render.")
    bx0, bx1 = int(gx[0]), int(gx[-1])
    by0, by1 = int(gy[0]), int(gy[-1])
    bw, bh = bx1 - bx0 + 1, by1 - by0 + 1
    target_ratio = BOARD_W_MM / BOARD_H_MM
    actual_ratio = bw / bh
    if by0 < 5 or by1 > h - 10 or abs(actual_ratio - target_ratio) > 0.015:
        raise RuntimeError(
            f"3D render appears clipped or non-orthographic: board=({bx0},{by0})-({bx1},{by1}) "
            f"ratio={actual_ratio:.5f} vs expected {target_ratio:.5f}. "
            f"Re-export board-3d-top/bottom.png with --width 1120 --height 1624 --zoom 0.80."
        )
    sub = arr[by1 + 1 :, bx0 + bw // 5 : bx1 - bw // 5].astype(int)
    sr, sg, sb = sub[:, :, 0], sub[:, :, 1], sub[:, :, 2]
    is_usb = (sr > 135) & (sg > 135) & (sb > 135) & ((sb - sr) < 18)
    uy = np.where(is_usb.sum(axis=1) > bw * 0.20)[0]
    usb_bot = by1 + 1 + int(uy[-1]) + 2 if len(uy) else by1 + 2
    usb_bot = min(h, usb_bot)
    return bx0, by0, bx1 + 1, by1 + 1, usb_bot


def mask_board_to_b64(img_path: Path) -> tuple[str, tuple[int, int, int, int, int]]:
    """Auto-crop the 3D render to exact board + USB-C overhang and remove outer background."""
    im = Image.open(img_path).convert("RGBA")
    bx0, by0, bx1, by1, crop_y1 = detect_board_bounds(im)
    crop = im.crop((bx0, by0, bx1, crop_y1))
    arr = np.array(crop)
    h, w, _ = arr.shape

    board_bottom_y = (by1 - by0) - 1
    mask = np.zeros((h, w), dtype=bool)
    mask[: board_bottom_y + 1, :] = True

    # Keep metallic USB-C overhang below the bottom board edge
    ux0 = int(w * 0.22)
    ux1 = int(w * 0.78)
    sub = arr[board_bottom_y + 1 :, ux0:ux1, :3]
    r, g, b = sub[:, :, 0].astype(int), sub[:, :, 1].astype(int), sub[:, :, 2].astype(int)
    is_usb = (r > 135) & (g > 135) & (b > 135) & ((b - r) < 18)
    for ry in range(is_usb.shape[0]):
        xs = np.where(is_usb[ry])[0]
        if len(xs) > 20:
            mask[board_bottom_y + 1 + ry, ux0 + xs[0] : ux0 + xs[-1] + 1] = True

    arr[~mask, 3] = 0
    out = Image.fromarray(arr, mode="RGBA")
    buf = io.BytesIO()
    out.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii"), (bx0, by0, bx1, by1, crop_y1)


def mm2svg(x_mm: float, y_mm: float) -> tuple[float, float]:
    return (
        BX0 + (x_mm - BOARD_X0_MM) * SCALE,
        BY0 + (y_mm - BOARD_Y0_MM) * SCALE,
    )


def format_short_val(ref: str, raw_val: str) -> str:
    v = raw_val.replace("uF", "µF").replace("R", "Ω")
    if ref == "D3":
        return "5V TVS"
    if ref in ("R14", "R15"):
        return "499Ω"
    if ref == "R18":
        return "0Ω"
    if ref == "R20":
        return "1kΩ"
    return v


def build_board_svg(front: dict[str, dict], top_b64: str, top_bounds: tuple[int, int, int, int, int]) -> str:
    bx0, by0, bx1, by1, crop_y1 = top_bounds
    board_px_w = float(bx1 - bx0)
    board_px_h = float(by1 - by0)
    img_x = BX0
    img_y = BY0
    img_w = BOARD_W_MM * SCALE
    img_h = (crop_y1 - by0) / board_px_h * (BOARD_H_MM * SCALE)

    elems: list[str] = []
    bboxes: list[tuple[str, float, float, float, float]] = []

    # Drop shadow filter
    elems.append(
        """<defs>
      <filter id="pcbShadow" x="-8%" y="-5%" width="116%" height="112%">
        <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#0F172A" flood-opacity="0.22"/>
      </filter>
      <filter id="pillShadow" x="-15%" y="-15%" width="130%" height="130%">
        <feDropShadow dx="0" dy="1" stdDeviation="1.2" flood-color="#000000" flood-opacity="0.45"/>
      </filter>
    </defs>"""
    )

    # Embedded 3D top PCB image
    elems.append(
        f'<image href="data:image/png;base64,{top_b64}" '
        f'x="{img_x:.2f}" y="{img_y:.2f}" width="{img_w:.2f}" height="{img_h:.2f}" '
        f'filter="url(#pcbShadow)" preserveAspectRatio="none"/>'
    )

    # Left (J2) & Right (J3) header pin labels outside the board
    bx_left = BX0
    bx_right = BX0 + BOARD_W_MM * SCALE

    # Header titles at top of pin columns
    y_hdr_top = BY0 + (112.65 - BOARD_Y0_MM) * SCALE
    elems.append(
        f'<text x="{bx_left - 12:.1f}" y="{y_hdr_top:.1f}" text-anchor="end" '
        f'font-size="10" font-weight="700" fill="#334155">J2 (背面)</text>'
    )
    elems.append(
        f'<text x="{bx_right + 12:.1f}" y="{y_hdr_top:.1f}" text-anchor="start" '
        f'font-size="10" font-weight="700" fill="#334155">J3 (背面)</text>'
    )

    for i in range(12):
        py = BY0 + (114.0 + 2.0 * i - BOARD_Y0_MM) * SCALE
        # Left J2
        lbl_l = J2_PINS[i]
        col_l = "#DC2626" if lbl_l == "3V3" else ("#0F172A" if lbl_l == "G" else "#334155")
        elems.append(
            f'<line x1="{bx_left - 8:.1f}" y1="{py:.1f}" x2="{bx_left - 1:.1f}" y2="{py:.1f}" '
            f'stroke="#64748B" stroke-width="1.1"/>'
        )
        if lbl_l == "G":
            elems.append(
                f'<rect x="{bx_left - 44:.1f}" y="{py - 4.5:.1f}" width="8" height="8" rx="1" '
                f'fill="#0F172A"/>'
            )
            elems.append(
                f'<text x="{bx_left - 12:.1f}" y="{py + 3.6:.1f}" text-anchor="end" '
                f'font-family="Noto Sans Mono, DejaVu Sans Mono, monospace" font-size="10.5" '
                f'font-weight="700" fill="{col_l}">GND</text>'
            )
        else:
            elems.append(
                f'<text x="{bx_left - 12:.1f}" y="{py + 3.6:.1f}" text-anchor="end" '
                f'font-family="Noto Sans Mono, DejaVu Sans Mono, monospace" font-size="10.5" '
                f'font-weight="700" fill="{col_l}">{lbl_l}</text>'
            )

        # Right J3
        lbl_r = J3_PINS[i]
        col_r = "#E11D48" if lbl_r == "5V" else ("#0F172A" if lbl_r == "G" else "#334155")
        elems.append(
            f'<line x1="{bx_right + 1:.1f}" y1="{py:.1f}" x2="{bx_right + 8:.1f}" y2="{py:.1f}" '
            f'stroke="#64748B" stroke-width="1.1"/>'
        )
        if lbl_r == "G":
            elems.append(
                f'<text x="{bx_right + 12:.1f}" y="{py + 3.6:.1f}" text-anchor="start" '
                f'font-family="Noto Sans Mono, DejaVu Sans Mono, monospace" font-size="10.5" '
                f'font-weight="700" fill="{col_r}">GND</text>'
            )
            elems.append(
                f'<rect x="{bx_right + 36:.1f}" y="{py - 4.5:.1f}" width="8" height="8" rx="1" '
                f'fill="#0F172A"/>'
            )
        else:
            elems.append(
                f'<text x="{bx_right + 12:.1f}" y="{py + 3.6:.1f}" text-anchor="start" '
                f'font-family="Noto Sans Mono, DejaVu Sans Mono, monospace" font-size="10.5" '
                f'font-weight="700" fill="{col_r}">{lbl_r}</text>'
            )

    # Bottom GND square pad note
    y_gnd_note = BY0 + (137.3 - BOARD_Y0_MM) * SCALE
    elems.append(
        f'<text x="{bx_left - 12:.1f}" y="{y_gnd_note:.1f}" text-anchor="end" '
        f'font-size="8.5" fill="#64748B">■ 方焊盘</text>'
    )
    elems.append(
        f'<text x="{bx_right + 12:.1f}" y="{y_gnd_note:.1f}" text-anchor="start" '
        f'font-size="8.5" fill="#64748B">方焊盘 ■</text>'
    )

    def add_pill_1line(
        ref: str,
        val_txt: str,
        cx: float,
        cy: float,
        cat: str,
        w: float,
        h: float = 15.0,
        f_ref: float = 8.4,
        f_val: float = 7.7,
        stroke_w: float = 1.25,
    ) -> None:
        c = COLORS[cat]
        x0, y0 = cx - w / 2.0, cy - h / 2.0
        bboxes.append((ref, x0, y0, x0 + w, y0 + h))
        elems.append(
            f'<g filter="url(#pillShadow)">'
            f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" rx="3.2" '
            f'fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="{stroke_w}"/>'
            f'<text x="{cx:.2f}" y="{cy + 2.9:.2f}" text-anchor="middle" '
            f'font-family="Liberation Sans, Noto Sans CJK SC, sans-serif">'
            f'<tspan font-size="{f_ref}" font-weight="700" fill="{c["ref"]}">{html.escape(ref)}</tspan>'
            f'<tspan font-size="{f_val}" font-weight="600" fill="{c["val"]}"> {html.escape(val_txt)}</tspan>'
            f'</text></g>'
        )

    def add_pill_2line(
        ref: str,
        val_txt: str,
        cx: float,
        cy: float,
        cat: str,
        w: float,
        h: float = 23.0,
        f_ref: float = 8.4,
        f_val: float = 7.4,
        stroke_w: float = 1.25,
    ) -> None:
        c = COLORS[cat]
        x0, y0 = cx - w / 2.0, cy - h / 2.0
        bboxes.append((ref, x0, y0, x0 + w, y0 + h))
        elems.append(
            f'<g filter="url(#pillShadow)">'
            f'<rect x="{x0:.2f}" y="{y0:.2f}" width="{w:.2f}" height="{h:.2f}" rx="3.2" '
            f'fill="{c["bg"]}" stroke="{c["border"]}" stroke-width="{stroke_w}"/>'
            f'<text x="{cx:.2f}" y="{cy - 1.7:.2f}" text-anchor="middle" '
            f'font-family="Liberation Sans, Noto Sans CJK SC, sans-serif" '
            f'font-size="{f_ref}" font-weight="700" fill="{c["ref"]}">{html.escape(ref)}</text>'
            f'<text x="{cx:.2f}" y="{cy + 8.3:.2f}" text-anchor="middle" '
            f'font-family="Liberation Sans, Noto Sans CJK SC, sans-serif" '
            f'font-size="{f_val}" font-weight="600" fill="{c["val"]}">{html.escape(val_txt)}</text>'
            f'</g>'
        )

    def add_pin1_badge(tag: str, cx: float, cy: float, r: float = 6.2, text: str = "1") -> None:
        bboxes.append((tag, cx - r, cy - r, cx + r, cy + r))
        elems.append(
            f'<g filter="url(#pillShadow)">'
            f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="#FACC15" stroke="#713F12" stroke-width="1.1"/>'
            f'<text x="{cx:.2f}" y="{cy + 3.0:.2f}" text-anchor="middle" '
            f'font-family="Liberation Sans, sans-serif" font-size="8.2" font-weight="800" fill="#0F172A">{text}</text>'
            f'</g>'
        )

    # 1. Passives & D3 (31 components)
    horizontal_passives = {
        "R7", "C12", "C9", "C10", "R9", "R20", "C21", "L1", "C3",
        "R18", "C4", "C5", "R15", "R14", "C22",
    }
    vertical_passives = {
        "C8", "L2", "C19", "C20", "C11", "C2", "C15", "C14",
        "C13", "C25", "R8", "C23", "C24", "R10", "R11", "D3",
    }
    rf_0201 = {"C2", "C3", "L1"}

    # Custom slight nudges (in CSS px) only where helpful to maximize gaps
    nudges = {
        "L1": (-2.0, -2.0),
        "C3": (-2.0, 2.0),
        "C2": (1.0, 0.0),
    }

    for ref in sorted(horizontal_passives | vertical_passives):
        rec = front[ref]
        cx, cy = mm2svg(rec["x"], rec["y"])
        dx, dy = nudges.get(ref, (0.0, 0.0))
        cx += dx
        cy += dy

        if ref in rf_0201:
            cat = "rf0201"
            sw = 1.7
        elif ref == "D3":
            cat = "diode"
            sw = 1.35
        elif ref.startswith("C"):
            cat = "cap"
            sw = 1.25
        elif ref.startswith("R"):
            cat = "res"
            sw = 1.25
        else:
            cat = "ind"
            sw = 1.35

        val_txt = format_short_val(ref, rec["val"])

        if ref in horizontal_passives:
            # Estimate pill width tightly from character count
            char_len = len(ref) + 1 + len(val_txt)
            w = max(38.0, min(58.0, char_len * 5.2 + 9.0))
            if ref in ("L1", "C3"):
                add_pill_1line(ref, val_txt, cx, cy, cat, w=45.5, h=14.2, f_ref=8.0, f_val=7.4, stroke_w=sw)
            else:
                add_pill_1line(ref, val_txt, cx, cy, cat, w=w, h=15.0, stroke_w=sw)
        else:
            # Vertical 2-line pill: must stay <= 30.5 px wide so 36 px pitch has >= 5.5 px clear gap!
            max_chars = max(len(ref), len(val_txt))
            if ref == "D3":
                w = 32.0
            elif max_chars >= 5:  # 100nF, 3.0nH, 2.0nH
                w = 30.0
            else:
                w = 27.5
            add_pill_2line(
                ref,
                val_txt,
                cx,
                cy,
                cat,
                w=w,
                h=22.5,
                f_ref=8.2,
                f_val=7.0 if max_chars >= 5 else 7.4,
                stroke_w=sw,
            )

    # Compact 0201 callout badge cleanly in the open green gap above L1 (Y=112.50 mm)
    c0201_x, c0201_y = mm2svg(109.60, 112.50)
    w02, h02 = 44.0, 12.2
    bboxes.append(("TAG_0201", c0201_x - w02 / 2, c0201_y - h02 / 2, c0201_x + w02 / 2, c0201_y + h02 / 2))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{c0201_x - w02/2:.2f}" y="{c0201_y - h02/2:.2f}" width="{w02:.2f}" height="{h02:.2f}" rx="3" '
        f'fill="#BE185D" stroke="#FBCFE8" stroke-width="0.9"/>'
        f'<text x="{c0201_x:.2f}" y="{c0201_y + 2.8:.2f}" text-anchor="middle" '
        f'font-size="7.6" font-weight="800" fill="#FFFFFF">0201 ×3</text></g>'
    )

    # 2. Large & Medium Components (11 components)
    # AE1 (blue ceramic antenna body is centered around X=107.85, Y=111.27)
    ax, ay = mm2svg(107.75, 111.27)
    bboxes.append(("AE1", ax - 48, ay - 14, ax + 48, ay + 14))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{ax - 48:.2f}" y="{ay - 14:.2f}" width="96" height="28" rx="4" '
        f'fill="rgba(15, 23, 42, 0.72)" stroke="#93C5FD" stroke-width="1.2"/>'
        f'<text x="{ax:.2f}" y="{ay - 2.0:.2f}" text-anchor="middle" font-size="10.5" font-weight="800" fill="#FFFFFF">AE1</text>'
        f'<text x="{ax:.2f}" y="{ay + 9.2:.2f}" text-anchor="middle" font-size="7.4" font-weight="600" fill="#BFDBFE">RFANT5220110A0T</text>'
        f'</g>'
    )
    # AE1 feed indicator right beside white dot (111.5, 111.27), keeping white dot visible
    fx_ae, fy_ae = mm2svg(112.30, 111.27)
    bboxes.append(("AE1_P1", fx_ae - 17, fy_ae - 7, fx_ae + 17, fy_ae + 7))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{fx_ae - 17:.2f}" y="{fy_ae - 7:.2f}" width="34" height="14" rx="3" '
        f'fill="#FACC15" stroke="#713F12" stroke-width="0.9"/>'
        f'<text x="{fx_ae:.2f}" y="{fy_ae + 2.8:.2f}" text-anchor="middle" font-size="7.6" font-weight="800" fill="#0F172A">←①馈电</text>'
        f'</g>'
    )

    # U1 (ESP32-C6FH4, huge black QFN-32 diamond at 109.90, 118.35)
    ux, uy = mm2svg(front["U1"]["x"], front["U1"]["y"])
    bboxes.append(("U1", ux - 48, uy - 24, ux + 48, uy + 24))
    elems.append(
        f'<g>'
        f'<text x="{ux:.2f}" y="{uy - 9.0:.2f}" text-anchor="middle" font-size="14.5" font-weight="800" fill="#FFFFFF">U1</text>'
        f'<text x="{ux:.2f}" y="{uy + 6.5:.2f}" text-anchor="middle" font-size="10.0" font-weight="700" fill="#67E8F9">ESP32-C6FH4</text>'
        f'<text x="{ux:.2f}" y="{uy + 19.0:.2f}" text-anchor="middle" font-size="7.8" font-weight="600" fill="#CBD5E1">QFN-32 · 4MB Flash</text>'
        f'</g>'
    )
    # U1 Pin 1 badge right inside top corner below white dot
    u1p1x, u1p1y = mm2svg(109.90, 116.15)
    add_pin1_badge("U1_P1", u1p1x, u1p1y, r=6.6, text="1")

    # Y1 (40MHz crystal at 115.16, 116.90)
    yx, yy = mm2svg(front["Y1"]["x"], front["Y1"]["y"])
    bboxes.append(("Y1", yx - 27, yy - 15, yx + 27, yy + 15))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{yx - 27:.2f}" y="{yy - 15:.2f}" width="54" height="30" rx="4" '
        f'fill="rgba(15, 23, 42, 0.86)" stroke="#34D399" stroke-width="1.3"/>'
        f'<text x="{yx:.2f}" y="{yy - 4.0:.2f}" text-anchor="middle" font-size="9.0" font-weight="800" fill="#ECFDF5">Y1</text>'
        f'<text x="{yx:.2f}" y="{yy + 4.8:.2f}" text-anchor="middle" font-size="7.6" font-weight="700" fill="#A7F3D0">40MHz</text>'
        f'<text x="{yx:.2f}" y="{yy + 12.6:.2f}" text-anchor="middle" font-size="6.8" font-weight="600" fill="#CBD5E1">CL=8pF</text>'
        f'</g>'
    )
    yp1x, yp1y = mm2svg(116.18, 116.12)
    add_pin1_badge("Y1_P1", yp1x, yp1y, r=5.4, text="1")

    # D7 (0603 red +3V3 power LED at 104.60, 121.89, rot=0 -> K on left, A on right)
    d7x, d7y = mm2svg(front["D7"]["x"], front["D7"]["y"])
    bboxes.append(("D7", d7x - 27, d7y - 10.5, d7x + 27, d7y + 10.5))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{d7x - 27:.2f}" y="{d7y - 10.5:.2f}" width="54" height="21" rx="3.5" '
        f'fill="rgba(38, 12, 20, 0.90)" stroke="#FB7185" stroke-width="1.35"/>'
        f'<text x="{d7x:.2f}" y="{d7y - 1.0:.2f}" text-anchor="middle" font-size="8.6" font-weight="800" fill="#FFE4E6">D7 · 红灯</text>'
        f'<text x="{d7x:.2f}" y="{d7y + 7.8:.2f}" text-anchor="middle" font-size="6.9" font-weight="700" fill="#FDA4AF">←K 3V3电源</text>'
        f'</g>'
    )
    d7kx, d7ky = mm2svg(front["D7"]["x"] - 1.15, front["D7"]["y"])
    add_pin1_badge("D7_K", d7kx, d7ky, r=5.4, text="K")

    # D2 (WS2812B-2020 at 114.25, 121.45) - shift pill slightly down so RGB die & notch remain visible
    d2x, d2y = mm2svg(front["D2"]["x"], front["D2"]["y"])
    d2_py = d2y + 13.0
    bboxes.append(("D2", d2x - 26, d2_py - 11.5, d2x + 26, d2_py + 11.5))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{d2x - 26:.2f}" y="{d2_py - 11.5:.2f}" width="52" height="23" rx="3.5" '
        f'fill="rgba(38, 12, 20, 0.90)" stroke="#FB7185" stroke-width="1.35"/>'
        f'<text x="{d2x:.2f}" y="{d2_py - 1.5:.2f}" text-anchor="middle" font-size="8.8" font-weight="800" fill="#FFE4E6">D2</text>'
        f'<text x="{d2x:.2f}" y="{d2_py + 8.2:.2f}" text-anchor="middle" font-size="7.0" font-weight="700" fill="#FDA4AF">WS2812B</text>'
        f'</g>'
    )
    d2p1x, d2p1y = mm2svg(113.15, 120.48)
    add_pin1_badge("D2_P1", d2p1x, d2p1y, r=5.5, text="1")

    # SW1 & SW2 (centered right over dark switch buttons, keeping physical RST/BOOT silkscreens uncovered)
    for ref, role in (("SW1", "RESET"), ("SW2", "BOOT")):
        sx, sy = mm2svg(front[ref]["x"], front[ref]["y"])
        bboxes.append((ref, sx - 32, sy - 13, sx + 32, sy + 13))
        elems.append(
            f'<g filter="url(#pillShadow)">'
            f'<rect x="{sx - 32:.2f}" y="{sy - 13:.2f}" width="64" height="26" rx="5" '
            f'fill="rgba(15, 23, 42, 0.84)" stroke="#94A3B8" stroke-width="1.2"/>'
            f'<text x="{sx:.2f}" y="{sy - 1.5:.2f}" text-anchor="middle" font-size="9.0" font-weight="800" fill="#FFFFFF">{ref} · {role}</text>'
            f'<text x="{sx:.2f}" y="{sy + 9.2:.2f}" text-anchor="middle" font-size="6.8" font-weight="600" fill="#CBD5E1">YTS1T0163ABJ00</text>'
            f'</g>'
        )

    # D4 (USBLC6-2SC6 at 105.91, 128.10)
    d4x, d4y = mm2svg(front["D4"]["x"], front["D4"]["y"])
    bboxes.append(("D4", d4x - 28, d4y - 16, d4x + 28, d4y + 16))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{d4x - 28:.2f}" y="{d4y - 16:.2f}" width="56" height="32" rx="4" '
        f'fill="rgba(38, 12, 20, 0.90)" stroke="#FB7185" stroke-width="1.35"/>'
        f'<text x="{d4x:.2f}" y="{d4y - 4.5:.2f}" text-anchor="middle" font-size="9.2" font-weight="800" fill="#FFE4E6">D4</text>'
        f'<text x="{d4x:.2f}" y="{d4y + 4.8:.2f}" text-anchor="middle" font-size="7.4" font-weight="700" fill="#FDA4AF">USBLC6-2SC6</text>'
        f'<text x="{d4x:.2f}" y="{d4y + 13.0:.2f}" text-anchor="middle" font-size="6.8" font-weight="600" fill="#FECDD3">USB ESD</text>'
        f'</g>'
    )
    d4p1x, d4p1y = mm2svg(104.58, 126.95)
    add_pin1_badge("D4_P1", d4p1x, d4p1y, r=5.6, text="1")

    # D5 (BAT760-7 at 109.35, 128.05) - pill slightly above bottom cathode bar + K↓ tag right below
    d5x, d5y = mm2svg(front["D5"]["x"], front["D5"]["y"])
    d5_py = d5y - 5.0
    bboxes.append(("D5", d5x - 22, d5_py - 12, d5x + 22, d5_py + 12))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{d5x - 22:.2f}" y="{d5_py - 12:.2f}" width="44" height="24" rx="3.5" '
        f'fill="rgba(38, 12, 20, 0.90)" stroke="#FB7185" stroke-width="1.35"/>'
        f'<text x="{d5x:.2f}" y="{d5_py - 1.5:.2f}" text-anchor="middle" font-size="8.8" font-weight="800" fill="#FFE4E6">D5</text>'
        f'<text x="{d5x:.2f}" y="{d5_py + 8.5:.2f}" text-anchor="middle" font-size="6.8" font-weight="700" fill="#FDA4AF">1N5819WS</text>'
        f'</g>'
    )
    d5kx, d5ky = mm2svg(109.35, 129.55)
    bboxes.append(("D5_K", d5kx - 20, d5ky - 7, d5kx + 20, d5ky + 7))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{d5kx - 20:.2f}" y="{d5ky - 7:.2f}" width="40" height="14" rx="3" '
        f'fill="#FACC15" stroke="#713F12" stroke-width="0.9"/>'
        f'<text x="{d5kx:.2f}" y="{d5ky + 2.8:.2f}" text-anchor="middle" font-size="7.6" font-weight="800" fill="#0F172A">K↓ 阴极</text>'
        f'</g>'
    )

    # U2 (AP2112K-3.3 at 112.45, 128.10)
    u2x, u2y = mm2svg(front["U2"]["x"], front["U2"]["y"])
    bboxes.append(("U2", u2x - 28, u2y - 16, u2x + 28, u2y + 16))
    elems.append(
        f'<g filter="url(#pillShadow)">'
        f'<rect x="{u2x - 28:.2f}" y="{u2y - 16:.2f}" width="56" height="32" rx="4" '
        f'fill="rgba(10, 26, 22, 0.90)" stroke="#34D399" stroke-width="1.35"/>'
        f'<text x="{u2x:.2f}" y="{u2y - 4.5:.2f}" text-anchor="middle" font-size="9.2" font-weight="800" fill="#ECFDF5">U2</text>'
        f'<text x="{u2x:.2f}" y="{u2y + 4.8:.2f}" text-anchor="middle" font-size="7.4" font-weight="700" fill="#A7F3D0">AP2112K</text>'
        f'<text x="{u2x:.2f}" y="{u2y + 13.0:.2f}" text-anchor="middle" font-size="6.9" font-weight="700" fill="#6EE7B7">3.3V LDO</text>'
        f'</g>'
    )
    u2p1x, u2p1y = mm2svg(113.78, 129.25)
    add_pin1_badge("U2_P1", u2p1x, u2p1y, r=5.6, text="1")

    # J1 (USB4105-GF-A at 110.00, 134.725) - placed cleanly on lower flat silver shell
    j1x, j1y = mm2svg(110.00, 135.75)
    bboxes.append(("J1", j1x - 68, j1y - 17, j1x + 68, j1y + 17))
    elems.append(
        f'<g>'
        f'<rect x="{j1x - 68:.2f}" y="{j1y - 17:.2f}" width="136" height="34" rx="5" '
        f'fill="rgba(248, 250, 252, 0.78)" stroke="#94A3B8" stroke-width="1.1"/>'
        f'<text x="{j1x:.2f}" y="{j1y - 2.0:.2f}" text-anchor="middle" font-size="11.2" font-weight="800" fill="#0F172A">J1 · TYPE-C-31-M-12</text>'
        f'<text x="{j1x:.2f}" y="{j1y + 11.2:.2f}" text-anchor="middle" font-size="8.2" font-weight="600" fill="#334155">韩荣 USB-C 16P 卧贴 (C165948)</text>'
        f'</g>'
    )

    # Automated collision verification across all bounding boxes
    overlaps = []
    gaps = []
    for i in range(len(bboxes)):
        n1, ax0, ay0, ax1, ay1 = bboxes[i]
        for j in range(i + 1, len(bboxes)):
            n2, bx0_, by0_, bx1_, by1_ = bboxes[j]
            dx = max(0.0, max(ax0 - bx1_, bx0_ - ax1))
            dy = max(0.0, max(ay0 - by1_, by0_ - ay1))
            if dx == 0.0 and dy == 0.0:
                ox = min(ax1, bx1_) - max(ax0, bx0_)
                oy = min(ay1, by1_) - max(ay0, by0_)
                overlaps.append((n1, n2, ox, oy))
            else:
                gaps.append((math.hypot(dx, dy), n1, n2, dx, dy))

    gaps.sort()
    print(f"Total checked label/badge boxes: {len(bboxes)}")
    print("Top 10 tightest label pairs (CSS px):")
    for dist, n1, n2, dx, dy in gaps[:10]:
        print(f"  {n1:8s} - {n2:8s}: gap={dist:5.2f} px (dx={dx:5.2f}, dy={dy:5.2f})")
    if overlaps:
        for n1, n2, ox, oy in overlaps:
            print(f"  [OVERLAP] {n1} vs {n2}: overlap=({ox:.2f}, {oy:.2f}) px", file=sys.stderr)
        raise SystemExit(f"Found {len(overlaps)} label overlaps! Adjust layout before rendering.")
    print("Collision check PASSED: 0 overlaps.")

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_W}" height="{SVG_H}" '
        f'viewBox="0 0 {SVG_W} {SVG_H}">\n'
        + "\n".join(elems)
        + "\n</svg>"
    )


def build_html(board_svg: str, bot_b64: str) -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {VIEW_W}px;
    height: {VIEW_H}px;
    overflow: hidden;
    background: #F8FAFC;
    color: #0F172A;
    font-family: 'Noto Sans CJK SC', 'Liberation Sans', 'DejaVu Sans', sans-serif;
    -webkit-font-smoothing: antialiased;
  }}
  .page {{
    width: {VIEW_W}px;
    height: {VIEW_H}px;
    padding: 18px 20px 18px 20px;
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  /* Header */
  .header {{
    height: 62px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 18px;
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.05);
  }}
  .title-block h1 {{
    font-size: 20px;
    font-weight: 800;
    letter-spacing: 0.2px;
    color: #0F172A;
    line-height: 1.25;
  }}
  .title-block .sub {{
    font-size: 11.8px;
    color: #475569;
    margin-top: 2px;
  }}
  .legend {{
    display: flex;
    align-items: center;
    gap: 7px;
    flex-wrap: nowrap;
  }}
  .leg-item {{
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 8px;
    border-radius: 6px;
    background: #F1F5F9;
    border: 1px solid #E2E8F0;
    font-size: 11px;
    font-weight: 600;
    color: #1E293B;
    white-space: nowrap;
  }}
  .swatch {{
    width: 9px;
    height: 9px;
    border-radius: 2.5px;
    display: inline-block;
  }}
  .swatch-circle {{
    width: 11px;
    height: 11px;
    border-radius: 50%;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    background: #FACC15;
    border: 1px solid #713F12;
    font-size: 8px;
    font-weight: 800;
    color: #0F172A;
  }}

  /* Main body */
  .main {{
    flex: 1;
    display: flex;
    gap: 18px;
    min-height: 0;
  }}
  .left-card {{
    width: 814px;
    background: #EEF2F6;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }}
  .card-bar {{
    height: 32px;
    background: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    padding: 0 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 11.5px;
    font-weight: 700;
    color: #1E293B;
  }}
  .card-bar .hint {{
    font-size: 10.8px;
    font-weight: 500;
    color: #64748B;
  }}
  .svg-wrap {{
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
  }}

  /* Right panel */
  .right-col {{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 12px;
    min-width: 0;
  }}
  .panel {{
    background: #FFFFFF;
    border: 1px solid #CBD5E1;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
  }}
  .panel-hdr {{
    height: 30px;
    background: #F8FAFC;
    border-bottom: 1px solid #E2E8F0;
    padding: 0 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 800;
    color: #0F172A;
  }}
  .panel-hdr .badge {{
    font-size: 10.2px;
    font-weight: 600;
    color: #475569;
  }}
  .panel-body {{
    padding: 8px 12px 10px 12px;
  }}

  /* Passive 2-column grid */
  .passive-grid {{
    display: grid;
    grid-template-columns: 1.18fr 1fr;
    gap: 12px;
  }}
  .sub-title {{
    font-size: 11.2px;
    font-weight: 800;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .sub-title.cap {{ color: #0369A1; }}
  .sub-title.res {{ color: #B45309; }}
  .sub-title.ind {{ color: #6D28D9; margin-top: 8px; }}

  table.bom {{
    width: 100%;
    border-collapse: collapse;
    font-size: 10.6px;
    line-height: 1.32;
  }}
  table.bom th {{
    text-align: left;
    font-size: 9.8px;
    font-weight: 700;
    color: #64748B;
    border-bottom: 1px solid #CBD5E1;
    padding: 2px 3px 3px 3px;
  }}
  table.bom td {{
    padding: 3.3px 3px;
    border-bottom: 1px solid #F1F5F9;
    vertical-align: top;
  }}
  table.bom tr:last-child td {{ border-bottom: none; }}
  .val {{ font-weight: 800; color: #0F172A; white-space: nowrap; }}
  .qty {{
    font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace;
    color: #475569;
    font-weight: 700;
    white-space: nowrap;
  }}
  .refs {{
    font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace;
    font-weight: 700;
    color: #1E293B;
  }}
  .pkg-0201 {{
    display: inline-block;
    padding: 0 4px;
    border-radius: 3px;
    background: #FCE7F3;
    border: 1px solid #F472B6;
    color: #9D174D;
    font-size: 9.2px;
    font-weight: 800;
    white-space: nowrap;
  }}
  .pkg-0402 {{
    display: inline-block;
    padding: 0 3px;
    border-radius: 3px;
    background: #F1F5F9;
    color: #475569;
    font-size: 9.2px;
    font-weight: 600;
    white-space: nowrap;
  }}
  .note-sm {{
    font-size: 9.6px;
    color: #64748B;
  }}
  .c14-hi {{
    color: #0369A1;
    text-decoration: underline;
    text-decoration-style: dotted;
  }}

  /* Active parts table */
  table.active {{
    width: 100%;
    border-collapse: collapse;
    font-size: 10.6px;
    line-height: 1.34;
  }}
  table.active th {{
    text-align: left;
    font-size: 9.8px;
    font-weight: 700;
    color: #64748B;
    border-bottom: 1px solid #CBD5E1;
    padding: 2px 4px 3px 4px;
  }}
  table.active td {{
    padding: 3.4px 4px;
    border-bottom: 1px solid #F1F5F9;
    vertical-align: middle;
  }}
  table.active tr:last-child td {{ border-bottom: none; }}
  .ref-pill {{
    display: inline-block;
    padding: 1px 5px;
    border-radius: 4px;
    font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace;
    font-size: 10.2px;
    font-weight: 800;
    white-space: nowrap;
  }}
  .rp-ic {{ background: #DCFCE7; color: #065F46; border: 1px solid #86EFAC; }}
  .rp-diode {{ background: #FFE4E6; color: #9F1239; border: 1px solid #FDA4AF; }}
  .rp-other {{ background: #E2E8F0; color: #1E293B; border: 1px solid #CBD5E1; }}
  .mpn {{
    font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace;
    font-size: 10.0px;
    font-weight: 700;
    color: #0F172A;
    white-space: nowrap;
  }}
  .pkg {{ font-size: 9.8px; color: #475569; white-space: nowrap; }}
  .pol {{ font-size: 10.3px; color: #1E293B; }}
  .pol b {{ color: #B45309; }}
  .pol b.red {{ color: #BE123C; }}

  /* Bottom card: Back inset + tips */
  .bottom-row {{
    flex: 1;
    display: flex;
    gap: 14px;
    align-items: center;
  }}
  .back-inset {{
    width: 204px;
    flex-shrink: 0;
    background: #EEF2F6;
    border: 1px solid #CBD5E1;
    border-radius: 8px;
    padding: 8px 10px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .back-inset-title {{
    font-size: 10.2px;
    font-weight: 700;
    color: #334155;
    margin-bottom: 5px;
  }}
  .back-img-wrap {{
    position: relative;
    width: 184px;
    height: 222px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .back-img-wrap img {{
    height: 218px;
    width: auto;
    filter: drop-shadow(0 2px 4px rgba(15,23,42,0.22));
  }}
  .back-tag {{
    position: absolute;
    top: 4px;
    padding: 1px 5px;
    border-radius: 4px;
    background: #0F172A;
    color: #FFFFFF;
    font-family: 'Noto Sans Mono', 'DejaVu Sans Mono', monospace;
    font-size: 9.5px;
    font-weight: 800;
  }}
  .back-tag.left {{ left: 2px; }}
  .back-tag.right {{ right: 2px; }}
  .back-sub {{
    font-size: 9.2px;
    color: #475569;
    margin-top: 3px;
    text-align: center;
  }}

  .tips-box {{
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }}
  .tips-box .hdr-spec {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 7px;
    padding: 6px 9px;
    font-size: 10.5px;
    line-height: 1.4;
    color: #1E293B;
  }}
  .tips-box .hdr-spec b {{ color: #0F172A; }}
  .tips-list {{
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 4.5px;
    font-size: 10.5px;
    line-height: 1.38;
    color: #1E293B;
  }}
  .tips-list li {{
    display: flex;
    gap: 6px;
    align-items: flex-start;
  }}
  .step-num {{
    flex-shrink: 0;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: #0F172A;
    color: #FFFFFF;
    font-size: 9.5px;
    font-weight: 800;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
  }}
</style>
</head>
<body>
<div class="page">
  <div class="header">
    <div class="title-block">
      <h1>ESP32-C6 Pico Rev B · 3D 焊接丝印参考图</h1>
      <div class="sub">18 × 28 mm · 4 层板 · 正面 42 颗贴片器件（含 3 颗 0201）+ 背面 2 排 2.00 mm 排针 · 天线朝上 / USB 朝下</div>
    </div>
    <div class="legend">
      <span class="leg-item"><span class="swatch" style="background:#38BDF8"></span>电容 C</span>
      <span class="leg-item"><span class="swatch" style="background:#FBBF24"></span>电阻 R</span>
      <span class="leg-item"><span class="swatch" style="background:#A78BFA"></span>电感 L</span>
      <span class="leg-item"><span class="swatch" style="background:#EC4899"></span>0201 射频</span>
      <span class="leg-item"><span class="swatch" style="background:#34D399"></span>IC / 晶振</span>
      <span class="leg-item"><span class="swatch" style="background:#FB7185"></span>二极管 / LED</span>
      <span class="leg-item"><span class="swatch-circle">1</span>1脚 / 极性</span>
    </div>
  </div>

  <div class="main">
    <div class="left-card">
      <div class="card-bar">
        <span>正面视图（TOP VIEW）· 直接标注位号与参数</span>
        <span class="hint">两侧标注为背面 J2 / J3 排针脚序对照 · 绿色底板保留原 3D 实物特征</span>
      </div>
      <div class="svg-wrap">
        {board_svg}
      </div>
    </div>

    <div class="right-col">
      <!-- Card 1: Passives grouped by value -->
      <div class="panel">
        <div class="panel-hdr">
          <span>阻容感逐料焊接清单（按同规格分组贴放）</span>
          <span class="badge">共 30 颗：19 电容 + 9 电阻 + 2 电感</span>
        </div>
        <div class="panel-body">
          <div class="passive-grid">
            <div>
              <div class="sub-title cap">■ 电容 C（19 颗，7 种规格）</div>
              <table class="bom">
                <thead>
                  <tr><th>参数</th><th>量</th><th>封装</th><th>位号</th></tr>
                </thead>
                <tbody>
                  <tr><td class="val">2.4 pF</td><td class="qty">×1</td><td><span class="pkg-0201">0201</span></td><td class="refs">C2 <span class="note-sm">村田 C0G 天线侧</span></td></tr>
                  <tr><td class="val">2.2 pF</td><td class="qty">×1</td><td><span class="pkg-0201">0201</span></td><td class="refs">C3 <span class="note-sm">村田 C0G 芯片侧</span></td></tr>
                  <tr><td class="val">12 pF</td><td class="qty">×2</td><td><span class="pkg-0402">0402</span></td><td class="refs">C4, C5 <span class="note-sm">晶振负载 C0G</span></td></tr>
                  <tr><td class="val">10 nF</td><td class="qty">×1</td><td><span class="pkg-0402">0402</span></td><td class="refs">C15 <span class="note-sm">三星 50V C15195</span></td></tr>
                  <tr><td class="val">100 nF</td><td class="qty">×5</td><td><span class="pkg-0402">0402</span></td><td class="refs">C10, C11, C12, C13, C24 <span class="note-sm">C1525</span></td></tr>
                  <tr><td class="val">1 µF</td><td class="qty">×4</td><td><span class="pkg-0402">0402</span></td><td class="refs">C9, C14, C21, C25 <span class="note-sm">三星 25V C52923</span></td></tr>
                  <tr><td class="val">10 µF</td><td class="qty">×5</td><td><span class="pkg-0402">0402</span></td><td class="refs">C8, C19, C20, C22, C23 <span class="note-sm">三星 10V C315248</span></td></tr>
                </tbody>
              </table>
            </div>

            <div>
              <div class="sub-title res">■ 电阻 R（9 颗，全 0402 ±1%）</div>
              <table class="bom">
                <thead>
                  <tr><th>阻值</th><th>量</th><th>位号</th><th>用途</th></tr>
                </thead>
                <tbody>
                  <tr><td class="val">0 Ω</td><td class="qty">×1</td><td class="refs">R18</td><td class="note-sm">晶振串联</td></tr>
                  <tr><td class="val">499 Ω</td><td class="qty">×2</td><td class="refs">R14, R15</td><td class="note-sm">UART0/RGB直驱</td></tr>
                  <tr><td class="val">1.0 kΩ</td><td class="qty">×1</td><td class="refs">R20</td><td class="note-sm">红灯限流 C11702</td></tr>
                  <tr><td class="val">3.3 kΩ</td><td class="qty">×1</td><td class="refs">R9</td><td class="note-sm">GPIO8 上拉</td></tr>
                  <tr><td class="val">5.1 kΩ</td><td class="qty">×2</td><td class="refs">R10, R11</td><td class="note-sm">USB CC1/CC2</td></tr>
                  <tr><td class="val">10 kΩ</td><td class="qty">×2</td><td class="refs">R7, R8</td><td class="note-sm">EN/BOOT 上拉</td></tr>
                </tbody>
              </table>

              <div class="sub-title ind">■ 电感 L（2 颗，注意区分 0201 / 0402）</div>
              <table class="bom">
                <thead>
                  <tr><th>感值</th><th>封装</th><th>位号</th><th>料号 / 用途</th></tr>
                </thead>
                <tbody>
                  <tr><td class="val">3.0 nH</td><td><span class="pkg-0201">0201</span></td><td class="refs">L1</td><td class="note-sm">LQP03HQ3N0B02D RF</td></tr>
                  <tr><td class="val">2.0 nH</td><td><span class="pkg-0402">0402</span></td><td class="refs">L2</td><td class="note-sm">LQG15HS2N0S02D V3A</td></tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <!-- Card 2: Active & Special Components -->
      <div class="panel">
        <div class="panel-hdr">
          <span>芯片 / 二极管 / 功能件与极性方向核对表</span>
          <span class="badge">正面 12 颗（焊接前逐项核对 ① 脚与阴极）</span>
        </div>
        <div class="panel-body">
          <table class="active">
            <thead>
              <tr><th style="width:52px">位号</th><th style="width:136px">型号 MPN</th><th style="width:82px">封装</th><th>极性 / 方向与焊接要点</th></tr>
            </thead>
            <tbody>
              <tr><td><span class="ref-pill rp-ic">U1</span></td><td class="mpn">ESP32-C6FH4</td><td class="pkg">QFN-32 5×5</td><td class="pol"><b>① 在正上角</b>（对准白点），中央散热焊盘须上锡回流</td></tr>
              <tr><td><span class="ref-pill rp-ic">U2</span></td><td class="mpn">AP2112K-3.3TRG1</td><td class="pkg">SOT-23-5</td><td class="pol"><b>① 在右下角</b>（对准白三角），3.3 V 稳压器</td></tr>
              <tr><td><span class="ref-pill rp-diode">D7</span></td><td class="mpn">KT-0603R</td><td class="pkg">0603 LED</td><td class="pol"><b class="red">阴极 K 朝左</b>（绿点/丝印U框朝左），C2286 +3V3 电源红灯</td></tr>
              <tr><td><span class="ref-pill rp-diode">D2</span></td><td class="mpn">WS2812B-2020-V6</td><td class="pkg">2020 4P</td><td class="pol"><b class="red">① 缺口在左上</b>（对准丝印缺口），C52917434，控温防过热</td></tr>
              <tr><td><span class="ref-pill rp-diode">D4</span></td><td class="mpn">USBLC6-2SC6</td><td class="pkg">SOT-23-6</td><td class="pol"><b>① 在左上角</b>（对准白三角），台舟 C2827654 USB ESD</td></tr>
              <tr><td><span class="ref-pill rp-diode">D5</span></td><td class="mpn">1N5819WS</td><td class="pkg">SOD-323</td><td class="pol"><b class="red">阴极 K 朝下</b>（色环对准底横杠），C191023 防倒灌肖特基</td></tr>
              <tr><td><span class="ref-pill rp-diode">D3</span></td><td class="mpn">ESD9B5.0ST5G</td><td class="pkg">SOD-923</td><td class="pol">双向 TVS <b>无极性</b>，USB VBUS 过压保护</td></tr>
              <tr><td><span class="ref-pill rp-ic">Y1</span></td><td class="mpn">K2B400000810</td><td class="pkg">2016 4P</td><td class="pol">40 MHz / CL=8 pF ±10 ppm（C2835990），<b>① 在右上</b>（0°/180°等价）</td></tr>
              <tr><td><span class="ref-pill rp-other">AE1</span></td><td class="mpn">RFANT5220110A0T</td><td class="pkg">5.2×2.0</td><td class="pol"><b>馈电端朝右</b>（对准右侧白点），左侧为开路铜片</td></tr>
              <tr><td><span class="ref-pill rp-other">SW1/2</span></td><td class="mpn">YTS1T0163ABJ00</td><td class="pkg">4.2×3.2</td><td class="pol">左 <b>SW1 = RESET</b>，右 <b>SW2 = BOOT</b>，黑椭圆顶按 (C3001423)</td></tr>
              <tr><td><span class="ref-pill rp-other">J1</span></td><td class="mpn">TYPE-C-31-M-12</td><td class="pkg">USB-C 16P</td><td class="pol">韩荣卧贴母座 (C165948)，带定位柱，四角固定脚吃锡饱满</td></tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Card 3: Back view + Practical Soldering Order -->
      <div class="panel" style="flex: 1; display: flex; flex-direction: column;">
        <div class="panel-hdr">
          <span>背面排针对照（J2 / J3）与建议手焊顺序</span>
          <span class="badge">背面 2 排直插 · 全板共 44 个器件</span>
        </div>
        <div class="panel-body" style="flex: 1; display: flex;">
          <div class="bottom-row">
            <div class="back-inset">
              <div class="back-inset-title">背面视图（BOTTOM VIEW）</div>
              <div class="back-img-wrap">
                <span class="back-tag left">J3</span>
                <img src="data:image/png;base64,{bot_b64}" alt="Bottom 3D view"/>
                <span class="back-tag right">J2</span>
              </div>
              <div class="back-sub">左 J3 (0…5V, G) · 右 J2 (1…3V3, G)</div>
            </div>

            <div class="tips-box">
              <div class="hdr-spec">
                <b>背面排针 J2, J3：</b><code>XDZ200-1-12-Z-2.0-G1</code>（1×12，2.00 mm 间距，0.50 mm 方针）。<br/>
                两排底端（USB 侧）的<b>方形焊盘均为 GND</b>，其余 22 孔为圆焊盘。
              </div>
              <ul class="tips-list">
                <li><span class="step-num">1</span><span><b>先焊高难与小封装：</b>正面锡膏回流焊 <b>U1 (QFN-32)</b>、<b>Y1 晶振</b>及 <b>0201 三件套 (L1, C2, C3)</b>，检查无连锡与立碑。</span></li>
                <li><span class="step-num">2</span><span><b>批量贴放 0402 与小 IC：</b>按上表同规格成批焊完 <b>U2, D4, D5, D3, D7</b> 及全部 0402 阻容感（注意 <b>D5</b> 阴极朝下、<b>D7</b> 红灯阴极朝左）。</span></li>
                <li><span class="step-num">3</span><span><b>后焊热敏与大件：</b>最后低温回流或烙铁手焊 <b>D2 (WS2812B)</b>、<b>AE1 陶瓷天线</b>、<b>SW1/SW2 按键</b>与 <b>J1 USB-C</b>。</span></li>
                <li><span class="step-num">4</span><span><b>上电前快检再焊排针：</b>洗板后用万用表测 <b>+5V / +3V3 对 GND 无短路</b>，确认正常后再焊背面 <b>J2 / J3</b>。</span></li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
</body>
</html>
"""


def main() -> None:
    front, back = parse_pcb_and_bom()
    print(f"Loaded & verified {len(front)} front + {len(back)} back = {len(front)+len(back)} footprints against bom.csv.")

    top_b64, top_bounds = mask_board_to_b64(IMG_TOP)
    bot_b64, _ = mask_board_to_b64(IMG_BOT)

    board_svg = build_board_svg(front, top_b64, top_bounds)
    html_doc = build_html(board_svg, bot_b64)

    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html_doc)
        html_path = tf.name

    try:
        chrome_bin = (
            shutil.which("google-chrome")
            or shutil.which("chrome")
            or r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        )
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--hide-scrollbars",
            "--force-device-scale-factor=2",
            f"--window-size={VIEW_W},{VIEW_H}",
            f"--screenshot={OUT_PNG}",
            Path(html_path).resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            print(res.stderr, file=sys.stderr)
            raise SystemExit(f"Chrome screenshot failed with exit code {res.returncode}")
    finally:
        if os.path.exists(html_path):
            os.unlink(html_path)

    im = Image.open(OUT_PNG)
    print(f"Rendered {OUT_PNG} -> {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
