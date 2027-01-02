# B160 — EXZ10 instrument panel (2000, RHD, Type F estimate)
This is an original educational reconstruction, not factory CAD or a measured
mounting design. EPC [550637-D](https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png),
[model/date and part numbers](https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772),
and [2000 cabin reference](https://www.picknbuy24.com/photo/00/00/89/66/05/02_l3.jpg)
establish the shape, right-side meter, central radio/vents/control stack,
passenger glove door and SRS module. The picture has an aftermarket radio;
only the opening and finish-panel geometry are modeled here. No factory
measurements, trim codes for a specific VIN, SRS operation or fit verified.

* 55301-46010-B1: original one-piece curved thin moulded main dashboard,
  variable profile and integral cluster crown with twelve genuine apertures
  (instrument cluster, audio, center vents, heater, glovebox, passenger SRS,
  two side vents, two long defrost nozzles, two side defrost vents).
* 55411-46011: separate curved open cluster finish bezel, graphite material.
* 55412-46010: separate open central finish bezel, standard non-navigation.
  Navigation and wood trim variants not silently mixed into this assembly.

Approximate common local datum, positive X before RHD presentation reflection.
Original shell profile stations and rounded constrained triangulation in
unfolded X/S coordinates in `build_instrument_panel.py`; thickness about
3.2 mm, original procedural fine grain, estimated socket clearances.
Existing wheel, covers, glazing, pillar trim and firewall are aliased, not
re-instantiated in the full physical layout. This is not the already-modeled
steel firewall. The dashboard appears in exterior/body default overview,
not the mechanical preset. There is no claim that real attachment,
ducts, seals or exact fit have been established. Mounting support,
driver knee trim, glovebox, vents, meter, centre controls and wiring remain.

Validation: 3 watertight welded imported meshes, no degenerates or self
intersections, 37 canonical triangle-pair broad-phase candidates, no triangle
intersections, 12 shell openings and 2 bezel openings verified by normal-ray
tests. Separate views and assembly explode; mounted RHD view; context toggles,
mobile and offline; previous steering/firewall and vehicle browser regressions.
