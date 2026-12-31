"""EXZ10 rear axle local coordinates. Wheelbase and tread from catalogue;
all component dimensions/placements except explicitly sourced sizes illustrative."""
from pathlib import Path
import json,math
P=Path(__file__).resolve().parent
WHEELBASE=2520.0
REAR_TREAD=1395.0
FRONT_CENTRE=(-103.45,-68.3,-199.6)
REAR_ORIGIN=(FRONT_CENTRE[0],FRONT_CENTRE[1],FRONT_CENTRE[2]-WHEELBASE)
HUB_ROOT=685.0 # road wheel centres at +/-698 mm including nominal ET45
PIVOTS={s:(sg*565,30,420) for s,sg in [('lh',-1),('rh',1)]}
SHOCK_BASE={s:(sg*515,0,-155) for s,sg in [('lh',-1),('rh',1)]}
PAN_BEAM=(515,15,-76)
PAN_BODY=(-525,65,-76)
PAN_CENTRE=tuple((a+b)/2 for a,b in zip(PAN_BEAM,PAN_BODY))
PAN_HALF=math.dist(PAN_BEAM,PAN_BODY)/2
# All coordinates glTF Y up, Z toward front; beam origin at rear wheel axis.
def bl(v):return(v[0],-v[2],v[1])
