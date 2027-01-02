# B161 — Toyota Raum EXZ10 passenger glove compartment
Original educational models, 2000 RHD SEPA Type F estimate. Not factory CAD,
measured fit, a latch operation demonstration, or a removal instruction.

## Evidence and variant
* [EXZ10 EPC parts and dates](https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772);
  [550637-D exploded diagram](https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png).
* [Actual 55550-46010-B1 donor listing](https://greenparts.ru/carparts/view?id=12798995299):
  examined two photos of front and rear (on green carpet). Rounded larger
  curved face, small recessed upper-center finger pull, real open bin,
  ribbed back, turned lip, two pairs of lower hinge ears and visible upper
  latch housing. Other generic “Raum glovebox” listings actually show
  the lower central box; not used to model this passenger part.
* [Same first-generation figure with quantities](https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5501/illustration/550637D):
  indexed result reports two 55574-10010 hinge shafts. This is shared EXZ1#
  data, not a specific car's VIN. 55560 / 55561 are shown in the Type B
  lower center box inset; do not mix those separate SKUs into this door.

## Original models and placement
* 55550-46010-B1 door assembly: one catalog entry; curved external face with
  a genuine handle opening, recessed bowl and finger paddle, continuous
  double-surface hollow bin with lip and molded reinforcement ribs, four
  actual pierced ears integrated with the bin, representative visible latch
  housing. Separate mesh materials represent the assemblies within the SKU,
  not claimed factory construction. Prior dashboard lower LH contour and
  aperture enlarged from the photo's proportions; meter and radio bezel
  GLBs remain byte-exact. Main panel still has twelve openings.
* 55574-10010 shaft ×2, estimated diameter 8 mm shank, coaxial through holes
  diameter 9 mm at two pairs of ears. Approximate model axis at local
  Y=475, Z=-859 mm; shape and material estimated.
* 55562-10010 upper link/pin, 55378-46010 bent lock bracket (real round hole
  and slot), 90541-05080 two separate modeled cushion stops. Hardware exact
  profile, fits, and retention unmeasured.
* Closed canonical assembly 7 physical additions; only door shown in general
  overview. Mounted context reuses three existing dashboard instances.
  Detached inspection context deliberately separates tilted door from
  dashboard; it is not a physical opening animation. Initial rotation probes
  intersected the unmeasured panel, so no actual hinge path or operating
  angle is asserted. The detached pose is verified free from intersections.

## Checks
Manifold and degenerate-free welded submeshes, self and internal pair BVH;
26 canonical broad-phase candidates for the 7 new instances, no triangle
intersections. Refitted panel and two earlier bezels revalidated, 95 candidate
pairs and 14 real apertures. Ray tests across both pairs of hinge ear bores
and at three internal bin positions (open top and actual bottom), handle
opening and nearby solid. Detached context tested separately. Browser local
assembly/isolating/exploding, front skin and inside bin, mounted and detached
context, separate models, mobile/offline; existing instrument panel and full
vehicle/guide regressions.
