"""Illustrative alternator 70 A local exploded layout; all transforms estimated."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
groups=[]
def group(key,title):
 g={'id':key,'title':title,'instances':[]};groups.append(g);return g['instances']
def inst(g,part,position,explode,*,id=None,rot=(0,0,0)):
 g.append(dict(id=id or part,partId='engine.charging.'+part,position=position,rotation=rot,explode=explode))
def radial(r,i,n,a0=0):
 a=a0+i*math.tau/n
 return r*math.cos(a),-r*math.sin(a),a
flip=[math.pi,0,0]
housing=group('frames','Корпус и крышки')
inst(housing,'front_frame',[0,0,0],[0,.16,0])
inst(housing,'rear_frame',[0,-.042,0],[0,-.10,0])
inst(housing,'rear_cover',[0,-.081,0],[0,-.28,0])
drive=group('drive','Шкив и подшипники')
inst(drive,'pulley',[0,.023,0],[0,.205,0])
inst(drive,'pulley_nut',[0,.037,0],[0,.245,0])
inst(drive,'shaft_washer',[0,.011,0],[0,.182,0])
inst(drive,'front_bearing',[0,.007,0],[0,.125,0])
inst(drive,'bearing_retainer',[0,.0005,0],[0,.106,0])
inst(drive,'rear_bearing',[0,-.077,0],[0,-.145,0])
inst(drive,'bearing_cover',[0,-.083,0],[0,-.164,0])
rotating=group('rotor_stator','Ротор и статор')
inst(rotating,'rotor',[0,-.04,0],[0,.04,0])
inst(rotating,'stator',[0,-.04,0],[0,-.045,0])
electronics=group('electrical','Диодный мост и регулятор')
inst(electronics,'rectifier',[0,-.083,0],[0,-.16,0],rot=flip)
inst(electronics,'regulator',[0,-.083,0],[-.067,-.17,0],rot=flip)
inst(electronics,'terminal_insulator',[.034,-.101,.022],[.038,-.27,.01],rot=flip)
inst(electronics,'plate_seal',[0,-.081,0],[0,-.152,.036])
inst(electronics,'terminal_plate',[.034,-.105,.022],[.04,-.29,.025],rot=flip)
for i in range(4):
 x,z,_=radial(.031,i,4,math.pi/4)
 inst(electronics,'terminal_sleeve',[x,-.085,z],[x*.75,-.195,z*.75],id=f'terminal_sleeve_{i+1}',rot=flip)
brushes=group('brushes','Щётки и щёткодержатель')
inst(brushes,'brush_holder',[0,-.0835,0],[.063,-.165,-.025])
inst(brushes,'brush_cover',[0,-.091,0],[.063,-.215,-.025])
for i,y in enumerate([-.0795,-.0875],1):
 inst(brushes,'brush',[0,y,-.012],[.095,-.165,-.04*i],id=f'brush_{i}')
 inst(brushes,'brush_spring',[0,y,-.022],[.113,-.165,-.04*i],id=f'brush_spring_{i}',rot=[math.pi/2,0,0])
hardware=group('fasteners','Крепёж')
for i in range(4):
 x,z,_=radial(.055,i,4,math.pi/4)
 inst(hardware,'through_bolt',[x,-.083,z],[x*.45,-.23,z*.45],id=f'through_bolt_{i+1}',rot=flip)
 x,z,_=radial(.0185,i,4)
 inst(hardware,'bearing_screw',[x,.003,z],[x*1.2,.14,z*1.2],id=f'bearing_screw_{i+1}')
 x,z,_=radial(.031,i,4,math.pi/4)
 inst(hardware,'terminal_screw',[x,-.087,z],[x*.8,-.23,z*.8],id=f'terminal_screw_{i+1}',rot=flip)
for i,a in enumerate([1.52,3.63,2.6],1):
 x,z=.037*math.cos(a),.037*math.sin(a)
 inst(hardware,'regulator_screw',[x,-.09,z],[-.08,-.23,z*.5],id=f'regulator_screw_{i}',rot=flip)
for i,a in enumerate([-1.0,1.0],1):
 x,z=.035*math.cos(a),.035*math.sin(a)
 inst(hardware,'rectifier_screw',[x,-.09,z],[x*.8,-.24,z*.8],id=f'rectifier_screw_{i}',rot=flip)
inst(hardware,'cover_screw',[.034,-.105,.022],[.07,-.30,.042],rot=flip)
inst(hardware,'terminal_nut',[.034,-.108,.022],[.032,-.35,.03],rot=flip)
inst(hardware,'post_nut',[.034,-.098,.022],[.06,-.27,.03],rot=flip)
for i in range(3):
 x,z,_=radial(.022,i,3,math.pi/4);inst(hardware,'cover_nut',[x,-.104,z],[x*.7,-.32,z*.7],id=f'cover_nut_{i+1}')
inst(hardware,'mount_bolt',[0,-.007,-.065],[0,.20,-.026])
inst(hardware,'mount_nut',[0,-.04,-.065],[0,-.06,-.055])
a={'id':'alternator_70','title':'Генератор 5E-FE','subtitle':'27060-11281 · 12 В · 70 А','group':'charging','description':'Учебная разборная компоновка генератора 70 А: вентилируемый корпус, ротор, статор, выпрямитель, регулятор, щётки и крепёж. Размеры, число зубьев, витков, шариков, пазы и контакты являются визуальными оценками. Не заводской чертёж, не электрическая схема и не инструкция по ремонту. Трим и даты отдельных вариантов необходимо подтвердить.','sources':['https://toyotaepc.com/toyota/raum/JP/alternator?model_dir=146110','https://xparts.kbsr.co.jp/chassis/EXZ10/alternator-05-1997-12v-70a-9705','https://baza.drom.ru/g18614088345.html'],'direction':[1,.50,1.25],'groups':groups}
path=P/'assemblies.json'
m=json.loads(path.read_text()) if path.exists() else {'schemaVersion':1,'vehicleId':'toyota-raum-exz10-2000-5efe','assemblies':[]}
m['assemblies']=[x for x in m['assemblies'] if x['id']!=a['id']]+[a]
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print(sum(len(g['instances']) for g in groups),'instances',len({i['partId'] for g in groups for i in g['instances']}),'unique')
