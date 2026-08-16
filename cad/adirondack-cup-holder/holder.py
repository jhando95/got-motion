#!/usr/bin/env python3
"""
Adirondack Arm Cup / Wine Glass Holder - parametric source.

Generates every printable part as STL (plus a STEP assembly) into ./stl/.

    pip install build123d
    python3 holder.py            # write STLs + STEP
    python3 holder.py --heavy    # reinforced profile -> ./stl-heavy/
    python3 holder.py --with-ring 68   # combined plate around a chosen ring
    python3 holder.py --render   # also write wireframe previews to ./render/

Assembly frame used throughout:
    origin  = centre of the cup collar bore
    +X      = inboard (toward the middle of the chair)
    +Z      = up
    the chair arm's outer edge sits at X = ARM_EDGE_X
"""

from __future__ import annotations

import math
import os
import sys

from build123d import (
    Align,
    Axis,
    Box,
    Compound,
    Cylinder,
    Plane,
    Polyline,
    Pos,
    Rot,
    export_step,
    export_stl,
    extrude,
    make_face,
    revolve,
)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "stl")
RENDER = os.path.join(HERE, "render")

# --------------------------------------------------------------------------
# Parameters (mm)
# --------------------------------------------------------------------------

# --- cup collar -----------------------------------------------------------
BORE = 100.0            # collar inner diameter (largest vessel it will take)
COLLAR_WALL = 5.0
COLLAR_H = 72.0

# --- dovetail joint between collar and bracket ----------------------------
BOSS_HW = 37.0              # half width in Y
PIN_LEN = 60.0              # pin only has to cross the two rails
DT_Y = 19.0                 # dovetail centre offset in Y
DT_DEPTH = 6.0
DT_W_MOUTH = 12.0           # groove width at the mating face
#   DT_W_ROOT is derived so the flanks are always 45 deg. That angle is what
#   keeps the rail support free when the bracket is printed on its side, so
#   the rail is offset perpendicular to each face rather than simply scaled.
DT_FIT = 0.35               # per-side clearance on the rail
PIN_D = 4.0                 # cross lock pin
PIN_FLAT = 0.35             # flat along the pin so it sticks to the plate
PIN_Z = 40.0                # height of the pin above the collar's own base

# --- clamp bracket --------------------------------------------------------
SPINE_T = 12.0              # spine thickness in X
PLATE_REACH = 65.0          # how far the top plate lies over the arm
JAW_REACH = 65.0            # how far the bottom jaw reaches under the arm
GUSSET = 10.0               # 45 deg fillet in both inside corners
BR_HW = 37.0                # bracket half width in Y
JAW_T = 10.0                # bottom jaw thickness
PLATE_T = 8.0               # top plate thickness
ARM_TOP_Z = 71.0            # underside of the top plate

# --- clamp screw (M6 x 60 + M6 nut) ---------------------------------------
BOLT_CLR = 6.6
NUT_AF = 11.2               # M6 nut across-flats + fit
NUT_T = 5.6                 # M6 nut thickness + fit
BOSS_R = 16.0
PAD_R = 15.0                # pressure pad on the bolt tip
WASHER_D = 20.4             # seat for an M6 fender washer under the nut
WASHER_T = 2.0
#   BOSS_TOP is derived: the nut pocket floor has to clear the jaw, which
#   changes thickness between profiles

# --- reducer inserts ------------------------------------------------------
INS_SKIRT_OD = BORE - 1.0
INS_FLANGE_OD = BORE + 8.0
INS_FLANGE_T = 4.0
INS_SKIRT_H = 56.0
INS_FLOOR_T = 3.0
INS_WALL = 3.6
INS_TAPER = 4.0             # bore narrows this much from top to floor
INS_CUP_H = 26.0            # straight section of the cup tube
INS_LOCATE_H = 12.0         # straight skirt that locates it in the collar bore
INS_SIZES = [92, 84, 74, 68, 60]

WINE_ID_TOP = 82.0
WINE_ID_BOT = 74.0


