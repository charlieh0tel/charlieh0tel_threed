#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "ezdxf>=1.0",
# ]
# ///
"""Two-BNC bulkhead plate for SendCutSend. Units: mm. Origin: plate lower-left."""
import math, sys
import ezdxf

# --- parameters ---
END_MARGIN = 2.0      # hole edge to plate edge, all sides
CORNER_R = 2.0
PITCH = 17.0          # BNC center-to-center
HOLE_D = 9.7          # 3/8-32 UNEF clearance
D_FLAT = 8.9          # single D: flat to opposite arc
DD_FLATS = 8.9        # double D: across flats
PLATE_W = PITCH + HOLE_D + 2 * END_MARGIN
PLATE_H = HOLE_D + 2 * END_MARGIN
FLAT_DIR = 0.0        # degrees; 0 = flats parallel to short edge, facing +X


def d_hole(msp, cx, cy, r, flats):
    """flats: list of (angle_deg, distance from center). Closed polyline w/ bulges."""
    # Build boundary: arcs between flat chords.
    segs = []
    for ang, dist in flats:
        half = math.degrees(math.acos(dist / r))
        segs.append((ang - half, ang + half))  # angular span removed by flat
    segs.sort()
    pts = []
    n = len(segs)
    for i in range(n):
        a0, a1 = segs[i]
        b0 = segs[(i + 1) % n][0] + (360 if i == n - 1 else 0)
        # flat chord from a0 to a1, then arc from a1 to b0
        sweep = b0 - a1
        p_a0 = (cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0)))
        p_a1 = (cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)))
        pts.append((*p_a0, 0.0))                               # chord: straight
        pts.append((*p_a1, math.tan(math.radians(sweep) / 4)))  # arc: CCW bulge
    msp.add_lwpolyline(pts, format="xyb", close=True)


def rounded_rect(msp, w, h, r):
    b = math.tan(math.radians(90) / 4)
    pts = [(r, 0, 0), (w - r, 0, b), (w, r, 0), (w, h - r, b),
           (w - r, h, 0), (r, h, b), (0, h - r, 0), (0, r, b)]
    msp.add_lwpolyline(pts, format="xyb", close=True)


def build(kind, path):
    doc = ezdxf.new("R2010", setup=False)
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    rounded_rect(msp, PLATE_W, PLATE_H, CORNER_R)
    r = HOLE_D / 2
    cy = PLATE_H / 2
    for cx in (PLATE_W / 2 - PITCH / 2, PLATE_W / 2 + PITCH / 2):
        if kind == "d":
            flats = [(FLAT_DIR, D_FLAT - r)]
        else:
            flats = [(FLAT_DIR, DD_FLATS / 2), (FLAT_DIR + 180, DD_FLATS / 2)]
        d_hole(msp, cx, cy, r, flats)
    doc.saveas(path)


if __name__ == "__main__":
    build("d", "bnc_plate_D.dxf")
    build("dd", "bnc_plate_DD.dxf")
