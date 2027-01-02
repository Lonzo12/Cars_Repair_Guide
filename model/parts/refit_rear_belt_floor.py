"""Re-export only the changed center side plates with exact registered origins."""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_body_floor.py').read_text()
exec(h[:h.index('# Front passenger foot wells')])
exec(h[h.index('def center_base('):h.index("q=panel('center_floor.integral_stamped_panel'")])
old=json.loads((P/'body_floor_positions.json').read_text())
s=h[h.index("for side,sg in [('lh',-1),('rh',1)]:\n def r(z):"):h.index('# Rear load floor')]
s=s.replace("save('center-side-'+side,[q])","save('center-side-'+side,[q],[(old['center-side-'+side][0]*1000-CX),old['center-side-'+side][1]*1000,old['center-side-'+side][2]*1000])")
exec(s)
assert all(positions[n]==old[n] for n in positions),(positions,old)
print('REAR_BELT_FLOOR_REFIT',positions)
