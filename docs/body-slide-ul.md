# EXZ10 upper and lower sliding-door guides — original visual reconstruction

Original educational modelling, based on the EXZ10 catalogue
[rear door window regulator and hinge](https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705)
and [first generation body photos](https://www.drom.ru/reviews/toyota/raum/37879/).
Catalogue assembly references: upper rollers 68310-46011 / 68320-46011,
lower rollers 68350-46010 / 68360-46010, lower base 68029-46020 /
68039-46020 and upper stopper variants 68317. These aggregate references do
not identify exact subcomponents. Shapes, sizes, rail path, clearance and
fasteners are educational estimates, not factory drawings, load ratings or
validated motion / repair instructions. Exact chassis and trim remain
unconfirmed by VIN.

- Upper and lower open-section rails have finite wall thickness, two rolled
  lips and genuine axle passage. Each side has separate stops, pierced
  mounting plates, bent arms, carriers, hollow guide/load wheels, hubs,
  shafts, thrust washers and lower guide roller supports.
- Upper mounting bores are actual openings in the existing two window frame
  GLBs; previous GLB origins and lower mounting bores are preserved.
- Upper rails are reconciled to the existing roof brace and roof rail;
  lower rails clear the inner rocker, floor and inner door skin. This is
  a static reconstruction, not a simulation of opening/closing motion.
- 44 individual original GLBs; 50 new physical instances. 8 canonical
  body-context aliases share the existing two roof rails, rockers,
  window frames and inner door panels. No extra duplicate physical body
  parts. Pair 58 instances / 52 unique; each side 29 instances / 27 unique.
  Separate 7-part upper and 10-part lower close-up assemblies on each side.
- Registry totals: 2,387 catalogue models, 5,349 physical instances,
  2,275 unique represented parts, 2,707 overview, 126 sections,
  265 canonical aliases, 1,534 mechanical preset instances unchanged.

Build with `blender -b --python model/parts/build_body_rear_sliding_doors.py`
(to regenerate the canonical window frame mount holes), then
`blender -b --python model/parts/build_body_slide_upper_lower.py` and
`python model/parts/build_body_slide_ul_assemblies.py`. Strict Blender
triangle/BVH checks and ray tests ensure open rails, actual mounting
passages and separate bored wheels/hubs. Browser tests check assembly
and exploded views, sides, canonical aliases, whole vehicle, catalogue,
mobile, offline and the seven existing guides. These are software/visual
checks only; no real mechanical fit, load or door-motion claim.

![Upper and lower installed](body-slide-ul-rh-installed.png)
![Upper roller detail](body-slide-ul-rh-upper.png)
![Lower roller detail exploded](body-slide-ul-rh-lower-exploded.png)

Next: movable and fixed rear sliding-door glass, seals, window regulators,
interior and exterior handles/trim and tailgate.
