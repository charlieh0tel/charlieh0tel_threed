#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["ezdxf>=1.1", "matplotlib>=3.8"]
# ///
"""Two-BNC bulkhead anti-rotation plate (DXF, mm) for SendCutSend.

Examples:
  ./bnc_plate.py --thread 1/2-28                 # bnc_plate_1-2-28_D_p17_34.00x17.00mm.dxf
  ./bnc_plate.py --thread 3/8-32 --style dd --pitch 20
  ./bnc_plate.py --thread 1/2-28 --hole 13.0 --flat 12.0 -o test.dxf
  ./bnc_plate.py --drawing                       # also writes dimensioned .pdf
"""
from __future__ import annotations

import argparse
import math
import os
from dataclasses import dataclass
from typing import Final, Literal

from ezdxf import units
from ezdxf.filemanagement import new as dxf_new
from ezdxf.layouts.layout import Modelspace
from matplotlib.axes import Axes
from matplotlib.figure import Figure

Thread = Literal["3/8-32", "1/2-28"]
Style = Literal["d", "dd"]
BulgePoint = tuple[float, float, float]  # x, y, bulge
Flat = tuple[float, float]               # direction (deg), distance from center (mm)


@dataclass(frozen=True)
class Preset:
    hole: float   # clearance diameter
    flat: float   # single D: flat to opposite arc
    flats: float  # double D: across flats


# Panel cutouts from datasheets (hole dia / D flat-to-opposite-arc, mm):
#
# 3/8-32 UNEF:
#   Pasternack PE4624   9.7 / 8.9
#     https://www.pasternack.com/images/productpdf/PE4624.pdf
#   Coax Connectors 10-352-A3-33   9.7 / 8.9 min
#     https://coax-connectors.com/wp-content/uploads/2023/09/10-352-A3-33-REV-A00-1.pdf
#
# 1/2-28 UNEF:
#   Pasternack PE4638   12.78-12.91 hole; connector D flat 11.90
#     https://pasternack.com/images/ProductPDF/PE4638.pdf
#   Fairview FMCN1571   12.78-12.91 / 11.99-12.12  (connector D flat 11.90)
#     https://fairviewmicrowave.com/images/productPDF/FMCN1571.pdf
#   L-com BA1087        12.83 / 11.94  (NOAA mirror)
#     https://downloads.psl.noaa.gov/Projects/MOSAiC/documents/manuals/MOSAiC_HardDrive/GoogleDrive/MOSAiC%20_Costa_Owned_%20_retrieved_20190828/connectors/BA1087%20BNC%20Bulkhead.pdf
#   Radiall 5515-1501-000  12.83-12.93 / 11.96-12.07
#     https://www.mouser.com/datasheet/2/516/5515_1501_000-2498888.pdf
#
# 1/2-28 preset is opened up from the datasheet cutouts to clear a 12.70 thread
# and 11.90 flat at SendCutSend's +/-0.127 mm cut tolerance.
#
# Double-D across-flats values are unverified for both threads.
PRESETS: Final[dict[Thread, Preset]] = {
    "3/8-32": Preset(hole=9.7, flat=8.9, flats=8.9),
    "1/2-28": Preset(hole=13.0, flat=12.15, flats=12.15),
}


@dataclass(frozen=True)
class Config:
    thread: Thread
    style: Style
    pitch: float
    margin: float
    corner_r: float
    flat_dir: float
    hole: float | None
    flat: float | None
    thickness: float
    output: str | None
    drawing: bool


@dataclass(frozen=True)
class Plate:
    cfg: Config
    w: float
    h: float
    hole: float
    flat: float               # single D: flat to arc; double D: across flats
    centers: tuple[tuple[float, float], tuple[float, float]]
    outline: list[BulgePoint]
    holes: list[list[BulgePoint]]


def _polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = math.radians(deg)
    return cx + r * math.cos(rad), cy + r * math.sin(rad)


def d_hole(cx: float, cy: float, r: float, flats: list[Flat]) -> list[BulgePoint]:
    """Closed bulge polyline: circle of radius r with chord flats."""
    segs: list[tuple[float, float]] = sorted(
        (a - math.degrees(math.acos(d / r)), a + math.degrees(math.acos(d / r)))
        for a, d in flats
    )
    pts: list[BulgePoint] = []
    for i, (a0, a1) in enumerate(segs):
        b0 = segs[(i + 1) % len(segs)][0] + (360.0 if i == len(segs) - 1 else 0.0)
        pts.append((*_polar(cx, cy, r, a0), 0.0))                                  # chord
        pts.append((*_polar(cx, cy, r, a1), math.tan(math.radians(b0 - a1) / 4)))  # CCW arc
    return pts


def rounded_rect(w: float, h: float, r: float) -> list[BulgePoint]:
    b = math.tan(math.radians(90.0) / 4)
    return [(r, 0, 0), (w - r, 0, b), (w, r, 0), (w, h - r, b),
            (w - r, h, 0), (r, h, b), (0, h - r, 0), (0, r, b)]