# --------------------------------------------------------------------------
# Profiles
#
# HEAVY trades filament and a slightly longer moment arm for a much larger
# section. Bending stress goes as 1/t^2, so taking the jaw from 10 to 14 mm
# roughly halves it even after the thicker spine pushes the drink 4 mm
# further outboard. It exists for PLA, which creeps under sustained load well
# below its glass transition - see the README before printing one.
# --------------------------------------------------------------------------
HEAVY = {
    "COLLAR_WALL": 6.5,
    # raised to keep the clamp capacity the thicker jaw would otherwise eat
    "ARM_TOP_Z": 76.0,
    "SPINE_T": 16.0,
    "JAW_T": 14.0,
    "PLATE_T": 12.0,
    "GUSSET": 18.0,
    # deeper jaw: more grip means less clamp force is needed in the first
    # place, and it keeps the strap slots clear of the larger boss
    "JAW_REACH": 72.0,
    "PLATE_REACH": 72.0,
    # a wider pad drops the bearing pressure on the arm, which is where
    # PLA actually creeps - the bracket itself is nowhere near yield
    "PAD_R": 20.0,
    "BOSS_HW": 42.0,
    "BR_HW": 42.0,
    "DT_DEPTH": 8.0,
    "DT_W_MOUTH": 14.0,
    "DT_Y": 22.0,
}


def configure(profile=None):
    """Apply a parameter profile and recompute everything derived from it.

    Called before any geometry is built. Kept explicit rather than computing
    the derived values inline so a profile cannot leave the two halves of the
    dovetail, or the collar and the spine, disagreeing about where they meet.
    """
    g = globals()
    if profile:
        g.update(profile)

    g["COLLAR_R"] = BORE / 2.0
    g["COLLAR_OR"] = COLLAR_R + COLLAR_WALL
    g["BOSS_X1"] = COLLAR_R + 8.0
    # Reach back past the bore at the boss corners so the boss fuses through
    # the full wall thickness there instead of meeting the ring tangentially.
    # The bore cut at the end of make_collar trims the excess.
    g["BOSS_X0"] = math.sqrt(max(COLLAR_R ** 2 - BOSS_HW ** 2, 1.0)) - 2.0
    g["DT_W_ROOT"] = DT_W_MOUTH + 2 * DT_DEPTH      # forces 45 deg flanks
    g["ARM_EDGE_X"] = BOSS_X1 + SPINE_T
    g["SPINE_H"] = ARM_TOP_Z + PLATE_T
    g["COLLAR_Z"] = SPINE_H - COLLAR_H
    g["SCREW_X"] = ARM_EDGE_X + GUSSET + BOSS_R + 6.0
    g["BOSS_TOP"] = JAW_T + NUT_T + WASHER_T + 1.0
    g["INS_SKIRT_OD"] = BORE - 1.0
    g["INS_FLANGE_OD"] = BORE + 8.0

    # the dovetail must leave usable land either side of, and between, the
    # two sockets or the collar boss tears out along the grooves
    land_mid = DT_Y - DT_W_ROOT / 2
    land_out = BOSS_HW - (DT_Y + DT_W_ROOT / 2)
    strap_x = max(ARM_EDGE_X + JAW_REACH - 15, SCREW_X + BOSS_R + 5)
    if strap_x + 5 > ARM_EDGE_X + JAW_REACH - 3:
        raise ValueError(
            "screw boss crowds the strap slots off the end of the jaw; "
            "increase JAW_REACH"
        )
    if SCREW_X - BOSS_R < ARM_EDGE_X + GUSSET + 2:
        raise ValueError("screw boss overlaps the gusset")

    if min(land_mid, land_out) < 3.0:
        raise ValueError(
            f"dovetail leaves too little material: {land_mid:.1f} mm between "
            f"the sockets, {land_out:.1f} mm outboard of them"
        )


configure()
WINE_SKIRT_H = 32.0


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    """Axis aligned box from explicit min/max bounds."""
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def cyl(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(
        radius=r, height=z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN)
    )


def tube(r_out, r_in, z0, z1):
    return cyl(r_out, z0, z1) - cyl(r_in, z0 - 1, z1 + 1)


def prism_z(points, z0, z1):
    """Extrude a closed XY polygon between two Z heights."""
    face = make_face(Polyline(*points, close=True))
    return Pos(0, 0, z0) * extrude(face, amount=z1 - z0)


def prism_xz(points, y0, y1):
    """Extrude a closed XZ polygon along Y."""
    face = make_face(Polyline(*points, close=True))
    return Pos(0, y1, 0) * Rot(90, 0, 0) * extrude(face, amount=y1 - y0)


def prism_yz(points, x0, x1):
    """Extrude a closed YZ polygon along X."""
    face = make_face(Polyline(*points, close=True))
    return Pos(x0, 0, 0) * Rot(0, 0, 90) * Rot(90, 0, 0) * extrude(
        face, amount=x1 - x0
    )


