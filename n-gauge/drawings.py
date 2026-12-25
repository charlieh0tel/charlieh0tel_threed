"""One-page PDF drawings.  Sections are cut from the written STEP files; every
dimension is checked against that geometry before it is drawn."""
import cadquery as cq
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, PathPatch, Polygon, Rectangle
from matplotlib.path import Path as MPath

from dims import *

TITLE = {"female_block": "Type N female pin-depth block",
         "male_bushing": "Type N male pin-depth bushing",
         "male_plunger": "Type N male pin-depth plunger"}
plt.rcParams.update({"pdf.fonttype": 42, "font.size": 7.5,
                     "hatch.linewidth": 0.4})


def dim(v, tol, dia=False):
    """Inch text over bracketed mm text."""
    def t(k, n):
        p, m = (f"{x * k:.{n}f}" for x in tol)
        return f"\u00b1{p}" if p == m else "/".join(
            s + (x if float(x) else "0") for s, x in (("+", p), ("-", m)))
    d = "\u2300" if dia else ""
    return f"{d}{v:.3f} {t(1, 3)}\n[{d}{v * IN:.3f} {t(IN, 3)}]"


def span(r):
    return (f"{r[0]:.3f}-{r[1]:.3f} x 45\u00b0\n"
            f"[{r[0] * IN:.3f}-{r[1] * IN:.3f}]")


def section_loops(step):
    """Closed (x, z) loops, in inches, of the y = 0 section."""
    s = cq.importers.importStep(str(step))
    half = s.cut(cq.Workplane("XY").box(100, 100, 100).translate((0, -50, 0)))
    loops = []
    for f in half.faces("<Y").vals():
        for w in [f.outerWire()] + f.innerWires():
            segs = [tuple((round(p.x / IN, 6), round(p.z / IN, 6))
                          for p in (e.startPoint(), e.endPoint()))
                    for e in w.Edges()]
            pts = list(segs.pop(0))
            while segs:
                i, nxt = next((i, b if a == pts[-1] else a)
                              for i, (a, b) in enumerate(segs)
                              if pts[-1] in (a, b))
                segs.pop(i)
                pts.append(nxt)
            assert pts[0] == pts[-1]
            loops.append(pts)
    return loops


