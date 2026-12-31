"""Provisional visual routing, common glTF millimetres. No hydraulic circuit
function, connection truth or repair dimensions are implied. The third
master outlet's actual routing is unresolved; tubes 3 and 8 remain detached.
"""
import json
from pathlib import Path
from front_arm_datum import mat
P=Path(__file__).resolve().parent
V=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
I={i['id']:i for g in V['groups'] for i in g['instances']}
def apply(id,p):
 i=I[id];R=mat(i['rotation'])
 return tuple(round(1000*i['position'][k]+sum(a*b for a,b in zip(R[k],p)),3) for k in range(3))
MASTER=[apply('bay-hydraulics/master/body',p) for p in [(150,32.5,0),(31,0,28.5),(84,0,28.5)]]
ABS=[apply('bay-abs-modulator/body',(x,39,-y)) for x in (-22,0,22) for y in (-21,21)]
FRONT_SEATS={s:apply('frontbrakes/'+s+'/body',(-87,-10,-sg*10)) for s,sg in [('lh',-1),('rh',1)]}
FRONT_EYES={s:apply('frontbrakes/'+s+'/body',(-96,-10,-sg*10)) for s,sg in [('lh',-1),('rh',1)]}
REAR_SEATS={s:apply('rearbrakes/'+s+'/cylinder',(-19.5,0,-sg*6)) for s,sg in [('lh',-1),('rh',1)]}
PVALVE=(450,20,-550)
P_PORT=[(450,44,-538),(450,44,-562),(424,16,-550),(476,16,-550)]
UNION_RH=(435,135,-55);UNION_LH=(-625,140,-160)
def upper(p):return (p[0],p[1]+12,p[2])
def lower(p):return (p[0],p[1]-12,p[2])
FRONT_ROUTES={
 'front-tube-1':[MASTER[0],(430,443,-378),(449,465,-345),(473,482,-265),(480,482,-110),(486,391,36),(508,340,181),(508,291,181),ABS[0]],
 'front-tube-2':[MASTER[1],(375,380,-497.5),(366,410,-490),(369,470,-462),(369,490,-385),(389,485,-330),(449,495,-280),(462,495,-110),(478,385,30),(508,320,139),(508,292,139),ABS[1]],
 'front-tube-3':[MASTER[2],(370,380,-444.5),(365,414,-420),(387,454,-381),(437,470,-290),(466,460,-200),(491,435,-100),(510,390,0)],
 'front-tube-4':[ABS[2],(530,293,181),(549,317,170),(540,310,110),(470,280,45),(435,220,-45),upper(UNION_RH)],
 'front-tube-5':[ABS[3],(530,293,139),(519,328,130),(507,398,70),(455,455,-10),(300,470,-34),(0,474,-40),(-315,463,-54),(-550,402,-88),(-625,240,-132),upper(UNION_LH)],
 'front-tube-6':[ABS[4],(552,298,181),(620,324,150),(660,285,50),(665,267,-95),(660,260,-300),(596,240,-355),(480,184,-465),(390,175,-505),(390,80,-533),(450,64,-538),P_PORT[0]],
 'front-tube-7':[ABS[5],(552,298,139),(615,325,100),(682,300,15),(685,283,-132),(682,277,-324),(590,257,-385),(475,198,-480),(378,190,-525),(405,80,-550),(450,64,-562),P_PORT[1]],
 'front-tube-8':[(-625,140,-160),(-625,152,-196),(-612,170,-217),(-594,170,-240),(-564,170,-250),(-530,170,-250)]
}
UNPLACED={'front-tube-3','front-tube-8'}
REAR_HOSE_START={'rh':(470,80,-2550),'lh':(-680,80,-2550)}
REAR_HOSE_END={s:(p[0],0,-2680) for s,p in REAR_HOSE_START.items()}
REAR_ROUTES={
 'rear-tube-1':[P_PORT[2],(402,16,-550),(391,-40,-590),(400,-126,-690),(435,-155,-780),(435,-155,-1300),(435,-155,-1800),(438,-150,-2140),(455,75,-2320),(470,85,-2485),REAR_HOSE_START['rh']],
 'rear-tube-2':[P_PORT[3],(489,16,-550),(491,-45,-590),(482,-126,-685),(462,-155,-780),(462,-155,-1300),(462,-155,-1800),(460,-155,-2130),(460,85,-2290),(410,85,-2500),(320,85,-2610),(0,85,-2610),(-285,85,-2610),(-555,85,-2610),(-650,85,-2560),REAR_HOSE_START['lh']],
 'rear-tube-3':[REAR_HOSE_END['rh'],(477,0,-2690),(500,7.7,-2705),(562,7.7,-2725.6),REAR_SEATS['rh']],
 'rear-tube-4':[REAR_HOSE_END['lh'],(-689,0,-2690),(-710,7.7,-2705),(-770,7.7,-2725.6),REAR_SEATS['lh']]
}
FRONT_HOSES={
 'front-hose-rh':[lower(UNION_RH),(435,111,-55),(445,74,-75),(465,35,-115),(495,-19,-108),FRONT_EYES['rh']],
 'front-hose-lh':[lower(UNION_LH),(-625,111,-160),(-646,74,-155),(-673,35,-133),(-703,-19,-106),FRONT_EYES['lh']]
}
REAR_HOSE_LOCAL=[(0,0,0),(0,-15,0),(0,-33,-14),(0,-49,-50),(0,-80,-105),(0,-80,-130)]