def hex_prism(af, z0, z1, x=0.0, y=0.0):
    """Hexagonal prism defined by across-flats size."""
    r = af / math.sqrt(3.0)
    pts = [
        (x + r * math.cos(math.radians(60 * i)), y + r * math.sin(math.radians(60 * i)))
        for i in range(6)
    ]
    return prism_z(pts, z0, z1)


def revolved(points, x=0.0, y=0.0, z=0.0):
    """Revolve a closed (radius, height) profile about the Z axis."""
    face = make_face(Polyline(*points, close=True))
    return Pos(x, y, z) * revolve(Plane.XZ * face, Axis.Z)


def taper(r0, r1, z0, z1, x=0.0, y=0.0):
    """Truncated cone, radius r0 at z0 and r1 at z1."""
    h = z1 - z0
    return revolved([(0, 0), (r0, 0), (r1, h), (0, h)], x, y, z0)


def outer_chamfer(r0, r1, z0, z1):
    """Solid to subtract to chamfer an *outside* edge.

    Returns everything outside the cone that runs radius r0 at z0 to r1 at z1.
    Subtracting a bare cone would eat the whole cross section instead.
    """
    e = 0.5
    s = (r1 - r0) / (z1 - z0)
    big = max(r0, r1) + 60
    return cyl(big, z0 - e, z1 + e) - taper(r0 - s * e, r1 + s * e, z0 - e, z1 + e)


def dovetail_profile(yc, mouth, root, depth, x_face, inward=-1):
    """Dovetail cross section. inward=-1 means the tail deepens toward -X."""
    x_deep = x_face + inward * depth
    return [
        (x_face, yc - mouth / 2),
        (x_deep, yc - root / 2),
        (x_deep, yc + root / 2),
        (x_face, yc + mouth / 2),
    ]


def dovetail_shrunk(mouth, root, depth, fit):
    """Same dovetail offset perpendicular to every face by `fit`.

    Scaling the widths and the depth independently would tilt the flanks and
    the rail would bind against the socket, so solve the parallel offset.
    """
    a, b = mouth / 2, root / 2
    flank = math.hypot(depth, b - a)
    a2 = a - fit * flank / depth
    d2 = depth - fit
    b2 = a2 + (b - a) * d2 / depth
    return 2 * a2, 2 * b2, d2


def lay_out(parts, bed=250.0, gap=6.0):
    """Drop each part onto the plate and pack them into rows.

    Parts arrive in whatever frame they were modelled in, so each one is
    seated on z=0 and moved to the origin before placing.
    """
    placed, x, y, row_d = [], 0.0, 0.0, 0.0
    for part in sorted(parts, key=lambda p: -p.bounding_box().size.Y):
        bb = part.bounding_box()
        w, d = bb.size.X, bb.size.Y
        if x > 0 and x + w > bed:
            x, y, row_d = 0.0, y + row_d + gap, 0.0
        placed.append(Pos(x - bb.min.X, y - bb.min.Y, -bb.min.Z) * part)
        x += w + gap
        row_d = max(row_d, d)
    return Compound(children=placed)


def save(part, name):
    bb = part.bounding_box()
    part = Pos(0, 0, -bb.min.Z) * part          # sit it on the build plate
    path = os.path.join(OUT, name + ".stl")
    export_stl(part, path, tolerance=0.02, angular_tolerance=0.1)
    bb = part.bounding_box()
    print(
        f"  {name:<18} {bb.size.X:6.1f} x {bb.size.Y:6.1f} x {bb.size.Z:6.1f} mm"
        f"   solid {part.volume/1000:6.1f} cm3"
    )
    return part