class Sheet:
    def __init__(self, name, step, scale, ox, oy):
        self.scale, self.ox, self.oy = scale, ox, oy
        self.fig = plt.figure(figsize=(11, 8.5))
        self.ax = ax = self.fig.add_axes((0, 0, 1, 1))
        ax.set(xlim=(0, 11), ylim=(0, 8.5))
        ax.axis("off")
        ax.add_patch(Rectangle((.3, .3), 10.4, 7.9, fill=False, lw=1))
        loops = section_loops(step)
        self.xs = {x for lp in loops for x, _ in lp}
        self.zs = {z for lp in loops for _, z in lp}
        verts, codes = [], []
        for lp in loops:
            verts += [self.p(*q) for q in lp]
            codes += ([MPath.MOVETO] + [MPath.LINETO] * (len(lp) - 2)
                      + [MPath.CLOSEPOLY])
        ax.add_patch(PathPatch(MPath(verts, codes), fc="white", ec="black",
                               lw=1.1, hatch="////"))
        top = max(self.zs)
        a, b = self.p(0, -.03), self.p(0, top + .03)
        ax.plot(*zip(a, b), "k", lw=.5, ls=(0, (12, 3, 2, 3)))
        # title block
        ax.add_patch(Rectangle((6.9, .3), 3.8, 1.25, fill=False, lw=1))
        ax.text(7.0, 1.28, TITLE[name], size=11, weight="bold")
        ax.text(7.0, 1.02, f"{name}.step   Section scale {scale}:1   Qty 1")
        ax.text(7.0, .80, "Material: 303 stainless steel, as turned")
        ax.text(7.0, .58, "Inches [mm].  Do not scale.  Sheet 1 of 1")
        ax.text(7.0, .38, "GD&T per ASME Y14.5")

    def p(self, x, z):
        return self.ox + x * self.scale, self.oy + z * self.scale

    def known(self, v, vals):
        assert min(abs(v - q) for q in vals) < 2e-5, f"{v} not in STEP"

    def q(self, px, py):
        """Page position to part coordinates."""
        return (px - self.ox) / self.scale, (py - self.oy) / self.scale

    def text(self, x, y, s, **k):
        k = {"ha": "center", "va": "center", **k}
        self.ax.text(x, y, s, bbox=dict(fc="white", ec="none", pad=1.2), **k)

    def arrow(self, a, b, style="<|-|>"):
        self.ax.annotate("", a, b, arrowprops=dict(
            arrowstyle=style, lw=.6, shrinkA=0, shrinkB=0, fc="black",
            mutation_scale=7))

    def ext(self, a, b):
        self.ax.plot(*zip(a, b), "k", lw=.4)

    def hdim(self, x1, x2, z, y, s, basic=False, tx=None):
        """Horizontal dimension at page height y, from features at z."""
        if not basic:
            self.known(x1, self.xs), self.known(x2, self.xs)
        sg = 1 if y > self.p(0, z)[1] else -1
        for x in (x1, x2):
            px, pz = self.p(x, z)
            self.ext((px, pz + sg * .05), (px, y + sg * .06))
        self.arrow((self.p(x1, 0)[0], y), (self.p(x2, 0)[0], y))
        mid = (self.p(x1, 0)[0] + self.p(x2, 0)[0]) / 2
        if tx:      # text outside, on an extended dimension line
            self.ext((self.p(x2, 0)[0], y), (tx, y))
            self.text(tx, y, s, ha="left")
        elif basic:
            self.ax.text(mid, y + .3, s, ha="center", va="center", bbox=dict(
                fc="white", ec="black", lw=.8, pad=2))
        else:
            self.text(mid, y, s)

    def vdim(self, z1, z2, x, px, s):
        """Vertical dimension at page position px, from features at x."""
        self.known(z1, self.zs), self.known(z2, self.zs)
        x1, x2 = x if isinstance(x, tuple) else (x, x)
        for xx, z in ((x1, z1), (x2, z2)):
            fx, py = self.p(xx, z)
            sg = 1 if px > fx else -1
            self.ext((fx + sg * .05, py), (px + sg * .06, py))
        self.arrow((px, self.p(0, z1)[1]), (px, self.p(0, z2)[1]))
        self.text(px, (self.p(0, z1)[1] + self.p(0, z2)[1]) / 2, s)

    def leader(self, x, z, tx, ty, s, ha="left"):
        self.arrow(self.p(x, z), (tx, ty), "-|>")
        self.text(tx + (.05 if ha == "left" else -.05), ty, s, ha=ha)

    def datum(self, x, z, letter, side):
        """Datum flag on a horizontal (side 'z-') or vertical ('x+') face."""
        px, py = self.p(x, z)
        dx, dy = {"z-": (0, -1), "x+": (1, 0), "x-": (-1, 0)}[side]
        t = .07
        self.ax.add_patch(Polygon(
            [(px + dy * t, py + dx * t), (px - dy * t, py - dx * t),
             (px + dx * .12, py + dy * .12)], fc="black"))
        cx, cy = px + dx * .36, py + dy * .36
        self.ext((px, py), (cx, cy))
        self.ax.add_patch(Rectangle((cx - .1, cy - .1), .2, .2, fc="white",
                                    ec="black", lw=.8, zorder=3))
        self.ax.text(cx, cy, letter, ha="center", va="center", zorder=4)

    def fcf(self, x, z, tx, ty, sym, tol, *datums, ha="left",
            lead=True):
        """Feature control frame at page (tx, ty), leader to (x, z)."""
        cells = [(sym, .26), (tol, 1.12)] + [(d, .2) for d in datums]
        w = sum(c[1] for c in cells)
        if lead:
            self.arrow(self.p(x, z), (tx, ty), "-|>")
        cx = tx if ha == "left" else tx - w
        for s, cw in cells:
            self.ax.add_patch(Rectangle((cx, ty - .11), cw, .22, fc="white",
                                        ec="black", lw=.8, zorder=3))
            if s == "par":
                for o in (.08, .14):
                    self.ax.plot([cx + o, cx + o + .05], [ty - .07, ty + .07],
                                 "k", lw=.9, zorder=4)
            elif s == "perp":
                m = cx + cw / 2
                self.ax.plot([m, m], [ty - .06, ty + .07], "k", lw=.9,
                             zorder=4)
                self.ax.plot([m - .08, m + .08], [ty - .06] * 2, "k", lw=.9,
                             zorder=4)
            elif s == "pos":
                m = cx + cw / 2
                self.ax.add_patch(Circle((m, ty), .045, fill=False, lw=.9,
                                         zorder=4))
                self.ax.plot([m - .08, m + .08], [ty, ty], "k", lw=.7,
                             zorder=4)
                self.ax.plot([m, m], [ty - .08, ty + .08], "k", lw=.7,
                             zorder=4)
            else:
                self.ax.text(cx + cw / 2, ty, s, ha="center", va="center",
                             zorder=4)
            cx += cw

    def notes(self, *extra):
        lines = [
            "Lengths are measured after manufacture.  Parallelism,",
            "squareness, and seating-edge condition govern.",
            "No plating, blasting, tumbling, or polishing.",
            f"Unmarked edges: break {EDGE_BREAK_MAX:.3f} "
            f"[{EDGE_BREAK_MAX * IN:.2f}] max, no burrs.",
            *extra]
        self.ax.text(6.9, 4.55, "NOTES", weight="bold")
        self.ax.text(6.9, 4.42, "\n".join(lines), va="top", linespacing=1.5)

    def save(self, path):
        self.fig.savefig(path, metadata={"CreationDate": None})
        plt.close(self.fig)


