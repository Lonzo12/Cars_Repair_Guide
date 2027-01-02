# B166 — front heater-to-register air ducts, Toyota Raum EXZ10

Original educational visual reconstruction, first-generation 2000 RHD
EXZ10; approximate fit to the existing model and not a factory CAD drawing.
The four ducts are distinct physical catalog entries, with genuine open
ends and three separate incompletely connected center/HVAC branches.
No dimensions, pressure, airflow, sealing, exact routing or real mounting
are established by the source diagrams.

## Evidence
* [EXZ10 EPC heater air ducts](https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/heating-air-conditioning-control-air-duct-17761886),
  [871273-D](https://storage.megazip.ru/catalog/M/dd0/dd0f54840f906060b11716881b94f09b.png):
  55835-46010 center two-outlet duct, 55843-46010 right end adaptor,
  55844-46010 right branch, 55845-46010 left long branch. The 55844-46010
  entry applies 05/1997–04/2002; 46011 is replacement/later version,
  not an extra physical piece. Separate 87220 distributor and rear
  floor/defroster duct parts are not incorrectly counted as these ducts.
  Diagram calls 93567-55016 (2 center fasteners), 93568-15014 (3 left
  branch, 1 right adaptor) and black push clip 90467-07041-C0.
* [EXZ10 catalog mirror](https://xparts.kbsr.co.jp/chassis/EXZ10/heating-air-conditioning-control-air-duct-05-1997-air-duct-9705).
* [Toyota black retaining clip](https://autoparts.toyota.com/products/product/clip-9046707041c0),
  [actual OEM-part photograph](https://www.toyotapartsdeal.com/resources/encry/actual-picture/tpd/large/5d1c90e7772b0d55e58465201f73393d/cc25e94323f2539dd6c9320edab53641.jpg)
  supports black flanged split retaining shape with protruding central pin.
  The geometry and dimensions remain illustrative; the pin has no
  independently confirmed OEM number.
* The preceding B165 original register sockets provide the explicit
  attachment datum; no donor photograph of the exact four duct shapes
  was verified, so the EPC silhouettes and virtual clearances informed
  the bent paths and cross sections.

## Geometry
Six new original GLBs, 12 physical instances including six reused screws.
Four main ducts: continuous hollow one-piece center Y manifold (two
outlets and one inlet), molded right adaptor and right long branch with
matching open joint, long molded left branch. Real tapered shell
thickness, open rectangular mouths, welded junction topology (not
opaque boxes); the existing left/right dashboard apertures remain
educational estimates. All three free inlets are deliberately separate
from the as-yet-unmodeled 87220 distribution unit. Seven modeled mount
bores in the duct ears; six screw instances reuse exact prior reference
assets instead of creating duplicate part numbers. Black clip body has
real annular flange and quadrants separated by slots; its pin is shown
separately, both in current inspection position. Real retention/push
motion and screw thread/fit not asserted.
Mounted context shares three forward register housings, crossbeam and
main panel (the latter initially hidden so internal ducting is visible).
Four visible overview additions; eight hardware pieces optional; prior
GLBs unmodified. Mechanical preset remains unchanged.

## Validation
All six new original models and reused hardware inspected for closed
manifold/welded topology, zero degenerates and self intersections; 73
canonical broadphase pairs including hidden components and all within
aggregate pairs, zero triangle intersections. Central junction is a
single welded shell with three open mouths. Ray probes actual register
socket centers, center inlet, right adaptor/branch joint on both
sides, LH and RH remaining inlet, seven attachment bores, push clip
throat and flange. The RH illustrative bend is steep and nearest
interior wall clearance is about 3.95 mm on its centerline; no flow or
actual fit claimed. Browser isolate/explode, mounted RHD, top and
driver views, individual GLB, mobile and offline checked.
