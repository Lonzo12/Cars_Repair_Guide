"""Illustrative EXZ10 fuel supply datums in glTF mm; NOT measured routing."""
FILTER=(-390,150,-300)
RAIL=(0,323,-115)
DAMPER=(-171.2,323,-115)
BANJO_TOP=(0,55.2,0)
BANJO_RAIL=(232,173,185) # global [-158,323,-115] relative to filter
# Body of flexible hose between crimp fittings, exact ends coincide with eyes.
HOSE_PATH=[(17,55.2,0),(39,63,17),(75,92,38),(120,128,62),(163,135,91),(202,133,130),(229,169,155),(232,173,168)]
def local_blender(v):return (v[0],-v[2],v[1])
def smooth(pts,n=10):
    out=[]
    for i in range(len(pts)-1):
        a=pts[max(0,i-1)];b=pts[i];c=pts[i+1];d=pts[min(len(pts)-1,i+2)]
        for j in range(n):
            t=j/n
            out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in range(3)))
    return out+[pts[-1]]
