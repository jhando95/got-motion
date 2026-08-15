# Adirondack Arm Cup & Wine Glass Holder

A clamp-on drink holder for an Adirondack chair arm, with a **swappable reducer
ring** so one holder fits everything from a slim can to a 40 oz tumbler to a
stemmed wine glass.

Nothing on the chair gets drilled or modified. The clamp adjusts continuously
for arm thickness, so it works on 3/4" wood, poly/HDPE, and thick resin chairs.

```
       ___________
      /           \        <- reducer ring drops in from the top
     |   ()   ()   |
     |             | =====================   <- top plate on the arm
      \___________/  |####### chair arm ###|
                     |                     |
                   ==|=====================    <- bottom jaw under the arm
                        (o) clamp screw
```

## Files

Ready-to-slice STLs are in [`stl/`](stl/). `00-assembly.step` is the whole
thing assembled, for reference or for opening in CAD.

**Shortcut:** `20-plate-core.stl` is all five required parts already arranged
on one plate (211 × 160 mm — fits an A1, P1S, or X1C, but not an A1 mini).
Slice that one file, then drag in whichever reducer ring you want alongside it.
The individual STLs below are the same parts if you'd rather place them
yourself.

| File | Qty | Notes |
|---|---|---|
| `01-collar.stl` | 1 | The ring the drink sits in |
| `02-bracket.stl` | 1 | The clamp that grips the chair arm |
| `03-clamp-knob.stl` | 1 | Press-fits on the bolt head, so no tools |
| `04-clamp-pad.stl` | 1 | Spreads load on the underside of the arm |
| `05-lock-pin.stl` | 1 | Locks the collar to the bracket (print 2, they're tiny) |
| `20-plate-core.stl` | 1 | All five of the above, pre-arranged on one plate |
| `10-cup-92mm.stl` | | Reducer rings — print whichever you need |
| `10-cup-84mm.stl` | | |
| `10-cup-74mm.stl` | | |
| `10-cup-68mm.stl` | | |
| `10-cup-60mm.stl` | | |
| `11-wine-collar.stl` | | Open ring for stemmed glasses |

**Hardware:** 1 × M6 × 60 mm hex bolt and 1 × M6 nut. That's it. Stainless if
it's living outside. A wing bolt works too and you can skip the knob.

## Which ring for which drink

Each ring's bore tapers 4 mm from the top down to its floor, so it grips a
range rather than a single size. Anything smaller than a ring's range still
sits in it, just with a bit of play — which is fine, they all have floors.

| Ring | Grips | Typical drinks |
|---|---|---|
| *none* | up to 100 mm | anything huge; also how you use the wine collar |
| `cup-92` | 88–92 mm | 30 oz Yeti Rambler, 40 oz Stanley Quencher, 32 oz Nalgene |
| `cup-84` | 80–84 mm | 20 oz tumbler, pint glass, big coffee mug, stemless wine |
| `cup-74` | 70–74 mm | Solo cup, standard tumbler, most water bottles |
| `cup-68` | 64–68 mm | 12 oz and 16 oz cans |
| `cup-60` | 56–60 mm | slim cans, longneck beer bottles |
| `wine-collar` | 74–82 mm bowl | stemmed wine glasses — bowl rests on the ring, stem and foot hang free below |

Rings swap in seconds: lift one out by the two finger scallops in its flange,
drop the next one in. Need a size that isn't here? See *Custom sizes* below.

## Printing

Designed around PETG. **Do not use PLA** — it creeps and sags in direct summer
sun, and this part is holding a full drink over a cantilever. PETG, ASA, or
PC-blend are all good. ASA has the best UV resistance if the chair lives in
full sun year round.

| Setting | Value |
|---|---|
| Material | PETG (or ASA / ASA-CF) |
| Layer height | 0.2 mm |
| Walls | 4 |
| Top/bottom layers | 5 |
| Infill | 25% gyroid (collar and bracket), 15% is fine for the rings |
| Supports | **None needed** — see below |
| Brim | helpful on the bracket |

Every part is modelled to print support-free in the orientation the STL is
already in, so drop them on the plate as-is and don't rotate them:

- **Bracket** — the STL is already lying on its side. This is deliberate: it
  puts every wall vertical, and it means the layer lines run along the
  direction the clamp is loaded rather than across it, which is where this
  part would otherwise snap.
- **Collar** — ring down, flat on the plate.
- **Rings** — floor down, flange up. The flange overhang is chamfered at 45°
  and the internal funnel is a 45° cone.

Only a handful of small flat ceilings remain (the strap slots and the nut
pocket), all short spans anchored at both ends, so they bridge cleanly.

Filament, roughly, at the settings above: bracket ~127 g, collar ~96 g, each
ring 32–74 g. Bracket + collar + one ring is about 275 g. All of it is ~555 g.

## Assembly

1. **Nut into the bracket.** The hex pocket is on top of the screw boss, with
   a slot in the side. Slide the M6 nut in through the slot. It only has to
   stay put while you start the bolt — once loaded, the clamping force presses
   it down onto the pocket floor, so it cannot back out.
2. **Bolt up from below**, through the jaw and into the nut. Press the knob
   onto the hex head (it's an interference fit — a tap with a mallet, or warm
   the knob with a hairdryer first).
3. **Pad onto the bolt tip.** The hole is undersized; screw it on and let the
   bolt thread cut into it.
4. **Collar onto the bracket.** Line the two dovetail sockets up with the
   rails and slide it straight down until it lands on the shoulders. It should
   go on firmly by hand. If it's tight, run a knife down the socket corners to
   knock off the elephant's foot.
5. **Lock pin** through the cross hole. This is what stops the collar lifting
   off; the drink's own weight holds it down on the shoulders, so the pin only
   ever sees an accidental knock upward.

## Mounting

1. Back the clamp screw all the way down.
2. Slide the bracket onto the outer edge of the chair arm until the arm's edge
   touches the two 45° ramps.
3. Turn the knob until the pad is firm against the underside of the arm.
   Snug, not gorilla-tight — the ribbed faces do the gripping.

Fits arms from about 16 mm to 45 mm thick (5/8" to 1-3/4"), which covers 3/4"
and 1-1/2" wood, and essentially all poly and resin chairs.

**Permanent option:** there are two countersunk #8 screw holes in the top
plate if you'd rather screw it to a wooden arm and skip the clamp entirely.

**Backup option:** there are two slots through the jaw for a zip tie or a
velcro strap around the arm. Worth using if the chair gets moved a lot.

## Design notes

- The collar has **no floor**. That is what makes the wine mode work — with
  the wine collar in place, a stemmed glass rests on its bowl and the stem and
  foot hang down through the open bore into free air below the arm. A floored
  collar can't do this.
- Four peaked slots through the bottom of the collar and a drain hole plus
  slots in every ring, so nothing sits in a puddle after it rains. The rings
  also have three small feet so a wet cup base isn't sitting in standing water.
- The drink hangs outboard of the arm's edge on purpose, so a tall tumbler
  clears the armrest. The clamp is 65 mm deep top and bottom to take the
  resulting tipping moment.
- The collar and bracket are separate parts joined by a dovetail. This is not
  for modularity — a one-piece body cannot be printed without supports in any
  orientation, because the ring wants its axis vertical and the C-clamp wants
  its opening facing up. Splitting it lets both print clean.

## Custom sizes

Everything is generated from [`holder.py`](holder.py) — it's parametric, so any
bore size or a different arm geometry is a one-line change.

```bash
pip install build123d
python3 holder.py              # writes stl/
python3 holder.py --render     # also writes wireframe previews to render/
```

For a ring that isn't in the set, add its bore diameter to `INS_SIZES` near the
top of the file and re-run. For a chair with an unusually deep or thick arm,
`JAW_REACH`, `PLATE_REACH`, and `ARM_TOP_Z` are the ones to change.

[`check_fit.py`](check_fit.py) re-verifies the design after any edit — it
checks the dovetail for interference through its whole travel, confirms every
ring seats in the bore, and checks the clamp still covers the stated arm
thickness range.

```bash
python3 check_fit.py
```

## Verification

The published STLs were checked as follows:

- All 11 meshes are watertight, single-body, and consistently wound.
- Boolean interference between the collar and bracket is 0 mm³ when seated and
  at every point along the slide-on travel.
- Overhang analysis in each part's print orientation: no face steeper than 45°
  except small bridged spans (196 mm² total on the bracket, under 50 mm²
  everywhere else).

Not verified: none of this has been test-printed. Fits — especially the
dovetail and the nut pocket — assume a reasonably calibrated printer. If the
dovetail is too tight or too loose, `DT_FIT` in `holder.py` is the knob to turn.