def make_plate(c: Config) -> Plate:
    p = PRESETS[c.thread]
    hole = c.hole if c.hole is not None else p.hole
    r = hole / 2
    w = c.pitch + hole + 2 * c.margin
    h = hole + 2 * c.margin
    flats: list[Flat]
    if c.style == "d":
        flat = c.flat if c.flat is not None else p.flat
        flats = [(c.flat_dir, flat - r)]
    else:
        flat = c.flat if c.flat is not None else p.flats
        flats = [(c.flat_dir, flat / 2), (c.flat_dir + 180.0, flat / 2)]
    centers = ((w / 2 - c.pitch / 2, h / 2), (w / 2 + c.pitch / 2, h / 2))
    return Plate(c, w, h, hole, flat, centers, rounded_rect(w, h, c.corner_r),
                 [d_hole(cx, cy, r, flats) for cx, cy in centers])


def write_dxf(pl: Plate, path: str) -> None:
    doc = dxf_new("R2010", setup=False)
    doc.units = units.MM
    msp: Modelspace = doc.modelspace()
    for poly in [pl.outline, *pl.holes]:
        msp.add_lwpolyline(poly, format="xyb", close=True)
    doc.saveas(path)


# ---------------------------------------------------------------- drawing

def _bulge_to_xy(poly: list[BulgePoint], n: int = 48) -> tuple[list[float], list[float]]:
    xs: list[float] = []
    ys: list[float] = []
    for i, (x1, y1, b) in enumerate(poly):
        x2, y2, _ = poly[(i + 1) % len(poly)]
        xs.append(x1)
        ys.append(y1)
        if b == 0.0:
            continue
        theta = 4 * math.atan(b)
        dx, dy = x2 - x1, y2 - y1
        chord = math.hypot(dx, dy)
        rad = chord / (2 * math.sin(theta / 2))
        k = (chord / 2) / math.tan(theta / 2)          # midpoint to center
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        cx, cy = mx - dy / chord * k, my + dx / chord * k
        a0 = math.atan2(y1 - cy, x1 - cx)
        for j in range(1, n):
            a = a0 + theta * j / n
            xs.append(cx + rad * math.cos(a))
            ys.append(cy + rad * math.sin(a))
    xs.append(xs[0])
    ys.append(ys[0])
    return xs, ys


LW_PART: Final = 0.8
LW_DIM: Final = 0.35
FS: Final = 8.0


def _dim(ax: Axes, p1: tuple[float, float], p2: tuple[float, float],
         off: float, text: str) -> None:
    """Aligned dimension p1->p2, dimension line offset 'off' to the left of p1->p2."""
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    nx, ny = -dy / length, dx / length
    q1 = (p1[0] + nx * off, p1[1] + ny * off)
    q2 = (p2[0] + nx * off, p2[1] + ny * off)
    ext = 0.8 if off >= 0 else -0.8
    for p, q in ((p1, q1), (p2, q2)):
        ax.plot([p[0] + nx * 0.5 * math.copysign(1, off), q[0] + nx * ext],
                [p[1] + ny * 0.5 * math.copysign(1, off), q[1] + ny * ext],
                color="k", lw=LW_DIM)
    ax.annotate("", xy=q1, xytext=q2,
                arrowprops=dict(arrowstyle="<|-|>", lw=LW_DIM, color="k",
                                shrinkA=0, shrinkB=0, mutation_scale=7))
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90 or ang <= -90:
        ang -= 180
    ax.text((q1[0] + q2[0]) / 2 + nx * 0.9, (q1[1] + q2[1]) / 2 + ny * 0.9, text,
            rotation=ang, rotation_mode="anchor", ha="center",
            va="bottom" if off >= 0 else "top", fontsize=FS)


def _leader(ax: Axes, at: tuple[float, float], to: tuple[float, float], text: str) -> None:
    ax.annotate(text, xy=at, xytext=to, fontsize=FS,
                ha="left" if to[0] >= at[0] else "right", va="center",
                arrowprops=dict(arrowstyle="-|>", lw=LW_DIM, color="k",
                                shrinkA=2, shrinkB=0, mutation_scale=7))


