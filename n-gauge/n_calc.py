#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Type N pin depth from raw gauge readings, in inches.

  uv run n_calc.py female --dc .0560 --l .3001 --dp .1560
  uv run n_calc.py male --d .1400 --p .5702 .5701 --b .5000 .5001
  uv run n_calc.py budget

Repeated readings are averaged.  Exit status: 0 pass, 1 fail, 2 bad input.
"""
import argparse
from math import sqrt
from statistics import mean

from dims import *

LIMITS = {
    ("female", "304"): (JACK_PROTRUSION, "MIL-STD-348B fig. 304-2 D"),
    ("male", "304"): (PLUG_RECESSION, "MIL-STD-348B fig. 304-1 D"),
    ("female", "402"): (TEST_PROTRUSION, "MIL-STD-348B fig. 402-2 L"),
    ("male", "402"): (TEST_RECESSION, "MIL-STD-348B fig. 402-1 F"),
}


def budget(kind, averaged=True):
    """[(source, count, each)] for one measurement."""
    wedge = E_WEDGE_AVG if averaged else PARALLEL
    n = {"female": (2, 1, 1, 1), "male": (1, 2, 2, 2)}[kind]
    names = ("depth mic reading", "micrometer reading", "parallelism",
             "seating")
    return [*zip(names, n, (E_DEPTH, E_MIC, wedge, E_SEAT)),
            ("rod on tilted face", 1, E_TILT[kind])]


def totals(rows):
    return (sum(n * e for _, n, e in rows),
            sqrt(sum(n * e * e for _, n, e in rows)))


def show_budget():
    for kind in ("female", "male"):
        for avg in (False, True):
            rows = budget(kind, avg)
            worst, rss = totals(rows)
            print(f"{kind}, lengths {'averaged' if avg else 'single reading'}")
            for name, n, e in rows:
                print(f"  {name:20} {n} x {e:.4f}")
            ok = "meets" if worst <= TARGET + 1e-9 else "exceeds"
            print(f"  worst case {worst:.4f} ({ok} {TARGET:.3f}), "
                  f"RSS {rss:.4f}")


def report(kind, cls, value):
    (low, high), src = LIMITS[kind, cls]
    name = "protrusion" if kind == "female" else "recession"
    ok = low - 1e-7 <= value <= high + 1e-7
    print(f"{name} {value:.4f} in [{value * IN:.3f} mm]")
    print(f"offset from {NOMINAL:.3f}: {value - NOMINAL:+.4f} in")
    print(f"limits {low:.3f}-{high:.3f} ({src}): {'PASS' if ok else 'FAIL'}")
    worst = totals(budget(kind))[0]
    if min(abs(value - low), abs(value - high)) < worst:
        print(f"within measurement error (+/-{worst:.4f}) of a limit")
    return ok


def main():
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="kind", required=True)
    readings = {
        "female": (("dc", "rim to top of seated block"),
                   ("l", "block length"), ("dp", "rim to contact tip")),
        "male": (("d", "bushing top to plunger top"),
                 ("p", "plunger length"), ("b", "bushing length"))}
    for kind, args in readings.items():
        sp = sub.add_parser(kind)
        for flag, text in args:
            sp.add_argument(f"--{flag}", type=float, nargs="+", required=True,
                            metavar="IN", help=text)
        sp.add_argument("--limits", choices=("304", "402"), default="304",
                        help="304 standard (default), 402 test connector")
    sub.add_parser("budget", help="print the error budget")
    a = ap.parse_args()
    if a.kind == "budget":
        return show_budget()
    lengths = ({"l": F_LEN} if a.kind == "female"
               else {"p": P_LEN, "b": B_LEN})
    for k, nom in lengths.items():
        for x in getattr(a, k):
            if abs(x - nom) > 2 * max(T_LEN):
                ap.error(f"--{k} {x} is not near the nominal {nom:.3f} in")
    if a.kind == "female":
        value = mean(a.dc) + mean(a.l) - mean(a.dp)
    else:
        value = mean(a.d) + mean(a.p) - mean(a.b)
    raise SystemExit(0 if report(a.kind, a.limits, value) else 1)


if __name__ == "__main__":
    main()
