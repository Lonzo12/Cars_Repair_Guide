# B167 — HVAC air distribution case and rear floor fork

Original educational visual reconstruction for the first-generation 2000
Toyota Raum EXZ10 RHD, base separate-seat specification assumed, manual
climate control assumed (the actual VIN/trim is still unconfirmed).

## Evidence
* [EXZ10 EPC 8715 air duct parts list](https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/heating-air-conditioning-control-air-duct-17761886),
  [871273-D image](https://storage.megazip.ru/catalog/M/dd0/dd0f54840f906060b11716881b94f09b.png):
  87220-16050 early manual A/C (05/1997–12/1997, superseded);
  87220-16051 manual A/C from 12/1997; 87220-46010 separate auto A/C
  option from 05/1997. One selected physical assembly only, no duplicate
  alternate variant. 87215-46010 rear air duct No.3 (05/1997 onward).
  The separate branches 87212/87213, 87216/87217, 87238 and their
  fasteners remain a later batch.
* [Toyota used-car official catalog](https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/)
  and [Toyota GAZOO model history](https://gazoo.com/catalog/maker/TOYOTA/RAUM/199705/)
  distinguish the C-package with automatic A/C from the standard
  separate-seat model. Manual control is a selected educational
  configuration, not established for a user's VIN.
* [English/Russian workshop manual scanned page 155](https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=155),
  lower heater exploded view, item 5 (central air duct); page 154
  illustrates the separate control panel and blower/evaporator. It
  confirms a distinct rectangular molded duct case, not every internal
  port arrangement or mechanism. No exact donor photo of the selected
  distributor verified.

## Geometry
Two new original GLBs and two physical instances. 87220 is a single
connected six-mouth thin-wall housing with three open front duct joints
and short outlet extensions, upper reserved opening, matching lower
outlet to rear fork and heater-box opening. 87215 is one connected
hollow fork with a matching top inlet and two open lower outlets for
future 87212/87213. True welded topology, not overlapping sealed boxes.
The prior approximate B166 forward duct endpoints are carried through:
center, LH and RH case mouth centers at a 1.2 mm modeled separation
from the corresponding unchanged duct; lower mouth matches fork ring
vertex-for-vertex in transverse coordinates at 1.2 mm separation.
Duct arrangement/upper and heater connection shape are estimates based
on the diagram and current virtual clearances, not proof of actual
HVAC circuitry, damper operation, sealing, dimensions or fitment.
Do not include a full HVAC heater/AC/blower until separate 8712/8714
sources and variant are verified.

Local and mounted context; 8 shared aliases (four previous forward
ducts, three reinforcement pieces, main instrument panel); main panel
initially hidden for inspection. Mechanical preset and previous model
GLBs unchanged. No unsupported fastener count or duplicate model.

## Verification
Each model one connected closed manifold shell, zero degenerate or
self-intersecting triangles. Euler characteristics -8 (six mouths) and
-2 (three mouths) match the connected hollow junctions. 13 unique
canonical broadphase pairs including hidden parts; strict BVH zero
triangle intersections. Nine center ray probes pass actual openings;
nearest interior clearances positive, three front paired interfaces
and exact lower-fork matching ring verified. These values verify only
the educational mesh. Browser separate parts, isolate/explode, top,
heater side, driver-side, mounted context, RHD, mobile and offline.
