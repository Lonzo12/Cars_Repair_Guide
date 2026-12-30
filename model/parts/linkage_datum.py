"""Illustrative A244L linkage and ATF tube route; mm in gearbox local Blender coordinates.
Not installation, adjustment or routing instructions. The two radiator connection
points reuse the existing radiator_module visual datum, not a measured vehicle.
"""
# Manual shaft transverse axis passes from exterior toward the case interior.
# Rod terminal cam lies near the parking pawl; not verified with parking wheel.
park_rod_path=[(-252,-26,-45),(-244,-15,-40),(-242,0,-37),(-260,20,-14),(-300,46,14),(-332,64,38),(-349,70,46)]
# Illustrative Bowden cable ends near the throttle body and gearbox.
throttle_path=[(-240,-12,142),(-235,-6,183),(-226,18,236),(-210,45,292),(-180,87,352),(-124,120,395),(-64,142,425),(-5,157,432),(28,178,432),(41.5,198,432)]
# Tube starts at gearbox union. The flexible portion ends just below the original
# radiator cooler fittings at x world ±210, radiator world Y .125, Z .390.
# Engine world X origin is 204.5 mm ahead of the gearbox flange.
COOLER_ROUTES={
 'inlet':{'tube':[(-234,-78,100),(-234,-78,114),(-234,-84,124),(-220,-104,125),(-180,-143,111),(-128,-203,68),(-100,-230,24),(-82,-246,-16),(-65,-274,-57),(-56,-290,-79)],
          'hose':[(-60,-283,-69),(-56,-290,-79),(-48,-309,-106),(-34,-343,-115),(-14,-369,-117),(-5.5,-383,-116),(-5.5,-390,-114),(-5.5,-390,-98)]},
 'outlet':{'tube':[(-305,-70,91),(-305,-70,108),(-297,-77,122),(-246,-126,125),(-206,-165,111),(-154,-225,68),(-15,-280,15),(80,-308,-38),(166,-327,-83),(222,-329,-110)],
           'hose':[(211,-329,-105),(222,-329,-110),(255,-344,-117),(304,-361,-119),(369,-375,-120),(402,-387,-116),(414.5,-390,-114),(414.5,-390,-98)]},
}
