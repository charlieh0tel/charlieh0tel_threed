#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10,<3.13"
# dependencies = ["cadquery", "matplotlib"]
# ///
"""Type N pin-depth gauge parts.  Dimensions in inches; STEP output in mm.
Writes STEP files, PDF drawings, and a section view to out/.

uv run n_gauge.py
"""
from pathlib import Path
import cadquery as cq
import drawings

from dims import *


def cyl(d, h, z=0.0):
    return (cq.Workplane("XY").circle(d * IN / 2)
            .extrude(h * IN).translate((0, 0, z * IN)))


def female_block():
    r = sum(F_CSK_DIA) / 4
    d = r - F_TAP_DRILL_MM / IN / 2
    return (cyl(F_OD, F_LEN)
            .faces("<Z").edges().chamfer(sum(F_CHAMFER) / 2 * IN)
            .cut(cyl(F_POCKET_DIA, F_POCKET_DEEP))
            .cut(cyl(F_TAP_DRILL_MM / IN, F_LEN))
            .cut(cq.Workplane(cq.Solid.makeCone(
                (r - d) * IN, r * IN, d * IN,
                pnt=cq.Vector(0, 0, (F_LEN - d) * IN)))))


def male_bushing():
    return (cyl(B_OD, B_LEN)
            .union(cyl(B_FLANGE_OD, B_FLANGE_T, B_LEN - B_FLANGE_T))
            .cut(cyl(B_HOLE, B_LEN))
            .cut(cyl(B_CBORE_DIA, B_CBORE_DEEP, B_LEN - B_CBORE_DEEP)))


def male_plunger():
    c = sum(P_CHAMFER) / 2
    return (cyl(P_STEM_DIA, P_STEM_LEN)
            .union(cyl(P_HEAD_DIA, P_HEAD_T, P_STEM_LEN))
            .cut(cyl(P_POCKET_DIA, P_POCKET_DEEP))
            .cut(cq.Workplane(cq.Solid.makeCone(
                (P_POCKET_DIA / 2 + c) * IN, P_POCKET_DIA / 2 * IN, c * IN))))


def lo(d, t):
    return d - t[1]


def hi(d, t):
    return d + t[0]


def check():
    """Print worst-case clearances; return the number of failures."""
    web = hi(B_LEN - B_CBORE_DEEP, (sum(T_LEN), 0))
    top = F_LEN - F_POCKET_DEEP - sum(T_LEN)
    csk = (F_CSK_DIA[1] - F_TAP_DRILL_MM / IN) / 2
    # (description, clearance, required)
    rows = [
        ("F: block OD in bore", JACK_BORE[0] - hi(F_OD, T_F_OD), 0.001),
        ("F: block top below rim",
         JACK_RIM_TO_SHOULDER[0] - hi(F_LEN, T_LEN), MARGIN),
        ("F: pocket depth over contact",
         lo(F_POCKET_DEEP, T_LEN) - JACK_PROTRUSION[1], MARGIN),
        ("F: pocket dia over dielectric (outer conductor ID)",
         lo(F_POCKET_DIA, T_F_POCKET) - OUTER_ID[1], 0),
        ("F: seating width",
         (lo(F_OD, T_F_OD) - hi(F_POCKET_DIA, T_F_POCKET)) / 2 - F_CHAMFER[1],
         0.005),
        ("F: seating chamfer over corner radius",
         F_CHAMFER[0] - JACK_CORNER_R_MAX, 0),
        ("F: countersink over thread major dia",
         F_CSK_DIA[0] - F_TAP_MAJOR_MM / IN, 0),
        ("F: two threads below countersink",
         top - csk - 2 * F_TAP_PITCH_MM / IN, 0),
        ("M: pocket chamfer over pin fillet",
         P_CHAMFER[0] - PIN_FILLET_R_MAX, 0),
        ("M: plunger landing width",
         (lo(P_STEM_DIA, T_P_STEM) - hi(P_POCKET_DIA, T_P_POCKET)) / 2
         - P_CHAMFER[1] - EDGE_BREAK_MAX, 0.010),
        ("M: pocket dia over pin",
         lo(P_POCKET_DIA, T_P_POCKET) - PIN_DIA_MAX, 0.001),
        ("M: pocket depth over pin", lo(P_POCKET_DEEP, T_LEN)
         - (RECESSION[1] - PIN_TIP_RECESS_MIN), MARGIN),
        ("M: stem inside shoulder OD",
         PLUG_SHOULDER_OD_MIN - hi(P_STEM_DIA, T_P_STEM), 0),
        ("M: stem in bushing hole",
         lo(B_HOLE, T_B_HOLE) - hi(P_STEM_DIA, T_P_STEM), 0.001),
        ("M: head in counterbore",
         lo(B_CBORE_DIA, T_GEN) - hi(P_HEAD_DIA, T_GEN), 0.001),
        ("M: head above counterbore floor",
         lo(P_STEM_LEN, T_LEN) - RECESSION[1] - web, MARGIN),
        ("M: head below bushing top",
         lo(B_LEN, T_LEN) - (hi(P_LEN, T_LEN) - RECESSION[0]), MARGIN),
        ("M: bushing OD covers sleeve", lo(B_OD, T_GEN) - SLEEVE_OD_MAX, 0),
        ("M: sleeve ID over bushing hole",
         OUTER_ID[0] - hi(B_HOLE, T_B_HOLE), 0),
        ("M: bushing OD in nut thread",
         NUT_MINOR_DIA - hi(B_OD, T_GEN), 0.010),
        ("M: flange above nut, nut forward",
         lo(B_LEN, T_LEN) - hi(B_FLANGE_T, T_LEN) - NUT_PAST_SLEEVE[1],
         MARGIN),
        ("Rod in bushing counterbore",
         lo(B_CBORE_DIA, T_GEN) - DM_ROD_DIA[1], 0.010),
        ("Rod in female bore", JACK_BORE[0] - DM_ROD_DIA[1], 0.010),
        ("Rod spans contact bore",
         DM_ROD_DIA[0] - JACK_CONTACT_BORE_MAX, 0.010),
        ("Rod land around countersink, centered",
         (DM_ROD_DIA[0] - F_CSK_DIA[1]) / 2, 0.010),
        ("Base spans female rim", DM_BASE_WIDTH_MIN - JACK_THREAD_OD_MAX, 0),
    ]
    bad = 0
    for name, got, need in rows:
        ok = got >= need - 1e-9
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: "
              f"{got:+.4f} (need {need:.4f})")
    return bad


