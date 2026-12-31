# EXZ10 centre sliding-door rails — original reconstructed geometry

The 1999–2002 EXZ10 2WD Japanese-market reference remains an educational
visualisation, not factory CAD or a validated maintenance procedure.
The [EXZ10 catalogue](https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-window-regulator-hinge-05-1997-9705)
lists centre rail assemblies 68303-46010 / 68304-46010, protectors
67857-46010 / 67858-46010, and centre hinge assemblies 68380-46010 /
68390-46010. The reconstructed internal pieces are **not** separately
identified original-equipment part numbers. The static rail path follows
the body contour from the [first-generation side photograph](https://www.drom.ru/reviews/toyota/raum/37879/)
and [2000 rear view](https://www.carjunction.com/car-detail/toyota-raum-2000-57229.html).
The approximate rail cross-section, dimensions, roller construction and
fasteners are not Toyota service specifications or load ratings.

## Model detail

- Both quarter stampings now have real longitudinal recesses and protector
  attachment bores; the fuel filler aperture, quarter windows and original
  common datum are preserved.
- 28 original individual GLBs: handed open C-section tracks with finite
  walls and lips, trim protectors, end buffers, mounting plates, formed arms,
  carriers, bored load wheels, separate hubs, shafts and washers, vertical
  guide rollers and support plates, and reusable fasteners.
- The rail centreline follows the curved quarter at approximately y=580 mm
  in the common datum. It remains above the filler lid. Rolling axes and
  contours are illustrative; models are posed closed, **not** animated
  functional slide/hinge or prescribed repair dimensions.
- Paired and handed assemblies include existing body quarter, door outer,
  inner stamping and reinforcement bracket as eight canonical context
  aliases. Each side has 20 new instances and 4 reused context instances.
  Close-up carrier detail assemblies hide the long rail to expose each
  small component. No duplicate physical door context is added.
- Registry totals: 2,343 catalogue models; 5,299 physical instances,
  2,231 unique represented parts, 2,657 overview instances, 124 sections,
  257 canonical aliases; the 1,534-instance mechanical preset is unchanged.

## Reproduction and verification

`RAIL_ONLY=1 blender -b --python model/parts/build_body_quarter.py`
regenerates only the existing quarter skins at their previous origins.
`blender -b --python model/parts/build_body_slide_rail.py` builds original
assets and coordinate metadata; `python model/parts/build_body_slide_rail_assemblies.py`
registers local assemblies. Strict Blender BVH and ray probes check the
recess, holes, actual rail channel, roller bores, quarter layout, and
adjacent sliding-door shell geometry. Browser checks load new assembly
instances and their canonical aliases with assembled/exploded views,
individual selection, right-hand drive datum, mobile/offline and full vehicle.
These checks are visual/software checks, never engineering fit, door motion
or safety verification.

![Rail installed](body-slide-rails-rh-installed.png)
![Carrier close-up](body-slide-rails-rh-carrier.png)
![Carrier exploded](body-slide-rails-rh-carrier-exploded.png)

Next: upper and lower rails/rollers, glazing, regulator, seals, trim and
remaining body/cabin assemblies. Confirm exact trim/VIN before inferring
factory fit.
