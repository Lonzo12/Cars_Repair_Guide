"""EXZ10 rear drum brake components, fitted to the earlier integral hub/drum."""
from rear_hub_datum import *
from pathlib import Path
import json
from math import pi,cos,sin,atan2,asin
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-drum-brake-wheel-cylinder-backing-plate-05-1997-9705-exz10'
ED='https://xparts.kbsr.co.jp/catalog/M/30e/30e8aaaa32be3a8da14762e7d39fc8f9.png'
ER='https://toyota.epc-data.com/raum/exz10/61466/chassis/4706/47550/'
EL='https://toyota.epc-data.com/raum/exz10/61466/chassis/4706/47570/'
Q='https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/rear-drum-brake-wheel-cylinder-backing-plate-17761749'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=124'
CYL='https://www.mtysun.com/newsfile/Brake_Cyclinder.pdf#page=177'
ABS='https://xparts.kbsr.co.jp/chassis/EXZ10/abs-vsc-05-1997-9705'
src=[E,ED,ER,EL,Q,MAN,CYL,ABS]
note='Оригинальная учебная реконструкция барабанного тормоза Toyota Raum 2000 EXZ10 2WD по EPC 4706 и схеме устройства 2WD. Номинальный внутренний диаметр ранее созданного барабана 200 мм, цилиндр ориентирован на каталог аналогов около 17,46–17,5 мм. Форма, размеры всех прочих компонентов, положение, число витков, регулировка, посадки и внутренние каналы оценочные. Не заводская CAD, не расчёт усилий, гидравлики или инструкция по тормозам.'
rows=[
('backing-lh','Левый опорный тормозной щит с нижним упором','Left rear brake backing plate','47044-46010'),
('backing-rh','Правый опорный тормозной щит с нижним упором','Right rear brake backing plate','47043-46010'),
('inspection-plug','Пробка смотрового окна тормозного щита','Rear brake shoe inspection plug','47492-32010'),
('adjuster-plug','Заглушка отверстия автоматического регулятора','Rear brake adjuster service hole plug','47491-20011'),
('shoe-front','Барабанная тормозная колодка №1 с фрикционной накладкой','Rear brake shoe No.1 with bonded lining','04495-46010 (комплект)'),
('shoe-rear','Барабанная тормозная колодка №2 с фрикционной накладкой','Rear brake shoe No.2 with bonded lining','04495-46010 (комплект)'),
('cylinder-lh','Левый полый двухпоршневой колесный тормозной цилиндр','Left rear wheel cylinder housing','47570-16040'),
('cylinder-rh','Правый полый двухпоршневой колесный тормозной цилиндр','Right rear wheel cylinder housing','47550-16060'),
('piston','Отдельный поршень заднего колесного цилиндра','Wheel cylinder piston','04474-16020 (ремкомплект)'),
('piston-cup','Манжета поршня колесного цилиндра','Wheel cylinder piston cup seal','04906-16020 (комплект)'),
('dust-boot','Пылезащитный чехол колесного цилиндра','Wheel cylinder dust boot','04474-16020 (комплект)'),
('cylinder-spring','Внутренняя пружина двух поршней колесного цилиндра','Wheel cylinder compression spring','90501-07006 (до 03.2001; замена 90029-60014)'),
('bleeder','Полый штуцер прокачки колесного цилиндра','Rear wheel cylinder bleeder','47547-20010'),
('bleeder-cap','Защитный колпачок штуцера','Rear wheel cylinder bleeder cap','31478-30010'),
('cylinder-bolt','Болт крепления колесного цилиндра','Wheel cylinder mounting bolt','90119-06084'),
('backing-bolt','Болт крепления щита к задней балке','Backing plate mounting bolt','90119-10455'),
('adjuster-receiver','Полая вилка корпуса автоматического регулятора','Parking brake adjuster fork receiver','47061-20020 / 47062-20020 (состав)'),
('adjuster-end','Вторая опора автоматического регулятора','Parking brake adjuster fork end','47061-20020 / 47062-20020 (состав)'),
('adjuster-screw-lh','Левый регулировочный винт с интегральным зубчатым колесом','Left brake adjuster screw with star wheel','47062-20020 (состав)'),
('adjuster-screw-rh','Правый регулировочный винт с интегральным зубчатым колесом','Right brake adjuster screw with star wheel','47061-20020 (состав)'),
('return-spring','Возвратная пружина задних тормозных колодок','Rear brake shoe return spring','90506-18034'),
('fixing-spring','Нижняя фиксирующая пружина колодок','Rear lower brake shoe fixing spring',None),
('adjust-lever-spring','Пружина рычага автоматической регулировки','Rear brake automatic adjust lever spring','90506-12036'),
('hold-pin','Штифт держателя задней тормозной колодки','Rear shoe hold-down pin','47447-30010'),
('hold-spring','Прижимная пружина держателя колодки','Rear shoe hold-down spring','90501-18017'),
('hold-cup','Седло/чашка пружины держателя колодки','Rear shoe hold-down spring cup','47449-30030'),
('park-lever-lh','Левый рычаг стояночного тормоза с интегральной осью','Left parking brake shoe lever','47602-32010'),
('park-lever-rh','Правый рычаг стояночного тормоза с интегральной осью','Right parking brake shoe lever','47601-32010'),
('auto-lever-lh','Левый рычаг автоматической регулировки колодок','Left rear brake automatic adjust lever','47644-32010'),
('auto-lever-rh','Правый рычаг автоматической регулировки колодок','Right rear brake automatic adjust lever','47643-32010'),
('lever-shim','Регулировочная шайба рычага стояночного тормоза','Rear parking brake lever shim','90564-08150 (представительная 0,3 мм; есть варианты)'),
('lever-clip','Разрезная С-образная стопорная шайба рычага','Rear brake lever C-clip','90213-06013'),
('abs-sensor-lh','Левый датчик скорости заднего колеса с кабелем','Left rear wheel speed sensor','89546-10030'),
('abs-sensor-rh','Правый датчик скорости заднего колеса с кабелем','Right rear wheel speed sensor','89545-10030'),
('sensor-bolt','Крепёж датчика скорости заднего колеса','Rear wheel speed sensor retaining screw',None)]
def pid(n):return 'engine.brakes.rear_drum_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/rear-brake-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 d=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; визуальная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; X outward, local rear wheel-end datum or local hardware',sources=src,geometryCertainty=note)
 if n in ('backing-lh','backing-rh'):d['geometryCertainty']+=' Отверстие входа стояночного троса добавлено в условной позиции по согласованию с учебным рычагом; не измерено.'
 if n in ('lever-clip','fixing-spring','adjust-lever-spring','cylinder-spring','hold-spring'):d['minimumTriangles']=48
 new.append(d)
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def assembly(side):
 sg=-1 if side=='lh' else 1
 d=-sg # parking lever radial side in the local drawing
 vis=[]
 def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0),visible=True):
  part=n if n.startswith('engine.') else pid(n)
  g['instances'].append(dict(id=id,partId=part,position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
  if visible:vis.append(id)
 def at(g,id,n,x,y,z,e=(0,0,0),r=(0,0,0),visible=True):put(g,id,n,(x,z,-y),e,r,visible)
 g=group('backing','Тормозной опорный щит, пробки и крепёж')
 put(g,'backing','backing-'+side,e=(-60,0,0))
 for j,(y,z) in enumerate([(a,b) for a in (-34,34) for b in (-36,36)],1):at(g,'backing-bolt-'+str(j),'backing-bolt',2.7,y,z,(-35,20*z/36,30*y/34),(0,0,-pi/2))
 at(g,'inspection','inspection-plug',-1,sg*62,54,(-65,45,-30));at(g,'adjuster-plug','adjuster-plug',-1,-sg*72,-45,(-70,-45,45))
 c=group('cylinder','Колесный цилиндр, поршни, манжеты, чехлы, пружина и штуцер')
 at(c,'cylinder','cylinder-'+side,15,0,76,(30,65,0))
 at(c,'cylinder-spring','cylinder-spring',15,0,76,(80,80,0),visible=False)
 for j,k in enumerate((-1,1),1):
  rot=(pi,0,0) if k<0 else (0,0,0)
  at(c,'piston-'+str(j),'piston',15,k*26,76,(105,65,-k*50),rot,False)
  at(c,'piston-cup-'+str(j),'piston-cup',15,k*17,76,(125,80,-k*35),rot,False)
  at(c,'boot-'+str(j),'dust-boot',15,k*30,76,(145,65,-k*60),rot)
  at(c,'cylinder-bolt-'+str(j),'cylinder-bolt',-1.5,k*18,76,(-60,85,-k*30),(0,0,pi/2))
 at(c,'bleeder','bleeder',-4,-sg*6,83,(-100,110,0),(0,pi,0))
 at(c,'bleeder-cap','bleeder-cap',-13,-sg*6,83,(-135,125,0),(0,pi,0))
 shoes=group('shoes','Две колодки, штифты, чашки и прижимные пружины')
 for j,(k,n) in enumerate([(-1,'shoe-rear'),(1,'shoe-front')],1):
  put(shoes,'shoe-'+str(j),n,e=(90,0,-k*60))
  at(shoes,'pin-'+str(j),'hold-pin',20,k*79,0,(-50,0,-k*55),(0,0,-pi/2))
  at(shoes,'cup-lower-'+str(j),'hold-cup',22,k*79,0,(125,0,-k*65),(0,0,-pi/2))
  at(shoes,'spring-'+str(j),'hold-spring',29,k*79,0,(150,0,-k*70),(0,0,-pi/2))
  at(shoes,'cup-upper-'+str(j),'hold-cup',36.4,k*79,0,(175,0,-k*75),(0,0,-pi/2))
 adj=group('adjuster','Винт, вилки, возвратная и фиксирующая пружины, автоматический рычаг')
 r=(0,0,0) if d==1 else (pi,0,0)
 at(adj,'receiver','adjuster-receiver',22,-d*57,49,(130,30,d*60),r)
 at(adj,'screw','adjuster-screw-'+side,22,-d*1,49,(155,50,0),r)
 at(adj,'end','adjuster-end',22,d*45,49,(175,35,-d*60),r)
 at(adj,'return-spring','return-spring',22,0,49,(185,15,0))
 at(adj,'fixing-spring','fixing-spring',23,0,-76,(155,-60,0))
 at(adj,'adjust-spring','adjust-lever-spring',25,d*53,31,(180,40,-d*65),(d*.85,0,0))
 put(adj,'auto-lever','auto-lever-'+side,(24,0,0),(215,35,-d*70))
 at(adj,'auto-clip','lever-clip',27,d*55,51,(240,65,-d*75))
 park=group('parking','Рычаг стояночного тормоза, регулировочная и стопорная шайбы')
 put(park,'park-lever','park-lever-'+side,(16.6,0,0),(65,-40,-d*70))
 at(park,'park-shim','lever-shim',26.0,d*54,62,(145,35,-d*80))
 at(park,'park-clip','lever-clip',26.4,d*54,62,(175,45,-d*90))
 sensor=group('sensor','Датчик скорости ABS, кабель и крепление')
 at(sensor,'sensor','abs-sensor-'+side,10,0,49,(-145,75,0))
 put(sensor,'sensor-bolt','sensor-bolt',(-2,63,0),(-160,95,0))
 ctx=group('drum-context','Уже смоделированный барабан-ступица и ротор ABS')
 put(ctx,'drum','engine.suspension.rear_hub_drum',e=(260,0,0),visible=False)
 put(ctx,'abs-rotor','engine.suspension.rear_hub_abs_rotor',(10,0,0),(120,0,0),visible=False)
 return dict(id='rear_drum_brake_'+side,title=('Левый' if side=='lh' else 'Правый')+' задний барабанный тормоз Toyota Raum EXZ10',subtitle='Щит · колодки · цилиндр · регулятор · пружины · ABS',group='brakes',description=note+' Барабан и ротор ABS переиспользованы из задней ступицы и скрыты в начальном обзоре, чтобы открыть механизм. Форма датчика и расположение его крепления оценочные.',direction=[1.3,.75,1.5],sources=src,groups=[g,c,shoes,adj,park,sensor,ctx],initialVisible=vis)
lh=assembly('lh');rh=assembly('rh')
from front_arm_datum import mat as rotmat
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return [round(k,9) for k in (x,y,z)]
gs=[];vis=[];sections=[]
for side,sg,a in [('lh',-1,lh),('rh',1,rh)]:
 off=(sg*ROOT,0,0);sec=dict(id=side,title=a['title'],sourceAssembly=a['id'],groupIds=[])
 for orig in a['groups']:
  q=dict(id=side+'__'+orig['id'],title=orig['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in orig['instances']:
   uid=side+'/'+i['id'];j={**i,'id':uid,'position':[round(x/1000+sg*p if k in (0,2) else x/1000+p,9) for k,(x,p) in enumerate(zip(off,i['position']))],'rotation':euler(matmul(rotmat((0,pi,0)),rotmat(i['rotation']))) if sg<0 else i['rotation'],'explode':[sg*i['explode'][0],i['explode'][1],sg*i['explode'][2]],'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.3,0,0]}
   q['instances'].append(j)
   if i['id'] in a['initialVisible']:vis.append(uid)
  gs.append(q)
 sections.append(sec)
beam=dict(id='beam-context',title='Существующая задняя балка и цапфы',instances=[dict(id='axle',partId='engine.suspension.rear_beam_axle',position=[0,0,0],rotation=[0,0,0],explode=[0,-.15,0],sectionExplode=[0,-.15,0],sourceAssembly='rear_axle_beam',sourceInstanceId='axle')])
gs.append(beam);vis.append('axle');sections.append(dict(id='beam',title='Задняя балка',sourceAssembly='rear_axle_beam',groupIds=[beam['id']]))
pair=dict(id='rear_drum_brakes',title='Оба задних барабанных тормоза Toyota Raum EXZ10',subtitle='Колодки · рабочие цилиндры · регуляторы · датчики ABS · балка',group='brakes',description=note+' Открыты оба тормозных механизма на ранее созданной задней балке; барабаны и роторы переиспользованы, не продублированы.',direction=[1.25,.85,1.5],sources=src,groups=gs,initialVisible=vis,sections=sections)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='rearbrakes';v['groups']=[g for g in v['groups'] if not g['id'].startswith(prefix+'-')];v['sections']=[s for s in v['sections'] if not s['id'].startswith(prefix+'-')];v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith(prefix+'/')];v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith(prefix+'/')}
for s in sections[:2]:
 side=s['id'];v['sections'].append({**s,'id':prefix+'-'+side,'groupIds':[prefix+'-'+q for q in s['groupIds'] if not q.endswith('__drum-context')],'sharedInstanceIds':['rearhubs/'+side+'/drum','rearhubs/'+side+'/abs-rotor']})
# Show external backing/sensor and cylinder fittings in car overview; hide
# internal shoes/cylinder internals until selected, preserving drum outside.
external={'backing','inspection','adjuster-plug','cylinder','boot-1','boot-2','cylinder-bolt-1','cylinder-bolt-2','bleeder','bleeder-cap','sensor','sensor-bolt'}|{'backing-bolt-'+str(j) for j in range(1,5)}
for g in gs:
 if g is beam:continue
 if g['id'].endswith('__drum-context'):
  for i in g['instances']:
   uid=prefix+'/'+i['id'];v['physicalAliases'][uid]='rearhubs/'+i['id']
  continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(a+b/1000,9) for a,b in zip(i['position'],REAR_ORIGIN)],'sectionExplode':[(-.35 if i['id'].startswith('lh/') else .35),-.06,0]})
  if i['id'].split('/')[1] in external:v['initialVisible'].append(uid)
 v['groups'].append(q)
v['physicalAliases'][prefix+'/axle']='rear_axle_beam/axle';v['sources']=list(dict.fromkeys(v['sources']+src));v['description']=v['description'].replace('задние тормозные щиты, колодки и цилиндры, ','')
warn='Оба задних барабанных тормоза снабжены разборными щитами, колодками, цилиндрами, механизмами регулировки и датчиками ABS; барабаны и зубчатые роторы переиспользованы. Внутренние детали доступны при изоляции и разборке.'
if warn not in v['description']:v['description']+=' '+warn
vd['assemblies']=[a for a in vd['assemblies'] if a['id'] not in (lh['id'],rh['id'],pair['id'])]+[lh,rh,pair];vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (lh,rh,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len(set(i['partId'] for i in ii)),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