def section(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Rectangle

    def ring(ax, od, id_, z, h, c):
        for s in (-1, 1):
            x0, x1 = sorted((s * id_ / 2, s * od / 2))
            ax.add_patch(Rectangle((x0, z), x1 - x0, h, fc=c, ec="none"))
    conn, blk, plg = "#b9bec6", "#2f6fb0", "#d9822b"
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5.6))
    ring(a, .620, .318, 0, .358, conn); ring(a, .620, .276, -.12, .12, conn)
    ring(a, CONTACT_DIA, .066, 0, .207, "#c9a227")
    ring(a, CONTACT_DIA, 0, -.12, .12, "#c9a227")
    ring(a, F_OD, F_POCKET_DIA, 0, F_POCKET_DEEP, blk)
    ring(a, F_OD, 0, F_POCKET_DEEP, F_LEN - F_POCKET_DEEP, blk)
    a.set_title("Female: block below the rim (tapped hole not shown)")
    r = .210
    ring(b, .315, .276, -.42, .42, conn)
    ring(b, .75, .60, -.42, .45, "#d9dce1")
    ring(b, CONTACT_DIA, 0, -.42, .42 - r, "#c9a227")
    ring(b, .065, 0, -r, .205, "#c9a227")
    w = B_LEN - B_CBORE_DEEP
    ring(b, B_OD, B_HOLE, 0, w, blk)
    ring(b, B_OD, B_CBORE_DIA, w, B_CBORE_DEEP, blk)
    ring(b, B_FLANGE_OD, B_OD, B_LEN - B_FLANGE_T, B_FLANGE_T, blk)
    ring(b, P_STEM_DIA, P_POCKET_DIA, -r, P_POCKET_DEEP, plg)
    ring(b, P_STEM_DIA, 0, P_POCKET_DEEP - r, P_STEM_LEN - P_POCKET_DEEP, plg)
    ring(b, P_HEAD_DIA, 0, P_STEM_LEN - r, P_HEAD_T, plg)
    b.set_title("Male: bushing (blue) + plunger (orange)")
    for ax, lim in ((a, (-.45, .45, -.15, .45)), (b, (-.6, .6, -.45, .56))):
        ax.axis(lim); ax.set_aspect("equal"); ax.set_xlabel("inches")
        ax.axhline(0, color="#c0392b", lw=.8, ls="--")
        ax.text(lim[0] + .01, .008, "mating plane", color="#c0392b", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=130)


if __name__ == "__main__":
    if check():
        raise SystemExit("clearance check failed; nothing written")
    out = Path("out"); out.mkdir(exist_ok=True)
    for f in (female_block, male_bushing, male_plunger):
        s = f(); v = s.val()
        assert v.isValid() and len(s.solids().vals()) == 1
        bb = v.BoundingBox()
        step = out / f"{f.__name__}.step"
        cq.exporters.export(s, str(step))
        drawings.draw(f.__name__, step, out / f"{f.__name__}.pdf")
        print(f"{f.__name__}: dia {bb.xlen/IN:.4f}  "
              f"length {bb.zlen/IN:.4f} in")
    section(out / "section.png")
