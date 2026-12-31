# EXZ10 rear sliding-door glazing — original teaching reconstruction

The [EXZ10 rear door catalogue](https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-9705)
identifies main movable glass 68103/68104-46020/30, fixed narrow panes
68123/68124-46020/30, run/door weatherstrip references 68142/68152 and
67871/67872. The [first-generation exterior photograph](https://www.drom.ru/reviews/toyota/raum/37879/)
shows the two adjacent panes in each sliding door. All actual reconstructed
geometry is original, educational and approximately fitted to the project
datum. Glass thickness of 3.5 mm, tint, shape, weatherstrip profile, shoe
shape and attachment positions are estimates, not Toyota manufacturing
drawings or fitment specifications. Real window motion, sealing, strength
and factory trim are not verified. Confirm vehicle VIN for real fit.

## Detail

- Two finite-thickness curved panes on **each** side: main movable glass
  that enters the existing lower window through-slot; smaller fixed rear
  pane next to the separate division guide.
- Distinct open U-section front/top flocked glass run, division insert and
  closed fixed-glass gasket; separate exterior/interior belt profiles;
  continuously hollow perimeter door weatherstrip.
- Two separate support shoes and two resilient inserts per door, with real
  mounting bores for a future regulator. The supports are positioned at
  the glass edge, neither fixed-size real service dimensions nor an
  operational window regulator.
- 18 distinct new GLBs / 24 physical instances. 14 canonical aliases reuse
  existing outer and inner stampings, window frame, belt reinforcement,
  division and lower glass guides. Combined local view 38 instances /
  32 unique / 28 overview; handed views 19 / 17 / 14.
- Whole registry: 2,405 catalogue models, 5,373 physical instances,
  2,293 unique represented models, 2,731 overview instances, 128 sections,
  279 canonical aliases. The 1,534 mechanical-preset count is unchanged.

`blender -b --python model/parts/build_body_slide_glazing.py` exports
original GLBs and positions; `python model/parts/build_body_slide_glazing_assemblies.py`
registers the handed and combined assemblies. Ray probes verify pane
thickness, real lower frame aperture, open guide/gasket and support bores,
and hollow perimeter weatherstrip. Actual triangle BVH checks test new
parts and existing adjoining structure. Browser checks verify separate
selection, physical alias identity, exploded/installed views, whole
vehicle, catalogue, mobile, offline and the old guides.

![Glazing installed](body-slide-glazing-rh-installed.png)
![Separate glass and seals](body-slide-glazing-rh-exploded.png)

Next: rear sliding door window regulators and motors, exterior handles,
interior trim, tailgate and remaining cabin/body systems.
