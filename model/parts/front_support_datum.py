"""Provisional EXZ10 lower-front body datum, shared with existing front suspension.
All points in glTF millimetres (Y up), derived from educational assembly.
No measured chassis dimensions, clearances or load calculations."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
def flat():
 v=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
 return {i['id']:i for g in v['groups'] for i in g['instances']}
def pos(i):return tuple(x*1000 for x in i['position'])
I=flat()
PIVOTS={s:pos(I['frontarms/'+s+'/front-bushing']) for s in ('lh','rh')}
REAR={s:pos(I['frontarms/'+s+'/rear-bushing']) for s in ('lh','rh')}
BACK_BOLTS={s:[pos(I['frontarms/'+s+'/bracket-bolt-'+str(j)]) for j in (1,2)] for s in ('lh','rh')}
# Support member shape is approximate and coordinated to rear pivot/brace
# regions; centre lies rearward of the oil pan and above the existing bar.
SUPPORT_CENTRE_Y=-102
SUPPORT_CENTRE_Z=-314
L,R=REAR['lh'][0],REAR['rh'][0]
# Steering-rack mounting pads, provisional for subsequent rack modelling.
RACK_PADS=[(L+195,-56,-400),(R-125,-56,-400)]
# Two member attachment bolts listed in EXZ10 EPC (rather than EXZ15 four).
MEMBER_BOLTS=[(L-18,-110,-357),(R+18,-110,-357)]
# Shared OEM brace shape is placed on either side using its 3D transforms.
BRACE_POINTS={s:((REAR[s][0]+(48 if s=='lh' else -65),-103,-295),(PIVOTS[s][0]+(48 if s=='lh' else -65),-102,-108)) for s in ('lh','rh')}
# Engine underside covers attach to as-yet unmodelled radiator/side rails.
# Mount holes are explicit; panel positions are not measured.
COVER_HOLES={'lh':[(-610,-215,270),(-490,-215,80),(-410,-215,364),(-130,-215,345)],'rh':[(520,-215,270),(400,-215,80),(320,-215,364),(25,-215,345)]}
COVER_CLIP=(-75,-215,175)
def bl(v):return(v[0],-v[2],v[1])
