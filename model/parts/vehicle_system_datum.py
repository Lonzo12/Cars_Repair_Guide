"""Illustrative common datum. Engine X across, Y up, Z vehicle-front.
Original vehicle display X toward tail, Y up, Z toward passenger side.
Not measured body/underfloor coordinates.
"""
from fuel_supply_datum import local_blender,smooth
ENGINE_TO_OLD_ORIGIN=(-1430,361,-106)
def old_vehicle(p):
 x,y,z=p;return (-1430-z,361+y,-106-x)
from rear_body_datum import TANK_OFFSET # rotation Y=pi, tank ahead of rear axle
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
MAIN_REAR_HOSE=[(-86, 44.2, -2263), (-86, 44.2, -2210), (-86, 44.2, -2165), (-86, 44.2, -2125)]
MAIN_LINE=[(-86, 44.2, -2130), (-86, 44.2, -2070), (-150, 37, -2040), (-275, -25, -2010), (-415, -120, -1980), (-520, -155, -1935), (-520, -155, -1850), (-520, -155, -1400), (-520, -155, -950), (-520, -155, -700), (-475, -140, -560), (-415, -100, -455), (-390, -50, -339), (-390, -41, -330)]
MAIN_FRONT_HOSE=[(-390,-45,-330),(-390,-17,-324),(-390,20,-310),(-390,50,-300),(-390,78,-300)]
RETURN_REAR_HOSE=[(-119, 38.2, -2365), (-119, 38.2, -2390), (-142, 44, -2405), (-179, 44, -2400), (-205, 45, -2375), (-205, 45, -2355), (-205, 45, -2335)]
RETURN_LINE=[(-205, 45, -2340), (-205, 45, -2240), (-205, 45, -2110), (-225, 39, -2060), (-350, -15, -2020), (-460, -95, -1990), (-539, -155, -1940), (-539, -155, -1850), (-539, -155, -1400), (-539, -155, -950), (-539, -155, -700), (-493, -136, -560), (-438, -97, -480), (-435, -65, -452), (-425, 15, -445), (-420, 20, -425), (-420, 5, -382)]
RETURN_FRONT_HOSE=[(-420,0,-385),(-420,30,-385),(-408,71,-370),(-365,96,-335),(-330,104,-285),(-304,110,-263)]
VENT_REAR_HOSE=[(-602, 12, -2299), (-620, 20, -2310), (-600, 35, -2325), (-560, 40, -2345), (-510, 40, -2345)]
VENT_LINE=[(-515, 40, -2345), (-437, 46, -2310), (-392, 49, -2250), (-393, 50, -2140), (-465, 38, -2060), (-525, -35, -2020), (-558, -155, -1945), (-558, -155, -1850), (-558, -155, -1400), (-558, -155, -950), (-558, -155, -700), (-565, -115, -595), (-585, -30, -514), (-585, 5, -514)]
VENT_FRONT_HOSE=[(-585,0,-514),(-585,40,-513),(-570,90,-517),(-545,145,-510),(-545,180,-480),(-530,180,-450),(-504,173,-450),(-504,145,-450)]
# Two separate OE covers; visual mounting locations are not measurements.
PROTECTORS=[(-539, -155, -1655, 500), (-539, -155, -1050, 700)]
# Three tube-support positions between the guards, one set repeated physically.
SUPPORTS=[(-539,-155,z) for z in [-1870,-1650,-1440,-1110,-800]]
