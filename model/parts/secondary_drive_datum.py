"""Illustrative 4PK1100 layout for Toyota Raum EXZ10 with A/C.

Manual p.24 shows the PS pump above crankshaft and the A/C to the other
side of generator/water pump. Here +Z is engine exhaust/front, -Z intake/
rear. Chosen design centres are not measurements; radial dimensions and
the 1100 mm path are educational visual estimates from the existing models.
"""
import math
# Counter-clockwise Y/Z order. Negative Z is opposite the 4PK820 loop.
# AC lateral clearance is increased relative to the not-to-scale manual
# sketch to avoid the previously modelled sump/castings at rearward X.
SECONDARY_BASE=((0,0,56),(-6,-230,55),(245,-140,45))
SECONDARY_LENGTH=1100.0
SECONDARY_X=.289
SECONDARY_FACE_X=.294
PRIMARY_X=.263
TIMING_X=.229
SHORTBLOCK_PRIMARY_X=.247
MANUAL='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=24'
def angles(w):
 return [math.atan2(w[(j+1)%len(w)][1]-z,w[(j+1)%len(w)][0]-y)-math.acos((r-w[(j+1)%len(w)][2])/math.hypot(w[(j+1)%len(w)][0]-y,w[(j+1)%len(w)][1]-z)) for j,(y,z,r) in enumerate(w)]
def length(w):
 a=angles(w)
 return sum(math.sqrt((w[(j+1)%len(w)][0]-y)**2+(w[(j+1)%len(w)][1]-z)**2-(r-w[(j+1)%len(w)][2])**2)+r*((a[j]-a[j-1])%math.tau) for j,(y,z,r) in enumerate(w))
def solve():
 lo,hi=.55,1.8
 for _ in range(70):
  s=(lo+hi)/2
  if length([(y*s,z*s,r) for y,z,r in SECONDARY_BASE])<SECONDARY_LENGTH:lo=s
  else:hi=s
 s=(lo+hi)/2;w=[(y*s,z*s,r) for y,z,r in SECONDARY_BASE]
 assert abs(length(w)-SECONDARY_LENGTH)<1e-6
 return w
def centres():
 return [(0,round(y/1000,8),round(z/1000,8)) for y,z,r in solve()]
def secondary_profile():
 # Pressed open cup, 4 actual PK grooves; nominal width 14.24 mm.
 # Back of flange at -10, outer mounting face x=+5.
 p=[(14.2,-10),(33,-10),(37,-8.5),(52,-10),(56,-9),(56,-7.12)]
 for j in range(4):
  x=-7.12+j*3.56
  p.extend([(56,x+.35),(53,x+1.05),(53,x+2.51),(56,x+3.21),(56,x+3.56)])
 p.extend([(56,9),(51,10),(42,8),(35,5),(14.2,5)])
 return p
