"""Approximate common datum for EXZ10 front lower suspension.
Derived from existing educational wheel-end placements, not measured."""
from pathlib import Path
import json,math
from math import sin,cos
P=Path(__file__).resolve().parent
def mat(a):
 x,y,z=a;cx,sx=cos(x),sin(x);cy,sy=cos(y),sin(y);cz,sz=cos(z),sin(z)
 return [[cy*cz,-cy*sz,sy],[cx*sz+sx*sy*cz,cx*cz-sx*sy*sz,-sx*cy],[sx*sz-cx*sy*cz,sx*cz+cx*sy*sz,cx*cy]]
def vec(M,v):return tuple(sum(a*b for a,b in zip(r,v)) for r in M)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def gl(v):return (v[0],v[2],-v[1])
def bl(v):return(v[0],-v[2],v[1])
def wheel_targets():
 d=json.loads((P/'transmission_layouts.json').read_text())
 a=next(x for x in d['assemblies'] if x['id']=='front_wheel_ends')
 return {i['id'].split('/')[0]:i for g in a['groups'] for i in g['instances'] if i['id'].endswith('/knuckle')}
BALL=(-18.5,0,-74)
# wheel-local Blender, reflected front/rear signs for the two handed arms
def link_hole(side):return (-100,(1 if side=='rh' else -1)*32,-88)
def world_arm_point(side,xyz):
 a=wheel_targets()[side]
 return add(tuple(1000*x for x in a['position']),vec(mat(a['rotation']),gl(xyz)))
# Eye of bar near each suspension arm; bar and vertical link aligned.
LINKS={s:world_arm_point(s,link_hole(s)) for s in ('lh','rh')}
EYES={s:add(v,(0,65,0)) for s,v in LINKS.items()}
# Middle bar placed rearwards from hubs, below powertrain, in common datum.
# Bushing stations lie on actual straight portion of the reconstructed bar.
BAR_CENTRE_Y=-145
BAR_CENTRE_Z=-330
BX=(-360,170)
