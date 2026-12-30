"""Illustrative common datum. Engine X across, Y up, Z vehicle-front.
Original vehicle display X toward tail, Y up, Z toward passenger side.
Not measured body/underfloor coordinates.
"""
from fuel_supply_datum import local_blender,smooth
ENGINE_TO_OLD_ORIGIN=(-1430,361,-106)
def old_vehicle(p):
 x,y,z=p;return (-1430-z,361+y,-106-x)
TANK_OFFSET=(-285,-81,-2770) # rotation Y=pi
EVAP_OFFSET=(-300,96,-329) # rotation Y=pi
def turn(p,off):
 x,y,z=p;return (off[0]-x,off[1]+y,off[2]-z)
# Existing tank module port centres; shared transform maps to provisional chassis.
TANK_FEED=turn((-139,125.2,-76),TANK_OFFSET)
TANK_RETURN=turn((-106,119.2,34),TANK_OFFSET)
TANK_VENT=turn((380,93,-40),TANK_OFFSET)
CANISTER_TANK_PORT=turn((204,54,121),EVAP_OFFSET)
FILTER_INLET=(-390,89.5,-300)
# Main and return steel lines routed side by side on estimated passenger side.
MAIN_REAR_HOSE=[(-146,44.2,-2698),(-146,44.2,-2655),(-146,44.2,-2600),(-146,44.2,-2560)]
MAIN_LINE=[(-146,44.2,-2565),(-146,44.2,-2520),(-196,27,-2460),(-295,-20,-2420),(-423,-110,-2360),(-520,-155,-2300),(-520,-155,-2050),(-520,-155,-1400),(-520,-155,-950),(-520,-155,-700),(-475,-140,-560),(-415,-100,-455),(-390,-50,-339),(-390,-41,-330)]
MAIN_FRONT_HOSE=[(-390,-45,-330),(-390,-17,-324),(-390,20,-310),(-390,50,-300),(-390,78,-300)]
RETURN_REAR_HOSE=[(-179,38.2,-2800),(-179,38.2,-2825),(-202,44,-2840),(-239,44,-2835),(-262,45,-2810),(-265,45,-2770)]
RETURN_LINE=[(-265,45,-2775),(-265,45,-2700),(-266,40,-2570),(-325,-8,-2460),(-450,-110,-2370),(-539,-155,-2300),(-539,-155,-2050),(-539,-155,-1400),(-539,-155,-950),(-539,-155,-700),(-493,-136,-560),(-438,-97,-455),(-420,-25,-390),(-420,5,-382)]
RETURN_FRONT_HOSE=[(-420,0,-385),(-420,30,-385),(-408,71,-370),(-365,96,-335),(-330,104,-285),(-304,110,-263)]
VENT_REAR_HOSE=[(-662,12,-2734),(-680,20,-2745),(-660,35,-2760),(-620,40,-2780),(-570,40,-2780)]
VENT_LINE=[(-575,40,-2780),(-480,40,-2780),(-445,40,-2740),(-445,40,-2600),(-445,40,-2500),(-500,-80,-2400),(-558,-155,-2300),(-558,-155,-2050),(-558,-155,-1400),(-558,-155,-950),(-558,-155,-700),(-565,-115,-595),(-585,-30,-514),(-585,5,-514)]
VENT_FRONT_HOSE=[(-585,0,-514),(-585,40,-513),(-590,95,-500),(-589,155,-475),(-565,180,-450),(-530,180,-450),(-504,173,-450),(-504,145,-450)]
# Two separate OE covers; visual mounting locations are not measurements.
PROTECTORS=[(-539,-155,-1850,900),(-539,-155,-1050,700)]
# Three tube-support positions between the guards, one set repeated physically.
SUPPORTS=[(-539,-155,z) for z in [-2180,-1850,-1480,-1110,-800]]
