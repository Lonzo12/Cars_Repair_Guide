"""Educational rear body datum reconciliation, not measured chassis geometry.

Rear axle at Toyota published 2520 mm wheelbase; the previous fuel tank
intersected it. Underbody photos indicate a tank ahead of the rear beam and
exhaust crossing above the beam. Preserve the prior exterior fuel flap
coordinate while rerouting the separate tank's filler neck and lines.
"""
TANK_SHIFT=(60,0,435)
OLD_TANK_OFFSET=(-285,-81,-2770)
TANK_OFFSET=tuple(a+b for a,b in zip(OLD_TANK_OFFSET,TANK_SHIFT))
# Rotated 180 degrees about Y in common view: local x/z gain shift to keep
# filler cap at its prior world/body position.
def flap_local(p):return(p[0]+TANK_SHIFT[0],p[1],p[2]+TANK_SHIFT[2])
# Keep original lower hose and breathing port interfaces; climb and traverse
# rearward in the upper neck before meeting the unchanged body flap.
FILLER_UPPER=[(438,166,-138),(469,166,-138),(510,234,-158),(533,296,-116),(558,356,-22),(588,425,103),(620,495,208),(650,546,245),(660,566,245),(680,566,245),(693,566,245)]
CAP_SEAT_START=670
CAP_SEAT_END=693
CAP_SEAT_Y=566
CAP_SEAT_Z=245
# New protective shield/cover placements following this educational neck.
FILLER_SHIELD=(516,247,-200)
FILLER_PROTECTOR=(585,420,65)
FILLER_COVERS=[(490,200,-148,(0,0,-.5)),(570,380,27,(0,0,-.35))]
