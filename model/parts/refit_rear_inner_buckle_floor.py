"""Only re-export center pan with its canonical registered origin."""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_body_floor.py').read_text()
exec(h[:h.index('# Front passenger foot wells')])
old=json.loads((P/'body_floor_positions.json').read_text())
s=h[h.index('def center_base('):h.index("for side,sg in [('lh',-1),('rh',1)]:\n def r(z):")]
s=s.replace("save('center-pan',[q])","save('center-pan',[q],[(old['center-pan'][0]*1000-CX),old['center-pan'][1]*1000,old['center-pan'][2]*1000])")
exec(s)
assert positions['center-pan']==old['center-pan']
print('REAR_INNER_BUCKLE_FLOOR_REFIT',positions)
