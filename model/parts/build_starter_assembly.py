"""Reproducible local exploded-view manifest. All placements and travel visual estimates."""
import json, math
from pathlib import Path
P=Path(__file__).resolve().parent
groups=[]
def group(key,name):
 g={'id':key,'title':name,'instances':[]};groups.append(g);return g['instances']
def inst(g,part,pos,move,*,id=None,rot=(0,0,0),name=None):
 g.append({'id':id or part,'partId':'engine.starter.'+part,'position':pos,'rotation':rot,'explode':move,**({'nameRu':name} if name else {})})
def radial(radius,i,n=4):
 a=i*2*math.pi/n
 return radius*math.cos(a),-radius*math.sin(a),a
housing=group('housing','Корпус и уплотнения')
inst(housing,'drive_housing',[0,0,0],[0,.16,0])
inst(housing,'yoke',[0,-.046,0],[0,0,0])
inst(housing,'rear_frame',[0,-.121,0],[0,-.14,0])
inst(housing,'rear_cover',[0,-.161,0],[0,-.21,0])
for i,y in enumerate([-.046,-.121],1):
 inst(housing,'yoke_oring',[0,y,0],[0,.035 if i==1 else -.1,0],id=f'oring_{i}')
drive=group('drive','Бендикс и редуктор')
inst(drive,'clutch',[0,-.003,0],[0,.105,0])
inst(drive,'pinion_collar',[0,.026,0],[0,.14,0])
inst(drive,'snap_ring',[0,.029,0],[.035,.17,0])
inst(drive,'drive_bush',[0,.037,0],[0,.2,0])
inst(drive,'center_support',[0,-.025,0],[0,.066,0])
inst(drive,'center_bush',[0,-.025,0],[.04,.07,0])
inst(drive,'planet_carrier',[0,-.029,0],[0,.031,0],rot=[math.pi,0,0])
inst(drive,'carrier_bush',[0,-.029,0],[-.035,.03,0])
inst(drive,'ring_gear',[0,-.037,0],[0,.011,0])
for i in range(3):
 x,z,a=radial(.014,i,3);inst(drive,'planet_gear',[x,-.037,z],[x*3,.041,z*3],id=f'planet_{i+1}',rot=[0,a,0])
motor=group('motor','Якорь и щётки')
inst(motor,'armature',[0,-.084,0],[0,-.051,0])
inst(motor,'armature_plate',[0,-.028,0],[0,.015,.04])
inst(motor,'brush_holder',[0,-.125,0],[0,-.114,0])
inst(motor,'rear_bush',[0,-.145,0],[0,-.179,0])
for i in range(4):
 x,z,a=radial(.021,i)
 inst(motor,'brush',[x,-.124,z],[x*2.8,-.091,z*2.8],id=f'brush_{i+1}',rot=[0,a,0])
 sx,sz,_=radial(.032,i)
 inst(motor,'brush_spring',[sx,-.124,sz],[sx*2.8,-.091,sz*2.8],id=f'spring_{i+1}',rot=[0,a,-math.pi/2])
switch=group('switch','Втягивающее реле')
inst(switch,'solenoid',[.061,-.031,0],[.075,.035,0])
inst(switch,'shift_lever',[.032,-.015,0],[.045,.095,0],rot=[math.pi/2,0,math.pi/2])
inst(switch,'terminal_nut',[.053,-.099,.005],[.09,-.08,0])
fix=group('fasteners','Крепёж')
for i,z in enumerate([-.041,.041],1):
 inst(fix,'through_bolt',[0,-.130,z],[0,-.16,z*.5],id=f'through_bolt_{i}',rot=[math.pi,0,0])
for i,z in enumerate([-.053,.053],1):
 inst(fix,'mount_bolt',[0,.007,z],[0,.23,z*.25],id=f'mount_bolt_{i}')
inst(fix,'screw',[.014,-.135,.02],[.02,-.16,.05],rot=[math.pi,0,0])
a={'id':'starter_08','title':'Стартер 5E-FE','subtitle':'28100-11150 · 12 В · 0,8 кВт','group':'starter','description':'Разборная учебная сборка 0,8 кВт: корпус, якорь, планетарный редуктор, щётки, втягивающее реле и крепёж. Геометрия, взаимное положение, число зубьев и форма контактов условны; не заводская сборка, не электрическая схема и не инструкция разборки. Часть внутренних шайб и варианты 1,0 кВт ещё не смоделированы.','sources':['https://toyotaepc.com/toyota/raum/JP/starter?model_dir=146110','https://xparts.kbsr.co.jp/chassis/EXZ10/starter-05-1997-12v-0-8kw-1-0kw-9705','https://baza.drom.ru/g17621959727.html'],'direction':[1,.32,1.2],'groups':groups}
manifest={'schemaVersion':1,'vehicleId':'toyota-raum-exz10-2000-5efe','assemblies':[]}
existing=P/'assemblies.json'
if existing.exists():manifest=json.loads(existing.read_text())
manifest['assemblies']=[x for x in manifest['assemblies'] if x['id']!=a['id']]+[a]
(P/'assemblies.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+'\n')
print(sum(len(g['instances']) for g in groups),'instances')
