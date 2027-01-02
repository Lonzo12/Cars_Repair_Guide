# B162 — instrument panel metal reinforcement, Toyota Raum EXZ10
Original educational models, 2000 RHD. The EPC establishes part identity and
general silhouette, not measured CAD, engineering strength or mounting fit.
No actual donor photo of this exact reinforcement was confirmed.

## Evidence
* [EXZ10 group 5501 part list and dates](https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772)
  and [550637-D](https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png).
  The upper image shows a long laterally stepped member, end flanges with
  mounting points, distinct tabs along the span and two separate bent braces.
* [Shared EXZ1# catalog](https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5501/illustration/550637D):
  one reinforcement, one each brace, one lower mounting bracket. This is
  not the user's specific vehicle by VIN.

## Geometry and assemblies
* 55330-46010 stepped hollow beam (2.1 mm illustrative wall thickness);
  genuine end annuli, lower and upper attachment tabs, welded-on return
  shelves and pierced end plates. The member is about 1250 mm wide in
  the existing common datum; tubing diameter, flange and tab geometry
  are estimated from the diagram and clearances.
* 55306-46010 and 55307-46010 distinct bent open stamped C-section braces;
  lower pierced feet, upper pierced flanges and two lateral tabs each.
  Lower modeled feet align with the previous illustrative two-hole floor
  bracket. Its actual year-specific mounting is not established, so no
  actual fit is claimed. The existing steering-column support is retained
  as context; its exact connection to the reinforcement is not established.
* 55381-46010 angled lower garnish mounting bracket with two openings.
* 90179-08040 flanged nut with through bore (6 illustrative instances);
  90183-05094 spring clip nut with actual open jaws and aligned hole.
* 90105-08120: reused the already registered asset for the same OEM bolt,
  with eight additional physical instances (four end, two upper brace,
  two lower brace), not eight new unique catalog parts. Exact hardware
  quantity, material, thread form, fastening and torque not asserted.

The previous 55378 glovebox bracket was not duplicated. Model was checked
against the previously created glovebox/dashboard/column, including hidden
candidates. New 6 unique assets, 19 physical instances including reused
bolts; 4 structural pieces in overview, hardware accessible in the section
or show-all. Separate frame (19/19) and mounted context (26/23 initial) with
seven shared aliases. No changes to the earlier GLBs.

## Verification
Welded mesh manifold, zero degenerates or self intersections; 106 canonical
broad-phase pairs (including hidden) and all current aggregate submesh pairs
checked for triangle intersections, none. Ray tests continuous through bore,
four end holes, two real open C channels, four brace plate mounting holes,
clip-nut hole and surrounding material. Brought end plate/brace tab
clearances inside the approximate datum; no assertion of real structural
connection to A-pillars or steering column. Browser isolate/explode, both
contexts, separate part views, RHD, mobile/offline and prior regression.
