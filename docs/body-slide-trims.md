# Rear sliding-door trim — Toyota Raum EXZ10 (B101)

Original educational reconstruction, not factory CAD. The 2000 Japanese model has handed sliding-door trim panels under the glass. The trim variant, fasteners, relief contours and dimensions are estimated; check the VIN and genuine part before service.

## References

- [EXZ10 rear door panel and glass EPC](https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-08-2002-9705-0208): trim 67630/67640-46030-B2 and retainers 67771-12050, 90467-10161.
- [Partsouq 1999 EXZ15 rear-door trim](https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/6705/illustration/670682B): five plus one clip positions.
- [Photographs of 2000 EXZ15 FC10 trim](https://baza.drom.ru/g18551550331.html): dark molded card, single asymmetric dark cloth insert, handle hole and separate single-switch aperture. The original procedural weave does not use photographic pixels.
- [EXZ10 switch EPC](https://xparts.kbsr.co.jp/chassis/EXZ10/switch-relay-computer-05-1997-front-rear-door-roof-9705): rear single switch 84810-10020-B7, to be represented separately in a later assembly.

## Geometry and integration

Eight new separately selectable models (three handed pairs, one common retainer and one common felt pad), 30 physical instances. Each card has an integrated molded return, sculpted packaging relief, genuine handle and switch openings, recessed upholstery seat and hollow retaining bosses. The soft backing and patterned cloth are separable. Six retaining bosses align with existing metal apertures per side. The window switch is not yet present; its 28 × 45 mm rounded opening is at common datum Y552/Z−1808 mm. Local relief avoids the already modeled window regulator and LH fuel filler shield; this is visual clearance, not measured production packaging. No unrelated front-door armrest, speaker or map pocket is invented.

The two handed assemblies and pair preserve the previously modeled inner metal skins, belt seal and handle assemblies as 22 canonical aliases, not duplicate physical objects. The RHD presentation mirrors the common datum once. Exploded view separates the panel, backing and cloth vertically so that all three layers can be inspected.

## Checks

Reproduction: build_body_slide_trim.py and build_body_slide_trim_assemblies.py in model/parts. Geometry tests verify openings, layers, bosses, matching apertures and installed mesh nonintersection against prior geometry. Dist meshopt packing preserves decoded geometry; views and browser tests cover handed part selection, contexts, explode, mobile layout and offline operation.

Catalogue: 2,565 models, 5,713 physical instances, 140 sections.
