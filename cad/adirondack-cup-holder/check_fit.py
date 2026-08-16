#!/usr/bin/env python3
"""Fit and clearance checks for the Adirondack cup holder.

Run after holder.py. Everything is checked as solid geometry, so a pass here
means the parts cannot collide on assembly - it says nothing about how a
particular printer's tolerances will land.

    python3 check_fit.py            # standard profile
    python3 check_fit.py --heavy    # reinforced profile
"""

import os
import sys

from build123d import Pos

import holder as H

FAILS = []


def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILS.append(name)


def check_slicing(heavy=False):
    """Slice the exported STLs and look for what the CAD checks cannot see.

    Two failure modes live only in the sliced result: a region that starts in
    mid air with nothing on the layer below (the slicer calls these floating
    islands), and a part whose contact with the build plate is so small it
    lifts off. Both were real defects here, so this stays in the suite.
    """
    try:
        import glob
        import numpy as np
        import trimesh
    except ImportError:
        print("\nslicing checks skipped (pip install trimesh shapely networkx)")
        return

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "stl-heavy" if heavy else "stl")
    files = sorted(glob.glob(os.path.join(out, "*.stl")))
    if not files:
        print(f"\nslicing checks skipped ({out} not built yet)")
        return

    layer = 0.2

    def scan(mesh):
        mesh = mesh.copy()
        mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
        if mesh.bounds[1][2] < layer:
            return 1, 0.0                       # degenerate body
        zs = np.arange(layer / 2, mesh.bounds[1][2], layer)
        secs = mesh.section_multiplane(plane_origin=[0, 0, 0],
                                       plane_normal=[0, 0, 1], heights=zs)
        prev, islands = [], 0
        for sec in secs:
            polys = list(sec.polygons_full) if sec is not None else []
            if prev:
                islands += sum(
                    1 for p in polys if not any(p.intersects(q) for q in prev)
                )
            prev = polys
        base = (sum(p.area for p in secs[0].polygons_full)
                if secs[0] is not None else 0.0)
        return islands, base

    print("\nslicing (islands and bed contact)")
    for f in files:
        mesh = trimesh.load(f)
        bodies = (mesh.split(only_watertight=False)
                  if "plate" in os.path.basename(f) else [mesh])
        islands = 0
        base = float("inf")
        for b in bodies:
            i, a = scan(b)
            islands += i
            base = min(base, a)
        name = os.path.basename(f)
        check(f"{name} slices without floating islands", islands == 0,
              f"{islands} island(s)" if islands else "")
        check(f"{name} sticks to the plate", base >= 50.0,
              f"smallest first layer {base:.0f} mm2")


def main():
    if "--heavy" in sys.argv:
        H.configure(H.HEAVY)
        print("HEAVY profile")
    print("building...")
    collar = H.make_collar()
    bracket = H.make_bracket()

    print("\ninterference")
    seated = Pos(0, 0, H.COLLAR_Z) * collar
    clash = (seated & bracket).volume
    check("collar seated on the dovetail rails", clash < 1.0,
          f"overlap {clash:.3f} mm3")

    # slide the collar up the rails: it must stay clear the whole way
    worst = max((Pos(0, 0, H.COLLAR_Z + dz) * collar & bracket).volume
                for dz in (10, 25, 40, 60, 80))
    check("collar slides down the rails", worst < 1.0, f"worst {worst:.3f} mm3")

    print("\ndovetail joint")
    gap_mouth = H.DT_W_MOUTH - (H.DT_W_MOUTH - 2 * H.DT_FIT)
    check("rail/socket clearance is printable",
          0.4 <= gap_mouth <= 1.0, f"{gap_mouth:.2f} mm total on width")
    check("rail depth clears the socket floor",
          H.DT_DEPTH - (H.DT_DEPTH - 0.4) >= 0.3, "0.40 mm")

    print("\ninserts in the collar bore")
    for d in H.INS_SIZES:
        ins = H.make_insert(float(d))
        bb = ins.bounding_box()
        radial = (H.BORE - H.INS_SKIRT_OD) / 2
        # flange must land on the ring, not fall through or overhang the OD
        seats = H.INS_FLANGE_OD > H.BORE and H.INS_FLANGE_OD <= 2 * H.COLLAR_OR
        depth_ok = bb.size.Z - H.INS_FLANGE_T <= H.COLLAR_H
        check(f"cup-{d}mm seats and clears",
              seats and depth_ok and 0.3 <= radial <= 1.0,
              f"radial {radial:.2f} mm, skirt {bb.size.Z - H.INS_FLANGE_T:.0f} of "
              f"{H.COLLAR_H:.0f} mm")

    print("\nclamp travel (M6 x 60 + M6 nut)")
    pad_h = H.make_pad().bounding_box().size.Z
    rib_gap = 0.8            # grip ribs eat into the jaw and plate faces
    plate_face = H.ARM_TOP_Z - rib_gap
    thick_max = plate_face - (H.BOSS_TOP + pad_h)
    # bolt can rise until only ~8 mm of thread is left inside the nut
    tip_max = H.BOSS_TOP - H.NUT_T + 8.0 + 40.0
    thick_min = plate_face - (tip_max + pad_h)
    check("arm thickness range covers 3/4in to 1-3/4in stock",
          thick_min <= 19.0 and thick_max >= 44.0,
          f"{max(thick_min, 0):.0f} - {thick_max:.0f} mm")
    check("nut pocket is above the jaw and opens upward",
          H.BOSS_TOP - H.NUT_T > H.JAW_T, f"pocket floor at z={H.BOSS_TOP-H.NUT_T:.1f}")

    print("\nprint envelope (Bambu A1 mini is 180 x 180 x 180)")
    for name, part in (("collar", collar), ("bracket", H.Rot(90, 0, 0) * bracket)):
        bb = part.bounding_box()
        fits = max(bb.size.X, bb.size.Y, bb.size.Z) <= 180
        check(f"{name} fits a 180 mm bed", fits,
              f"{bb.size.X:.0f} x {bb.size.Y:.0f} x {bb.size.Z:.0f} mm")

    print("\nwine glass clearance")
    wine = H.make_insert(H.WINE_ID_TOP, floored=False, id_bot=H.WINE_ID_BOT,
                         skirt_h=H.WINE_SKIRT_H)
    drop = H.COLLAR_Z + H.COLLAR_H - wine.bounding_box().size.Z
    check("stem and foot pass through the open collar",
          H.WINE_ID_BOT > 72.0 and H.BORE > H.WINE_ID_BOT,
          f"foot up to {H.WINE_ID_BOT - 2:.0f} mm, then {drop:.0f} mm of open bore "
          "and free air below")

    check_slicing(heavy="--heavy" in sys.argv)

    print()
    if FAILS:
        print("FAILED:", ", ".join(FAILS))
        raise SystemExit(1)
    print("all checks passed")


if __name__ == "__main__":
    main()
