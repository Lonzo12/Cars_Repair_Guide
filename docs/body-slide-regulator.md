# EXZ10 rear sliding door window regulators — original static reconstruction

The [Toyota Raum 1997–2003 repair manual, page 141](https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=141)
shows the distinct tall single rear-door guide (no. 10), separate lower electric
motor (no. 12), and one central mounting lug on the moving glass (no. 1).
The [rear door regulator EPC](https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705)
lists the distinct regulator subassemblies 69803-46010/69804-46010,
assemblies 69830-46010/69840-46010, and guide roller pin 69868-46010.
The rear mechanism is not a reused front scissor regulator. None of the
reference artwork is embedded here: geometry was independently created
in the project's established vehicle datum.

## Model contents

- Separate handed rolled C-section guides with real slit and return lips,
  offset static glass carriers, separate bored rollers and axes, end
  stops, pierced panel mounting feet and discrete washers/bolts/nuts.
- Distinct motor can, end cap, molded connector shell and short lead,
  reduction housing with recess, bored sleeve, output stub, cover with
  through holes and mounting foot. The motor internal drive is not
  confirmed by the source; no cable/spool/rack mechanism is asserted.
- The single central shoe and its insert replace the previous two estimated
  shoe locations. Exactly one shoe and one insert per door (the existing
  model files are reused); no duplicate pane or door panels in the full
  assembly. 16 canonical aliases for adjacent context across both sides.
- 34 new individual GLBs / 64 new physical instances. Combined local
  assembly: 80 instances / 48 distinct models / 70 overview instances.
  Each handed assembly: 40 instances / 28 models / 35 overview instances.
- Whole registry: 2,439 catalogue models, 5,433 physical instances,
  2,327 unique represented, 2,791 overview, 130 sections and 295 canonical
  aliases. The 1,534 mechanical preset is unchanged.

All shapes, dimensions, static placement and hardware are visual estimates,
not original Toyota CAD. Actual motor internals, transmission, wiring, travel,
window force, fastener specification and service fitment remain unverified.
The guide/carrier are modeled in the closed-glass reference pose only.
Confirm actual VIN and service data before any real repair.

## Verification

Regenerate with `blender -b --python model/parts/build_body_slide_regulator.py`
and `python model/parts/build_body_slide_regulator_assemblies.py`.
Actual triangle-mesh intersections are screened against other visible
reconstructed vehicle parts and the new regulator parts; ray probes check
the guide mouth, return lips, roller, attachment eye, existing stamp holes
and motor output recess/bore. Browser tests check separate inspection,
handedness, canonical aliases, assembled/exploded views, full vehicle
sections, mobile layout, offline reload and existing catalog/guides.
These are visual geometry checks, not mechanical or electrical tests.

![Regulator and existing glass](body-slide-regulator-rh-overview.png)
![Individual regulator components](body-slide-regulator-rh-exploded.png)
