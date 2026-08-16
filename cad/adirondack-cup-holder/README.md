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

**Shortcuts.** Two pre-arranged plates, so you don't have to place anything:

- `21-plate-core-plus-cup74mm.stl` — **the whole build in one file.** All five
  required parts plus the 74 mm reducer ring (234 × 209 mm standard,
  229 × 221 mm heavy). Needs a 256 mm bed: P1S, X1C or A1.
- `20-plate-core.stl` — the five required parts only (211 × 160 mm standard,
  221 × 163 mm heavy), if you'd rather pick a different ring and add it
  yourself.

Neither fits an A1 mini; print the individual STLs across two plates instead.
To build the combined plate around a different ring:

```bash
python3 holder.py --with-ring 68      # or 60, 74, 84, 92
python3 holder.py --with-ring wine
```

| File | Qty | Notes |
|---|---|---|
| `01-collar.stl` | 1 | The ring the drink sits in |
| `02-bracket.stl` | 1 | The clamp that grips the chair arm |
| `03-clamp-knob.stl` | 1 | Press-fits on the bolt head, so no tools |
| `04-clamp-pad.stl` | 1 | Spreads load on the underside of the arm |
| `05-lock-pin.stl` | 1 | Locks the collar to the bracket (print 2, they're tiny) |
| `20-plate-core.stl` | 1 | All five of the above, pre-arranged on one plate |
| `21-plate-core-plus-cup74mm.stl` | 1 | The above plus the 74 mm ring — the whole build in one file |
| `10-cup-92mm.stl` | | Reducer rings — print whichever you need |
| `10-cup-84mm.stl` | | |
| `10-cup-74mm.stl` | | |
| `10-cup-68mm.stl` | | |
| `10-cup-60mm.stl` | | |
| `11-wine-collar.stl` | | Open ring for stemmed glasses |

There is a second, reinforced set in [`stl-heavy/`](stl-heavy/) — see
*PLA and living outside* below for when you want it. The reducer rings are
shared between the two sets, so `stl-heavy/` doesn't duplicate them.

**Hardware:** 1 × M6 × 60 mm hex bolt, 1 × M6 nut, and 1 × M6 **fender washer**
(18–20 mm outside diameter — the wide kind, not a standard 12 mm washer).
Stainless if it's living outside. A wing bolt works too and you can skip
printing the knob.

The washer is not optional and it is not a spacer. It sits in a seat under the
nut and it is the difference between the clamp holding and the clamp slowly
going slack — see the design notes.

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

Designed around PETG. **ASA is the better choice if you have an enclosed
printer** (P1S, X1C) and the chair lives in full sun — higher glass
transition and far better UV stability, and the enclosure is what makes it
printable without warping. PC-blend also works. **PLA is not recommended** — it creeps under
sustained load well below its glass transition, and this part holds a full
drink on a cantilever all afternoon. If PLA is what you have, read
*PLA and living outside* below first; there's a reinforced set for it.

| Setting | Value |
|---|---|
| Material | PETG (or ASA / ASA-CF); PLA only with the caveats below |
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

Filament, roughly, at the settings above. Standard: bracket ~129 g, collar
~96 g, each ring 32–74 g — the core plate is ~240 g, and printing absolutely
everything is ~555 g. Heavy: the core plate is ~372 g, and it shares the
rings with the standard set.

## Assembly

1. **Washer, then nut, into the bracket.** The screw boss has two stacked
   side-entry slots. Slide the M6 fender washer into the lower one, then the
   M6 nut into the hex pocket above it. Neither has to be a tight fit — once
   loaded, the clamping force presses the stack down onto the seat, so it
   cannot back out.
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

## PLA and living outside

Short version: **PLA will work, but it is the wrong material, and PLA+ does not
fix the thing that actually goes wrong.** If PLA is what you have, print from
[`stl-heavy/`](stl-heavy/), use the washer, and expect to reprint in PETG
eventually.

### What actually fails

It isn't strength. Running a full 40 oz tumbler (1.2 kg) through the geometry:

| | Standard | Heavy | PLA limit |
|---|---|---|---|
| Bending stress in the spine | 0.47 MPa | 0.24 MPa | ~50 MPa yield |
| Bearing under a bare M6 nut | 10.7 MPa | 10.7 MPa | creeps above ~2–3 MPa when warm |
| Bearing under the pressure pad | 1.13 MPa | 0.64 MPa | " |

The bracket is a hundred times away from breaking. The problem is the second
row: a bare M6 nut concentrates the whole clamp preload onto about 74 mm² of
plastic. On a warm afternoon the nut slowly embosses itself into the pocket
floor, the preload bleeds off, and the clamp goes slack — the holder doesn't
snap, it quietly loosens and slides off. That is why the fender washer is
required rather than suggested: it spreads the same load over ~250 mm² and
drops it to 3.2 MPa. The heavy profile also widens the pressure pad, which is
the other sustained-load bearing face.

### PLA+ / PLA Pro / Tough PLA

These are toughened for impact. Their glass transition is essentially the same
as plain PLA, around 55–60 °C, and their creep behaviour under sustained load
is not meaningfully better. A dark chair arm in direct summer sun can get
close to that. So PLA+ buys you resistance to being knocked, not resistance to
a hot afternoon — which is the failure mode that matters here.

### If you're printing it in PLA anyway

- Print the bracket and collar from **`stl-heavy/`**. Thicker jaw, spine and
  plates, bigger gussets and dovetail, wider pressure pad, deeper jaw.
- **6 walls and 40–50% infill** on the bracket. Creep resistance tracks solid
  cross section, and this part is cheap to overbuild.
- **Print it in a light colour.** White or light grey runs meaningfully cooler
  in sun than black or dark blue. This is a real effect, not a rounding error.
- **Snug, not tight.** Every extra turn on the bolt is more preload feeding
  the creep. Tighten until firm, then stop, and re-snug it after the first hot
  week.
- **Use the screw holes** if the chair arm is wood. Two #8 screws through the
  top plate remove the clamp preload from the equation entirely, which deletes
  the main PLA failure mode.
- **Use the zip-tie slots** as a backstop, so a loosening clamp can't become a
  dropped drink.
- **Derate the load.** A can or a bottle is ~350 g. A full 40 oz tumbler is
  1.2 kg and three times the creep driver. Wine and beer, fine; the Stanley,
  print it in PETG.
- **Bring it in for winter,** or at least out of standing water. PLA is
  hydrolytically unstable; months of wet plus warm will make it chalky.
- **Don't anneal it.** Annealing genuinely raises PLA's heat resistance, but it
  shrinks the part 1–2% and unevenly. This design has a dovetail, a nut
  pocket, and a bore that reducer rings have to seat in — annealing will ruin
  all three fits.

Rough expectation, and it is an expectation rather than a measurement: in
shade or a mild climate, PLA is fine for a season. In full summer sun on a
dark arm, expect to re-snug it regularly and replace it. PETG or ASA turns it
into a part you stop thinking about.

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
python3 holder.py --heavy      # writes stl-heavy/ (reinforced sections)
python3 holder.py --render     # also writes wireframe previews to render/
```

The two profiles differ only by the `HEAVY` dict near the top of the file.
Everything else is derived in `configure()` — the dovetail root width, the
boss position, the nut pocket height, the screw boss location — so changing
one dimension can't leave two mating parts disagreeing about where they meet.
`configure()` also refuses profiles that would crowd the screw boss into the
gusset or leave too little material between the dovetail sockets.

For a ring that isn't in the set, add its bore diameter to `INS_SIZES` near the
top of the file and re-run. For a chair with an unusually deep or thick arm,
`JAW_REACH`, `PLATE_REACH`, and `ARM_TOP_Z` are the ones to change.

[`check_fit.py`](check_fit.py) re-verifies the design after any edit — it
checks the dovetail for interference through its whole travel, confirms every
ring seats in the bore, and checks the clamp still covers the stated arm
thickness range.

```bash
python3 check_fit.py           # standard profile
python3 check_fit.py --heavy   # reinforced profile
```

## Verification

The published STLs were checked as follows:

- Every mesh in both `stl/` and `stl-heavy/` is watertight, consistently
  wound, and single-body (the plate files are six bodies, as intended).
- Boolean interference between the collar and bracket is 0 mm³ when seated and
  at every point along the slide-on travel.
- Overhang analysis in each part's print orientation: no face steeper than 45°
  except small bridged spans.
- Every STL sliced at 0.2 mm and checked for floating islands (a region that
  starts with nothing on the layer below) and for build-plate contact. Zero
  islands; the smallest first layer of any part is 156 mm².

Not verified: none of this has been test-printed. Fits — especially the
dovetail and the nut pocket — assume a reasonably calibrated printer. If the
dovetail is too tight or too loose, `DT_FIT` in `holder.py` is the knob to turn.