def write_drawing(pl: Plate, path: str, dxf_name: str) -> None:
    c = pl.cfg
    w, h, r = pl.w, pl.h, pl.hole / 2
    (x1, cy), (x2, _) = pl.centers
    scale = 3.0
    page_w, page_h = 279.4, 215.9                    # US letter landscape, mm

    fig = Figure(figsize=(page_w / 25.4, page_h / 25.4))
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    ox, oy = w / 2 - page_w / scale / 2, h / 2 - page_h / scale / 2 - 4
    ax.set_xlim(ox, ox + page_w / scale)
    ax.set_ylim(oy, oy + page_h / scale)
    ax.set_aspect("equal")
    ax.axis("off")

    for poly in [pl.outline, *pl.holes]:
        xs, ys = _bulge_to_xy(poly)
        ax.plot(xs, ys, color="k", lw=LW_PART)
    for cx, _ in pl.centers:                         # center marks
        ax.plot([cx - r - 1, cx + r + 1], [cy, cy], color="k", lw=0.25, ls=(0, (6, 2, 1, 2)))
        ax.plot([cx, cx], [cy - r - 1, cy + r + 1], color="k", lw=0.25, ls=(0, (6, 2, 1, 2)))

    # overall and location dims
    _dim(ax, (w, 0), (0, 0), 11, f"{w:.2f}")                 # below, outer
    _dim(ax, (x1, 0), (0, 0), 5, f"{x1:.2f}")                # below, inner
    _dim(ax, (0, 0), (0, h), 5, f"{h:.2f}")                  # left
    _dim(ax, (w, cy), (w, 0), 5, f"{cy:.2f}")                # right
    _dim(ax, (x1, h), (x2, h), 11, f"{c.pitch:.2f}")         # above, outer

    # flat dimension on left hole, along the flat direction
    u = (math.cos(math.radians(c.flat_dir)), math.sin(math.radians(c.flat_dir)))
    if c.style == "d":
        pa = (x1 - r * u[0], cy - r * u[1])
        pb = (x1 + (pl.flat - r) * u[0], cy + (pl.flat - r) * u[1])
    else:
        pa = (x1 - pl.flat / 2 * u[0], cy - pl.flat / 2 * u[1])
        pb = (x1 + pl.flat / 2 * u[0], cy + pl.flat / 2 * u[1])
    _dim(ax, pa, pb, h - cy + 5, f"2X {pl.flat:.2f}")

    # hole diameter and corner radius
    ha = math.radians(c.flat_dir + 120)
    _leader(ax, (x2 + r * math.cos(ha), cy + r * math.sin(ha)), (w + 4, h + 9),
            f"2X ⌀{pl.hole:.2f}")
    cr = c.corner_r
    _leader(ax, (w - cr + cr * math.cos(math.radians(-45)), cr + cr * math.sin(math.radians(-45))),
            (w + 6, -6), f"R{cr:.2f} TYP")

    style = "SINGLE D" if c.style == "d" else "DOUBLE D"
    notes = [
        f"BNC BULKHEAD ANTI-ROTATION PLATE — {c.thread} UNEF, {style}",
        f"MATERIAL: {c.thickness:g} mm ({c.thickness / 25.4:.3f}\") SHEET   DXF: {os.path.basename(dxf_name)}",
        f"ALL DIMENSIONS mm.   SCALE {scale:g}:1 ON US LETTER.   "
        f"HOLE-HOLE WEB {c.pitch - pl.hole:.2f}",
    ]
    ax.text(ox + 8, oy + 8, "\n".join(notes), fontsize=FS, va="bottom", ha="left",
            family="monospace", linespacing=1.6)
    fig.savefig(path)


def build(c: Config) -> str:
    pl = make_plate(c)
    stem = c.output.removesuffix(".dxf") if c.output else \
        f"bnc_plate_{c.thread.replace('/', '-')}_{c.style.upper()}_p{c.pitch:g}" \
        f"_{pl.w:.2f}x{pl.h:.2f}mm"
    out = stem + ".dxf"
    write_dxf(pl, out)
    print(f"{out}: {pl.w:.2f} x {pl.h:.2f} mm, hole {pl.hole} mm, pitch {c.pitch} mm, "
          f"web {c.pitch - pl.hole:.2f} mm")
    if c.drawing:
        write_drawing(pl, stem + ".pdf", out)
        print(f"{stem}.pdf")
    return out


def parse_args(argv: list[str] | None = None) -> Config:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--thread", choices=list(PRESETS), default="1/2-28")
    ap.add_argument("--style", choices=["d", "dd"], default="d", help="single or double D")
    ap.add_argument("--pitch", type=float, default=17.0, help="center-to-center, mm")
    ap.add_argument("--margin", type=float, default=2.0, help="hole edge to plate edge, mm")
    ap.add_argument("--corner-r", type=float, default=2.0, help="plate corner radius, mm")
    ap.add_argument("--flat-dir", type=float, default=0.0,
                    help="flat direction, deg (0 = +X, parallel to short edge)")
    ap.add_argument("--hole", type=float, help="override hole diameter, mm")
    ap.add_argument("--flat", type=float, help="override D flat (or DD across-flats), mm")
    ap.add_argument("--thickness", type=float, default=1.0, help="for drawing notes, mm")
    ap.add_argument("--drawing", action="store_true", help="also write dimensioned PDF")
    ap.add_argument("-o", "--output", help="output path (.dxf); PDF uses same stem")
    ns = ap.parse_args(argv)
    return Config(
        thread=ns.thread, style=ns.style, pitch=ns.pitch, margin=ns.margin,
        corner_r=ns.corner_r, flat_dir=ns.flat_dir, hole=ns.hole, flat=ns.flat,
        thickness=ns.thickness, output=ns.output, drawing=ns.drawing,
    )


def main() -> None:
    build(parse_args())


if __name__ == "__main__":
    main()
