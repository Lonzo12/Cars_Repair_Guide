"""Re-export only the canonical temporary-spare carrier and the new
cover clamp; preserve origin and all other floor/cover assets."""
from pathlib import Path
import json,os
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0])
exec((P/'spare_carrier_geometry.py').read_text())
save('spare-clamp-screw',spare_carrier_objects(),origin=(0,161.25,-3075))
save('spare-cover-clamp',spare_cover_clamp_objects(),origin=(0,286.45,-3075))
assert positions['spare-clamp-screw']==json.loads((P/'body_floor_positions.json').read_text())['spare-clamp-screw']
(P/'spare_carrier_positions.json').write_text(json.dumps(positions,indent=2)+'\n')
print('SPARE_CARRIER_RECONSTRUCTION',positions)
