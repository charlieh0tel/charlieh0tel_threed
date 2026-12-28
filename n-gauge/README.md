# Type N pin-depth gauges

Parts for measuring 50 ohm N connector pin depth with a micrometer and a depth
micrometer.

- `uv run n_gauge.py`: checks worst-case clearances, then writes STEP files,
  PDF drawings, and a section view to `out/`.
- `uv run n_calc.py`: pin depth and pass/fail from raw readings.
- `dims.py`: all dimensions, tolerances, and limits, with sources.
- `ORDER.md`: PCBWay order notes.

## Female: `female_block`

1. L: block length, by micrometer.
2. Dp: rim to contact tip, block out.
3. Dc: rim to top of seated block, rod centered over the hole.

Lift the block out with an M2 screw in the center hole; remove the screw before
measuring.

**Protrusion = Dc + L - Dp**

    uv run n_calc.py female --dc .0560 --l .3001 --dp .1560

## Male: `male_bushing` + `male_plunger`

The coupling nut floats, so it can't be the datum.  The bushing sits on the
end of the outer-conductor sleeve; the plunger goes over the pin and lands on
its shoulder.  Pull the nut back.

Look for a compensating ring around the pin, against the shoulder
(MIL-STD-348 fig. 304-1, optional).  If it covers the shoulder, the plunger
lands on the ring and the reading is invalid; don't gauge that connector.

1. B: bushing length.  P: plunger length.  Both by micrometer.
2. D: bushing top to plunger top.

**Shoulder recession = D + P - B**

    uv run n_calc.py male --d .1400 --p .5702 .5701 --b .5000 .5001

## Measuring the lengths

Read each length at four points around the part and enter all four; the
calculator averages them.

- Block: a 0.250 anvil fits inside the 0.280 pocket.  Hold the top flat
  on one anvil and catch the seating rim off center with the other.
- Bushing: the end faces overlap only between 0.312 and 0.500 diameter.

## Limits

MIL-STD-348B w/Change 4, inches:

| | Standard (304, default) | Test connector (`--limits 402`) |
|---|---|---|
| Female protrusion | 0.187-0.207 | 0.204-0.207 |
| Male recession | 0.210-0.230 | 0.208-0.211 |

## Error budget

`uv run n_calc.py budget`.  Inches, +/-:

| Source | Each | Female | Male |
|---|---|---|---|
| Depth mic reading | 0.0002 | 2 | 1 |
| Micrometer reading | 0.0001 | 1 | 2 |
| Parallelism, lengths averaged | 0.0001 | 1 | 2 |
| Seating | 0.0002 | 1 | 2 |
| Rod on tilted face | 0.0003 / 0.0004 | 1 | 1 |
| **Worst case** | | **0.0011** | **0.0014** |

With a single length reading, parallelism counts at its full 0.0012 and the
worst case is 0.0022 female, 0.0036 male.  The seating and averaged-parallelism
figures are assumptions.  Contact movement under the rod is not included.

Depth mic zero error cancels in the female measurement but not the male; zero
it on a flat before measuring a male.

## Depth micrometer

0-1 in range, 0.0001 in resolution, +/-0.0002 in or better.  Flat rod tip,
0.125-0.160 diameter, to bridge the block's center hole.  Base at least 0.63
wide.

## Drawing requirements

- 303 stainless, as turned, no plating or blasting.
- End faces parallel and square to the axis within 0.0012 in (0.03 mm),
  Ra 32 uin max.
- Block: OD 0.314 +0/-0.002, pocket 0.280 +/-0.002.  Outer seating edge
  chamfer 0.005-0.008 x 45 deg; inner edge 0.002 max break.
- Bushing: hole 0.122 +0.002/-0.  Bottom face flat to the hole edge.
- Plunger: stem 0.118 +0/-0.001, pocket 0.070 +0.002/-0 with 0.004-0.007 x
  45 deg chamfer at the mouth, tip outer edge 0.002 max break.
- Lengths +/-0.005: they are measured, not relied on.
- Block extraction hole: M2x0.4 through on axis, 0.085-0.095 x 90 deg
  countersink on top, deburred on the pocket side.

## To do

- [ ] Try on real connectors.  Fig. 304 gives no shoulder corner radius,
      outer-conductor ID, or male shoulder OD; those come from fig. 402.
- [ ] Buy a depth mic; confirm rod diameter and tip.
- [ ] Check the micrometer's anvil diameter and accuracy.
- [ ] 75 ohm needs a different plunger.