# --------------------------------------------------------------------------
# Part 1 - cup collar
# --------------------------------------------------------------------------
def make_collar():
    """Open ring that holds the drink. Prints ring-down, no supports."""
    part = tube(COLLAR_OR, COLLAR_R, 0, COLLAR_H)

    # Mounting boss on the inboard side. It reaches back to X = BOSS_X0,
    # which is inside the ring wall out at the boss edges, so the two fuse
    # over the full wall thickness instead of meeting tangentially. The bore
    # cut at the end trims whatever strays into the drink space.
    part += box(BOSS_X0, BOSS_X1, -BOSS_HW, BOSS_HW, 0, COLLAR_H)

    # dovetail sockets
    for sgn in (1, -1):
        prof = dovetail_profile(
            sgn * DT_Y, DT_W_MOUTH, DT_W_ROOT, DT_DEPTH, BOSS_X1, inward=-1
        )
        part -= prism_z(prof, -1, COLLAR_H + 1)

    # cross hole for the lock pin
    part -= (
        Pos(BOSS_X1 - DT_DEPTH / 2, 0, PIN_Z)
        * Rot(90, 0, 0)
        * Cylinder(radius=(PIN_D + 0.4) / 2, height=PIN_LEN + 2)
    )

    # re-cut the bore last so the boss never intrudes, then chamfer both rims
    part -= cyl(COLLAR_R, -1, COLLAR_H + 1)
    part -= taper(COLLAR_R, COLLAR_R + 3.0, COLLAR_H - 3.0, COLLAR_H + 0.01)
    part -= taper(COLLAR_R + 3.0, COLLAR_R, -0.01, 3.0)

    # Drain / debris slots through the bottom of the ring. The roof is a
    # 45 degree peak rather than a flat ceiling so nothing has to be bridged.
    slot = prism_yz(
        [(-5, 0), (5, 0), (5, 9), (0, 14), (-5, 9)], -15, 15
    )
    for i in range(4):
        part -= Pos(0, 0, -0.01) * Rot(0, 0, 45 + 90 * i) * Pos(COLLAR_R, 0, 0) * slot
    return part


# --------------------------------------------------------------------------
# Part 2 - clamp bracket
# --------------------------------------------------------------------------
def make_bracket():
    """C clamp that grips the chair arm. Prints on its side, no supports."""
    jaw_x1 = ARM_EDGE_X + JAW_REACH
    plate_x1 = ARM_EDGE_X + PLATE_REACH

    part = box(BOSS_X1, ARM_EDGE_X, -BR_HW, BR_HW, 0, SPINE_H)      # spine
    part += box(BOSS_X1, jaw_x1, -BR_HW, BR_HW, 0, JAW_T)           # bottom jaw
    part += box(BOSS_X1, plate_x1, -BR_HW, BR_HW, ARM_TOP_Z, SPINE_H)  # top plate

    # dovetail rails plus the shoulders the collar lands on
    for sgn in (1, -1):
        prof = dovetail_profile(
            sgn * DT_Y, *dovetail_shrunk(DT_W_MOUTH, DT_W_ROOT, DT_DEPTH,
                                         DT_FIT), BOSS_X1, inward=-1
        )
        part += prism_z(prof, COLLAR_Z, SPINE_H)
    part += box(BOSS_X1 - DT_DEPTH, BOSS_X1, -BOSS_HW, BOSS_HW, 0, COLLAR_Z)

    # lock pin hole, matches the collar once it is seated
    part -= (
        Pos(BOSS_X1 - DT_DEPTH / 2, 0, PIN_Z + COLLAR_Z)
        * Rot(90, 0, 0)
        * Cylinder(radius=(PIN_D + 0.3) / 2, height=PIN_LEN + 2)
    )

    # 45 degree gussets tying the spine to both plates. Run full width so
    # that, printed on its side, their lower face lands on the build plate
    # instead of cantilevering a flat shelf into mid air. They double as the
    # stop the arm's outer edge butts against.
    g = GUSSET
    part += prism_xz(
        [(ARM_EDGE_X, JAW_T), (ARM_EDGE_X + g, JAW_T), (ARM_EDGE_X, JAW_T + g)],
        -BR_HW, BR_HW,
    )
    part += prism_xz(
        [(ARM_EDGE_X, ARM_TOP_Z), (ARM_EDGE_X + g, ARM_TOP_Z),
         (ARM_EDGE_X, ARM_TOP_Z - g)],
        -BR_HW, BR_HW,
    )

    # clamp screw boss. The nut pocket opens upward so the clamping load
    # presses the nut down onto the pocket floor instead of out of it.
    part += cyl(BOSS_R, JAW_T - 0.01, BOSS_TOP, x=SCREW_X)
    part -= cyl(BOLT_CLR / 2, -1, BOSS_TOP + 1, x=SCREW_X)
    part -= hex_prism(NUT_AF, BOSS_TOP - NUT_T, BOSS_TOP + 1, x=SCREW_X)
    part -= box(                                   # side entry for the nut
        SCREW_X, SCREW_X + BOSS_R + 2, -NUT_AF / 2, NUT_AF / 2,
        BOSS_TOP - NUT_T, BOSS_TOP + 1,
    )
    # Seat for a steel fender washer directly under the nut. The whole clamp
    # preload lands on this face, and a bare M6 nut concentrates it at about
    # 10 MPa - high enough to slowly emboss itself into the plastic on a warm
    # day and let the clamp go slack. The washer spreads it over ~3x the area.
    wz1 = BOSS_TOP - NUT_T
    part -= cyl(WASHER_D / 2, wz1 - WASHER_T, wz1 + 0.01, x=SCREW_X)
    part -= box(                                   # side entry for the washer
        SCREW_X, SCREW_X + BOSS_R + 2, -WASHER_D / 2, WASHER_D / 2,
        wz1 - WASHER_T, wz1 + 0.01,
    )

    # Strap slots through the jaw for a zip tie or velcro backup. Placed
    # clear of the screw boss - a bigger boss on the heavy profile otherwise
    # walks into them, and tangent solids make the union non-manifold.
    for x in (max(jaw_x1 - 15, SCREW_X + BOSS_R + 5), ):
        part -= box(x, x + 5, -BR_HW - 1, -BR_HW + 11, -1, JAW_T + 1)
        part -= box(x, x + 5, BR_HW - 11, BR_HW + 1, -1, JAW_T + 1)

    # optional #8 wood screw holes down through the top plate, countersunk
    for y in (-22.0, 22.0):
        part -= cyl(2.4, ARM_TOP_Z - 1, SPINE_H + 1, x=ARM_EDGE_X + 34, y=y)
        part -= taper(2.4, 5.0, SPINE_H - 2.6, SPINE_H + 0.01,
                      x=ARM_EDGE_X + 34, y=y)

    # grip ribs on the two faces that touch the arm
    part += grip_ribs(ARM_EDGE_X + GUSSET + 4, plate_x1 - 4, ARM_TOP_Z, -1)
    part += grip_ribs(ARM_EDGE_X + GUSSET + 4, jaw_x1 - 4, JAW_T, +1)
    return part


