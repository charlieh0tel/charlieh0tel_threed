# PCBWay order notes

CNC turning, 303 stainless.  Upload the STEP and attach the PDF for each part.

| Part | Files | Threads | Tightest tolerance |
|---|---|---|---|
| Block | `female_block.step`, `.pdf` | Yes | +/-0.025 mm |
| Bushing | `male_bushing.step`, `.pdf` | No | +/-0.025 mm |
| Plunger | `male_plunger.step`, `.pdf` | No | +/-0.0125 mm |

All parts:

| Field | Setting |
|---|---|
| Quantity, units | 1, mm |
| Material | Stainless steel 303 |
| Surface finish | Standard (As-Milled) |
| Tolerance | Tighter tolerances required, Custom |
| Inserts | No |
| Fillets | Yes |
| Surface roughness | 32 uin / 0.8 um |
| Part marking | None |
| Assembly | No |
| Appearance | Standard |
| Inspection | CMM with formal report |
| Product description | 901790 (Micrometer Bracket) |

The form overrides the drawing unless the comments say otherwise, and unmarked
edges default to C0.2.  Comments are limited to 600 characters.

Block comment:

```
PDF drawing overrides STEP and form for tolerances, finish, edges.
End faces: Ra 0.8 um max, parallel to datum A within 0.013 mm. Other surfaces 3.2 um OK.
Edges per drawing: 0.05 mm max break unless noted, NOT default C0.2.
M2x0.4-6H through on axis; no raised metal on top face.
OD 7.976 +0/-0.051 mm; do not center on nominal.
No tumbling, blasting, polishing. Quote CMM separately. Ask before any change.
```

Bushing comment:

```
PDF drawing overrides STEP and form for tolerances, finish, edges.
End faces: Ra 0.8 um max, parallel to datum A within 0.013 mm. Other surfaces 3.2 um OK.
Edges per drawing: 0.05 mm max break unless noted, NOT default C0.2.
Hole 3.099 +0.051/-0 mm; do not center on nominal.
No tumbling, blasting, polishing. Quote CMM separately. Ask before any change.
```

Plunger comment:

```
PDF drawing overrides STEP and form for tolerances, finish, edges.
End faces: Ra 0.8 um max, parallel to datum A within 0.013 mm. Other surfaces 3.2 um OK.
Edges per drawing: 0.05 mm max break unless noted, NOT default C0.2.
Stem 2.997 +0/-0.025 mm; do not center on nominal.
No tumbling, blasting, polishing. Quote CMM separately. Ask before any change.
```
