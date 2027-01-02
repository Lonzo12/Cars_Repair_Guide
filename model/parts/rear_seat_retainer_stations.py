"""Illustrative stations for the EPC's rear cover clips; not measured OEM locations."""
def stations(side,W):
 fw=W-56
 a=[(f'edge-{sg}-{s}',sg*fw,s,'cover-clip',3.85) for sg in (-1,1) for s in ((210,350) if side=='rh' else (205,300,390))]
 if side=='rh':a.append(('top',0,483,'cover-clip',3.85))
 a.extend((f'lower-{sg}',sg*fw,132,'lower-clip',4.25) for sg in (-1,1))
 return a
