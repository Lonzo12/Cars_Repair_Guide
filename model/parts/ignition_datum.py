"""Shared illustrative 5E-FE DIS-2 mounting/route coordinates in glTF mm.
Actual topology from Raum manual p35/69; positions are not measured OEM.
"""
from math import pi
PLUG_X=[132,44,-44,-132] # cylinder 1 at timing-belt end (+X)
PLUG_SEAT_Y=230
BOOT_Y=382
BRACKET=(-275,310.4,15)
COIL_Y=312
COILS={'14':(-275,COIL_Y,64),'23':(-275,COIL_Y,-34)}
TOWERS=[(-275,382,80),(-275,382,-50),(-275,382,-18),(-275,382,48)]
# cable ends at 398+12=410, sleeve wraps the visual tower.
COIL_END_Y=398
# The three-way retainer at x=-90 shares the three farthest wires.
ROUTES=[
 [(132,396,0),(115,413,24),(72,421,39),(0,416,42),(-55,397,39),(-75,389,39),(-90,389,39),(-105,389,39),(-145,410,50),(-175,429,65),(-190,429,65),(-205,429,65),(-247,416,80),(-275,410,80)],
 [(44,396,0),(28,411,12),(0,416,25),(-45,403,25),(-75,389,25),(-90,389,25),(-105,389,25),(-135,440,10),(-160,441,-34),(-190,438,-50),(-244,419,-50),(-275,410,-50)],
 [(-44,396,0),(-58,402,11),(-75,389,11),(-90,389,11),(-105,389,11),(-135,414,-3),(-174,428,-18),(-214,427,-18),(-246,416,-18),(-275,410,-18)],
 [(-132,396,0),(-150,413,26),(-175,429,51),(-190,429,51),(-205,429,51),(-247,419,48),(-275,410,48)]
]
MOUNT_HOLES=(-87,-11,11,87) # +/-49 mm coil centers, +/-38mm feet
HEAD_HOLES=(-65,0,65)
def local_blender(p,n):
    return (p[0]-PLUG_X[n-1],-p[2],p[1]-BOOT_Y)
def smooth(points,samples=9):
    """Catmull-Rom interpolation; exact endpoints, no invented CAD accuracy."""
    out=[]
    for i in range(len(points)-1):
        a=points[max(0,i-1)];b=points[i];c=points[i+1];d=points[min(len(points)-1,i+2)]
        for j in range(samples):
            t=j/samples
            out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in range(3)))
    return out+[points[-1]]
