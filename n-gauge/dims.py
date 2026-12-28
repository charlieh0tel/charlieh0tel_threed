"""Type N gauge constants.  Inches unless the name says otherwise."""

IN = 25.4

# --- Interface: MIL-STD-348B w/Change 4, (min, max), None = not given ---
# Fig. 304-2, socket contact
JACK_BORE = (0.316, 0.320)            # B, at the shoulder
JACK_RIM_TO_SHOULDER = (0.356, 0.362) # C
JACK_PROTRUSION = (0.187, 0.207)      # D
JACK_THREAD_OD_MAX = 0.627            # E
# Fig. 304-1, pin contact
SLEEVE_OD_MAX = 0.330                 # B
PLUG_RECESSION = (0.210, 0.230)       # D
PIN_TIP_RECESS_MIN = 0.003            # K
PIN_DIA_MAX = 0.066                   # L
NUT_PAST_SLEEVE = (0.016, 0.060)      # note 2, nut back / nut forward
# Fig. 402-1 and 402-2, test connectors; 304 does not give these
OUTER_ID = (0.2753, 0.2759)           # 402-1 C, 402-2 H
JACK_CORNER_R_MAX = 0.004             # 402-2 U
JACK_CONTACT_BORE_MAX = 0.0731        # 402-2 R, before closing
PLUG_SHOULDER_OD_MIN = 0.1194         # 402-1 J
PIN_FILLET_R_MAX = 0.003              # 402-1 K
TEST_PROTRUSION = (0.204, 0.207)      # 402-2 L
TEST_RECESSION = (0.208, 0.211)       # 402-1 F
NOMINAL = 0.207                       # offset reference
# Basic minor diameter of 0.625-24 UNEF, from thread geometry
NUT_MINOR_DIA = 0.625 - 1.082532 / 24

CONTACT_DIA = 0.120          # drawing only
RECESSION = (0.190, 0.240)   # range the male gauge must read, incl. bad parts

# --- Depth micrometer requirement (not yet purchased) ---
DM_ROD_DIA = (0.125, 0.160)  # flat tip; includes 4 mm
DM_BASE_WIDTH_MIN = 0.630

# --- Error contributions, +/- in ---
E_MIC = 0.0001       # Mitutoyo 293-349-30, retailer listings
E_DEPTH = 0.0002     # depth micrometer requirement
E_SEAT = 0.0002      # per seated joint, assumed
E_WEDGE_AVG = 0.0001 # left after averaging lengths around the part, assumed
# depth mic rod (0.157 dia) on the high side of a face at the PARALLEL limit
E_TILT = {"female": 0.0003, "male": 0.0004}
TARGET = 0.001

# --- Female block: blind pocket, center extraction hole ---
F_OD, F_LEN, F_POCKET_DIA, F_POCKET_DEEP = 0.314, 0.300, 0.280, 0.240
F_TAP_DRILL_MM, F_TAP_MAJOR_MM, F_TAP_PITCH_MM = 1.6, 2.0, 0.4   # M2x0.4

# --- Male bushing: sits on the end of the outer-conductor sleeve ---
B_LEN, B_OD = 0.500, 0.500
B_FLANGE_OD, B_FLANGE_T = 1.000, 0.150
B_CBORE_DIA, B_CBORE_DEEP, B_HOLE = 0.312, 0.300, 0.122

# --- Male plunger: stem goes over the pin, lands on its shoulder ---
P_STEM_DIA, P_STEM_LEN = 0.118, 0.470
P_HEAD_DIA, P_HEAD_T = 0.300, 0.100
P_POCKET_DIA, P_POCKET_DEEP = 0.070, 0.260
P_LEN = P_STEM_LEN + P_HEAD_T

# --- Tolerances (plus, minus) ---
T_LEN = (0.005, 0.005)
T_GEN = (0.005, 0.005)       # diameters with no tolerance in the README
T_F_OD = (0.000, 0.002)
T_F_POCKET = (0.002, 0.002)
F_CSK_DIA = (0.085, 0.095)   # 90 deg, on the top face (min, max)
T_B_HOLE = (0.002, 0.000)
T_P_STEM = (0.000, 0.001)
T_P_POCKET = (0.002, 0.000)
F_CHAMFER = (0.005, 0.008)   # outer seating edge x 45 deg (min, max)
P_CHAMFER = (0.004, 0.007)   # pocket mouth x 45 deg (min, max)
PARALLEL, SQUARE = 0.0012, 0.0012   # 0.03 mm, PCBWay limit
END_FACE_RA_UIN = 32
EDGE_BREAK_MAX = 0.002       # other seating edges
MARGIN = 0.010               # axial clearance required at worst case
