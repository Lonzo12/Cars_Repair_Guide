"""Verify real visual openings, cast grooves, plate bores and mesh media."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-vb-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1)):
 o=Vector([v*.001 for v in p]);u=Vector(d).normalized();q=[]
 for ob in objs:
  inv=ob.matrix_world.inverted();hit,loc,_,_=ob.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:q.append(tuple((ob.matrix_world@loc)*1000))
 return sorted(q,key=lambda v:sum((v[k]-p[k])**2 for k in range(3)))
B=[(-85,-35),(-70,-48),(-36,-56),(-8,-56),(26,-56),(64,-45),(83,-30),(86,23),(72,46),(35,48),(-5,45),(-42,43),(-80,36),(-63,-9),(-30,13),(6,-17),(35,15),(65,5)]
for nm in ('separator','gasket-upper','gasket-lower'):
 o=load(nm)
 for x,y in B:assert not hits(o,(x,y,-15)),(nm,x,y)
 for x,y in [(-54,-30),(-5,-26),(47,-25),(-20,28),(43,30)]:assert not hits(o,(x,y,-15)),(nm,x,y)
 assert hits(o,(0,0,-15)),nm
up=load('upper-body')
# Genuine shallow grooves in opposing faces; compare channel centre and
# adjacent solid region. Schematic channels, not actual hydraulic paths.
u=hits(up,(-65,-27,-12));assert u and 1.5<u[0][2]<4.5,u
for y in [-21,0,26]:
 h=hits(up,(-110,y,12),(1,0,0));assert not h or h[0][0]>-83,(y,h)
low=load('lower-body');l=hits(low,(-68,-25,15),(0,0,-1));assert l and -8<l[0][2]<-4,l
# Round filter outlet and lower cover opening overlap real feed socket.
top=load('strainer-top');assert not hits(top,(47,-6,-45))
for x,y in [(-75,22),(62,-22),(64,26)]:assert not hits(top,(x,y,-45))
bot=load('strainer-bottom');assert not hits(bot,(-13,9,-45));assert hits(bot,(30,30,-45))
grid=load('strainer-mesh');assert len(grid)==66
g=load('strainer-gasket');assert not hits(g,(0,0,-5)) and hits(g,(19,0,-5))
lc=load('lower-cover');assert not hits(lc,(47,-6,-35))
low=load('lower-body');h=hits(low,(47,-6,-34));assert h and h[0][2]>-18,h
for n in ['acc-cover','acc-cover-gasket']:
 o=load(n)
 for x in [-51,-17,17,51]:assert not hits(o,(x,0,-10)),(n,x)
for n in ['line-pressure-strainer','throttle-strainer']:
 o=load(n);assert len(o)>30 and not hits(o,(0,0,-5))
print('A244L_VALVE_CORE_GEOMETRY_PASS: cast grooves, plate bores, feed socket, real screen window and separate mesh wires')