PAR = f"{PARALLEL:.4f} [{PARALLEL * IN:.3f}]"
SQ = f"{SQUARE:.3f} [{SQUARE * IN:.3f}]"


def female_block(s):
    r, q, c = F_OD / 2, F_POCKET_DIA / 2, sum(F_CHAMFER) / 2
    d = F_TAP_DRILL_MM / IN / 2
    s.ax.plot(*zip(s.p(-q, 0), s.p(q, 0)), "k", lw=.8)
    for z in (F_POCKET_DEEP, F_LEN):
        s.ax.plot(*zip(s.p(F_TAP_OFFSET - d, z), s.p(F_TAP_OFFSET + d, z)),
                  "k", lw=.8)
    s.hdim(-q, q, 0, 2.55, dim(F_POCKET_DIA, T_F_POCKET, True))
    s.hdim(-r, r, c, 2.05, dim(F_OD, T_F_OD, True))
    s.vdim(0, F_POCKET_DEEP, (-q, -q), 1.75, dim(F_POCKET_DEEP, T_LEN))
    s.vdim(0, F_LEN, (r - c, r), 5.75, dim(F_LEN, T_LEN))
    s.known(F_TAP_OFFSET - d, s.xs), s.known(F_TAP_OFFSET + d, s.xs)
    s.hdim(0, F_TAP_OFFSET, F_LEN, 6.35,
           f"{F_TAP_OFFSET:.3f}\n[{F_TAP_OFFSET * IN:.3f}]", basic=True)
    s.leader(F_TAP_OFFSET + d, F_LEN, 4.95, 7.35,
             "M1.6x0.35-6H THRU\ntap drill \u23001.25 mm, deburr both ends")
    s.fcf(F_TAP_OFFSET + d, F_LEN, 5.0, 7.0, "pos",
          f"\u2300{TAP_POSITION:.3f} [{TAP_POSITION * IN:.2f}]", "A", "B",
          lead=False)
    s.fcf(-.11, F_LEN, 2.2, 6.75, "par", PAR, "A", ha="right")
    s.leader(-r + c / 2, c / 2, 1.75, 2.75, span(F_CHAMFER), ha="right")
    s.datum(s.q(5.45, 0)[0], 0, "A", "z-")
    s.datum(r, .24, "B", "x+")
    s.fcf((r - c + q) / 2, 0, 5.2, 2.55, "perp", SQ, "B")
    # top view
    cx, cy, k = 8.8, 6.2, 5
    s.ax.add_patch(Circle((cx, cy), r * k, fill=False, lw=1.1))
    s.ax.add_patch(Circle((cx, cy), q * k, fill=False, lw=.6, ls="--"))
    s.ax.add_patch(Circle((cx + F_TAP_OFFSET * k, cy), d * k, fill=False,
                          lw=1.1))
    for u, v in ((1, 0), (0, 1)):
        s.ax.plot([cx - u, cx + u], [cy - v, cy + v], "k", lw=.4,
                  ls=(0, (12, 3, 2, 3)))
    s.ax.text(cx, cy - 1.15, f"TOP VIEW {k}:1", ha="center")
    s.notes("Pocket: flat bottom, corner radius 0.015 [0.38] max.",
            "Seating face A: outer edge chamfer as dimensioned;",
            f"inner edge break {EDGE_BREAK_MAX:.3f} max.",
            "Extraction thread must not raise metal on the top face.")


