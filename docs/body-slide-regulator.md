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

## Photo-informed refinement
The [actual removed 2002 EXZ15 left rear regulator, 69840-46010](https://ap25.ru/zapchasti/product-steklopodyemnik-toyota-raum-exz15-5e-fe-art-a16-139297/)
has the same rear regulator reference listed for EXZ10 in the EPC. Its
photographs show a bowed metal guide, grooved rollers and cable/drum
assembly, polymer trolley, rounded rectangular angled motor can and dark
cable sheath with pale/yellow ends. A [February 2000 GF-EXZ10 used-part
listing](https://store.shopping.yahoo.co.jp/hrk-j-parts/000004801213420.html)
identifies the LH Denso motor 85720-46010 / 062100-8620 and a two-position
connector. A used RH 1998 EXZ10 motor listing identifies 85710-46010;
neither listing is a factory service specification. These first-generation
photos are references for original modeled parts; actual internal winding,
tooth count, cable construction, electrical ratings and installed
dimensions remain unverified.

## Model contents

- Separate handed slightly bowed rolled C-section guides with real slit and return lips,
  offset static glass carriers, separate bored rollers and axes, end
  stops, pierced panel mounting feet and discrete washers/bolts/nuts.
- Distinct motor can, end cap, molded connector shell and short lead,
  reduction housing with recess, bored sleeve, output stub, cover with
  through holes and mounting foot. The motor can is a rounded rectangular
  hollow shell angled toward the rear, with separate end cap.
- Both upper and lower sheaves, axles/thrust washers, pierced fork cheeks,
  distinct nylon carriage insert and cable end blocks, two independent
  steel cable paths, hollow flexible jackets with separate yellow end
  ferrules. An annular drum housing has real cable exit slots, a separate
  double-grooved illustrative spool, round cover and central bush.
  All cable routes are a static estimated visualization, not a validated
  or simulated mechanism.
- The single central shoe and its insert replace the previous two estimated
  shoe locations. Exactly one shoe and one insert per door (the existing
  model files are reused); no duplicate pane or door panels in the full
  assembly. 16 canonical aliases for adjacent context across both sides.
- 67 regulator GLBs / 110 physical instances (33 new GLBs and 46 new
  physical instances in the cable package). Combined local assembly: 126
  instances / 81 distinct models / 116 overview instances. Each handed
  assembly: 63 instances / 46 models / 58 overview instances.
- Whole registry: 2,472 catalogue models, 5,479 physical instances,
  2,360 unique represented, 2,837 overview, 130 sections and 295 canonical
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
motor output recess/bore, actual pulley bores and grooves, separate drum
grooves and exit slots, real hollow cable jacket lumen and motor can cavity. Browser tests check separate inspection,
handedness, canonical aliases, assembled/exploded views, full vehicle
sections, mobile layout, offline reload and existing catalog/guides.
These are visual geometry checks, not mechanical or electrical tests.

![Regulator and existing glass](body-slide-regulator-rh-overview.png)
![Individual regulator components](body-slide-regulator-rh-exploded.png)

![Isolated cable drive](body-slide-regulator-rh-cable.png)