def grip_ribs(x0, x1, z_face, direction):
    """Shallow ribs that bite into paint or HDPE so the clamp cannot creep.

    Stopped 1 mm short of the strap slots' inner edge. Printed on its side the
    bracket's layers are planes of constant Y, so a rib crossing a slot has
    nothing under its end and starts as a floating island.
    """
    hw = BR_HW - 12.0
    ribs = None
    x = x0
    while x < x1 - 3:
        if direction > 0:
            r = box(x, x + 1.6, -hw, hw, z_face - 0.3, z_face + 0.8)
        else:
            r = box(x, x + 1.6, -hw, hw, z_face - 0.8, z_face + 0.3)
        ribs = r if ribs is None else ribs + r
        x += 7.0
    return ribs


# --------------------------------------------------------------------------
# Part 3 - reducer inserts. This is the adjustable bit.
# --------------------------------------------------------------------------
def make_insert(id_top, floored=True, skirt_h=None, id_bot=None,
                wall=None, floor_t=None):
    """Drop in reducer, built as a constant wall funnel.

    Prints floor down / flange up with no supports: every outward step is a
    45 degree cone and the flange overhang is chamfered.
    """
    # resolved here, not in the signature: default arguments bind at
    # definition time and would ignore configure()
    skirt_h = INS_SKIRT_H if skirt_h is None else skirt_h
    wall = INS_WALL if wall is None else wall
    floor_t = INS_FLOOR_T if floor_t is None else floor_t
    if id_bot is None:
        id_bot = id_top - INS_TAPER

    r_flange = INS_FLANGE_OD / 2
    r_out = INS_SKIRT_OD / 2
    r_in = r_out - wall
    rt, rb = id_top / 2, id_bot / 2
    z_top = skirt_h + INS_FLANGE_T
    z_ch = skirt_h - (r_flange - r_out)      # 45 deg chamfer under the flange
    fz = floor_t if floored else 0.0

    if rt >= r_in - 1.0:
        # bore is nearly as wide as the collar: a plain bucket, no funnel
        pts = [(rb + wall, 0), (r_out, min(r_out - rb - wall, z_ch)),
               (r_out, z_ch), (r_flange, skirt_h), (r_flange, z_top),
               (rt, z_top), (rb, fz)]
    else:
        # funnel: wide mouth at the flange, 45 degree cone down to the cup
        # tube. Both cone faces are self supporting when printed floor down.
        z_cup = min(INS_CUP_H, z_ch - INS_LOCATE_H - (r_in - rt))
        z_cup = max(z_cup, fz + 6.0)
        z_cone = z_cup + (r_in - rt)
        pts = [(rb + wall, 0), (rt + wall, z_cup), (r_out, z_cone),
               (r_out, z_ch), (r_flange, skirt_h), (r_flange, z_top),
               (r_in, z_top), (r_in, z_cone), (rt, z_cup), (rb, fz)]

    if floored:
        pts += [(0, fz), (0, 0)]
    part = revolved(pts)

    if floored:
        part -= cyl(7.0, -1, fz + 1)                     # centre drain
        for i in range(4):                               # radial drain slots
            part -= (
                Pos(0, 0, -1)
                * Rot(0, 0, 45 + 90 * i)
                * Box(id_bot - 8, 4.0, fz + 2,
                      align=(Align.CENTER, Align.CENTER, Align.MIN))
            )
        for i in range(3):                               # feet, keeps cup dry
            a = math.radians(90 + 120 * i)
            rr = rb * 0.60
            part += cyl(5.0, fz - 0.01, fz + 1.6,
                        x=math.cos(a) * rr, y=math.sin(a) * rr)
    else:
        # soften the top rim so a wine bowl seats without a sharp edge
        part -= taper(rt, rt + 2.0, z_top - 2.0, z_top + 0.01)

    # finger scallops so the insert can be pulled back out
    for sgn in (1, -1):
        part -= cyl(11.0, skirt_h - 0.01, z_top + 1,
                    y=sgn * (r_flange + 6.0))
    return part