def male_bushing(s):
    r, h, cb = B_OD / 2, B_HOLE / 2, B_CBORE_DIA / 2
    fl, web = B_FLANGE_OD / 2, B_LEN - B_CBORE_DEEP
    for a, z in ((h, 0), (h, web), (cb, B_LEN)):
        s.ax.plot(*zip(s.p(-a, z), s.p(a, z)), "k", lw=.8)
    s.hdim(-h, h, 0, 2.15, dim(B_HOLE, T_B_HOLE, True), tx=4.75)
    s.hdim(-r, r, 0, 1.4, dim(B_OD, T_GEN, True))
    s.hdim(-cb, cb, B_LEN, 6.15, dim(B_CBORE_DIA, T_GEN, True))
    s.hdim(-fl, fl, B_LEN, 6.65, dim(B_FLANGE_OD, T_GEN, True))
    s.vdim(0, B_LEN, (r, fl), 6.25, dim(B_LEN, T_LEN))
    s.vdim(B_LEN - B_FLANGE_T, B_LEN, -fl, 1.0, dim(B_FLANGE_T, T_LEN))
    s.vdim(web, B_LEN, cb, s.p(.035, 0)[0], dim(B_CBORE_DEEP, T_LEN))
    s.fcf(s.q(5.9, 0)[0], B_LEN, 6.3, 5.95, "par", PAR, "A")
    s.datum(-.2, 0, "A", "z-")
    s.fcf(.2, 0, 4.9, 2.75, "perp", SQ, "B")
    s.datum(*s.q(3.6, 2.15), "B", "z-")
    s.notes(f"Hole edge at face A: break {EDGE_BREAK_MAX:.3f} max;",
            "face A flat to the hole edge.",
            "Counterbore corner radius 0.010 [0.25] max.")


def male_plunger(s):
    r, q, h = P_STEM_DIA / 2, P_POCKET_DIA / 2, P_HEAD_DIA / 2
    c = sum(P_CHAMFER) / 2
    s.ax.plot(*zip(s.p(-q - c, 0), s.p(q + c, 0)), "k", lw=.8)
    s.ax.plot(*zip(s.p(-q, c), s.p(q, c)), "k", lw=.6)
    s.hdim(-q, q, c, 1.5, dim(P_POCKET_DIA, T_P_POCKET, True), tx=4.5)
    s.hdim(-r, r, 0, 1.0, dim(P_STEM_DIA, T_P_STEM, True), tx=4.5)
    s.hdim(-h, h, P_LEN, 7.25, dim(P_HEAD_DIA, T_GEN, True))
    s.vdim(0, P_LEN, (r, h), 5.9, dim(P_LEN, T_LEN))
    s.vdim(0, P_STEM_LEN, (r, r), 4.75, dim(P_STEM_LEN, T_LEN))
    s.vdim(0, P_POCKET_DEEP, (-r, -q), 2.55, dim(P_POCKET_DEEP, T_LEN))
    s.leader(q + c / 2, c / 2, 4.5, 1.95, span(P_CHAMFER))
    s.fcf(-.1, P_LEN, 2.4, 7.6, "par", PAR, "A", ha="right")
    s.datum(s.q(5.75, 0)[0], 0, "A", "z-")
    s.datum(-r, .40, "B", "x-")
    s.fcf(-(r + q + c) / 2, 0, 2.6, 1.8, "perp", SQ, "B", ha="right")
    s.notes(f"Tip outer edge: break {EDGE_BREAK_MAX:.3f} max.",
            "Pocket: drill point permitted beyond the dimensioned depth.",
            "Under-head corner radius 0.010 [0.25] max.")


LAYOUT = {"female_block": (female_block, 8, 3.8, 3.4),
          "male_bushing": (male_bushing, 4, 3.6, 3.5),
          "male_plunger": (male_plunger, 8, 3.7, 2.3)}


def draw(name, step, path):
    fn, scale, ox, oy = LAYOUT[name]
    s = Sheet(name, step, scale, ox, oy)
    fn(s)
    s.save(path)