# --------------------------------------------------------------------------
# Parts 4-6 - small bits
# --------------------------------------------------------------------------
def make_knob():
    """Press fits over the M6 hex head so the clamp needs no tools."""
    r, h = 22.0, 12.0
    part = cyl(r, 0, h)
    for i in range(5):
        a = math.radians(72 * i)
        part -= cyl(7.5, -1, h + 1,
                    x=math.cos(a) * (r + 4.5), y=math.sin(a) * (r + 4.5))
    part -= hex_prism(10.2, -1, 6.0)      # M6 head pocket, deliberately snug
    part -= cyl(3.6, -1, h + 1)           # shank clearance
    part -= outer_chamfer(r, r - 1.2, h - 1.2, h)
    return part


def make_pad():
    """Threads onto the bolt tip and spreads load on the arm underside."""
    r, h = PAD_R, 6.0
    part = cyl(r, 0, h)
    part -= cyl(2.7, -1, 5.0)             # self tapping for M6
    part -= outer_chamfer(r, r - 1.0, h - 1.0, h)
    for i in range(8):                    # grip ribs
        part += (
            Pos(0, 0, h - 0.3)
            * Rot(0, 0, 22.5 * i)
            * Box(2 * r - 4, 1.4, 1.1,
                  align=(Align.CENTER, Align.CENTER, Align.MIN))
        )
    return part


def make_pin():
    """Cross pin that stops the collar lifting off the dovetail rails.

    Exported lying down, where a bare cylinder would touch the plate along a
    tangent line and lift straight off. A shallow flat along one side gives it
    a real first layer; the hole it drops into has 0.55 mm of clearance, so
    losing 0.35 mm off one side costs nothing.
    """
    d = PIN_D - 0.15
    length = PIN_LEN
    part = cyl(d / 2, 0, length)
    part += cyl(d / 2 + 2.0, 0, 1.8)
    part -= outer_chamfer(d / 2, d / 2 - 0.8, length - 0.8, length)
    big = d / 2 + 10.0          # must clear the head, not just the shaft
    part -= box(d / 2 - PIN_FLAT, big, -big, big, -1, length + 1)
    return part


# --------------------------------------------------------------------------
# assembly preview
# --------------------------------------------------------------------------
def make_assembly(collar, bracket, arm_t=20.0):
    arm = box(ARM_EDGE_X, ARM_EDGE_X + 150, -70, 70, ARM_TOP_Z - arm_t, ARM_TOP_Z)
    insert = Pos(0, 0, COLLAR_Z + COLLAR_H - INS_SKIRT_H) * make_insert(74)
    return Compound(
        children=[Pos(0, 0, COLLAR_Z) * collar, bracket, insert, arm]
    )


def render(shape, name, eye=(600, -900, 500), hide=True):
    """Cheap wireframe preview so the geometry can be eyeballed."""
    from build123d.exporters import ExportSVG, LineType

    os.makedirs(RENDER, exist_ok=True)
    visible, hidden = shape.project_to_viewport(eye, viewport_up=(0, 0, 1))
    if not hide:
        hidden = []
    ex = ExportSVG(scale=2, margin=8)
    ex.add_layer("hidden", line_color=(160, 160, 160), line_weight=0.15,
                 line_type=LineType.ISO_DOT)
    ex.add_layer("visible", line_color=(10, 10, 10), line_weight=0.4)
    ex.add_shape(hidden, layer="hidden")
    ex.add_shape(visible, layer="visible")
    svg = os.path.join(RENDER, name + ".svg")
    ex.write(svg)
    try:
        import cairosvg

        cairosvg.svg2png(url=svg, write_to=os.path.join(RENDER, name + ".png"),
                         background_color="white", scale=1.0)
    except Exception as exc:  # pragma: no cover - preview only
        print("   png skipped:", exc)


# --------------------------------------------------------------------------
def main():
    global OUT
    do_render = "--render" in sys.argv
    heavy = "--heavy" in sys.argv
    if heavy:
        configure(HEAVY)
        OUT = OUT + "-heavy"
        print("HEAVY profile: reinforced sections for PLA / PLA+")
        print("  these parts only mate with each other, not with the standard set")
    os.makedirs(OUT, exist_ok=True)
    print("building parts...")

    collar = make_collar()
    save(collar, "01-collar")

    bracket = make_bracket()
    # print orientation: lay it on its side so every wall becomes vertical
    save(Rot(90, 0, 0) * bracket, "02-bracket")

    save(make_knob(), "03-clamp-knob")
    save(make_pad(), "04-clamp-pad")
    save(Rot(0, 90, 0) * make_pin(), "05-lock-pin")

    # The reducer rings are identical across profiles - the bore and the
    # flange they seat on never change - so the heavy set reuses them rather
    # than shipping duplicate files.
    inserts = {}
    wine = make_insert(WINE_ID_TOP, floored=False, id_bot=WINE_ID_BOT,
                       skirt_h=WINE_SKIRT_H)
    if heavy:
        print("  reducer rings unchanged, print them from stl/")
    else:
        for d in INS_SIZES:
            inserts[d] = save(make_insert(float(d)), f"10-cup-{d}mm")
        save(wine, "11-wine-collar")

    # Everything the build requires, auto-arranged on one plate so the core
    # parts can be sliced as a single job. Add whichever reducer ring(s) you
    # want alongside it.
    core = [
        collar,
        Rot(90, 0, 0) * bracket,
        make_knob(),
        make_pad(),
        Rot(0, 90, 0) * make_pin(),
        Rot(0, 90, 0) * make_pin(),
    ]
    save(lay_out(core), "20-plate-core")

    # A 256 mm bed (P1S / X1C / A1) has room for the core parts and one
    # reducer ring in a single job. Pick the ring with --with-ring.
    ring_arg = "74"
    for i, a in enumerate(sys.argv):
        if a == "--with-ring" and i + 1 < len(sys.argv):
            ring_arg = sys.argv[i + 1]
    if ring_arg == "wine":
        ring, tag = wine, "wine"
    else:
        ring, tag = make_insert(float(ring_arg)), f"cup{int(float(ring_arg))}mm"
    save(lay_out(core + [ring]), f"21-plate-core-plus-{tag}")

    asm = make_assembly(collar, bracket)
    export_step(asm, os.path.join(OUT, "00-assembly.step"))
    print("  00-assembly.step")

    if do_render:
        print("rendering previews...")
        render(asm, "assembly-iso", hide=False)
        render(asm, "assembly-side", eye=(0, -2000, 0), hide=False)
        render(asm, "assembly-front", eye=(2000, 0, 0), hide=False)
        render(collar, "collar", hide=False)
        render(bracket, "bracket", hide=False)
        render(bracket, "bracket-side", eye=(0, -2000, 0))
        if inserts:
            render(inserts[INS_SIZES[-1]], "cup-60", eye=(0, -2000, 0))
        render(wine, "wine-collar")
        print("  ->", RENDER)

    print("done ->", OUT)


if __name__ == "__main__":
    main()
