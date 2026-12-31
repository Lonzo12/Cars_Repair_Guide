"""EXZ10 long fuel/vapour pipes and preliminary shared vehicle system datum."""
from pathlib import Path
import json,math
from vehicle_system_datum import *
P=Path(__file__).resolve().parent;pi=math.pi
EPC='https://toyotaepc.com/toyota/raum/JP/fuel-tank-tube?model_dir=146110'
X='https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-tank-tube-05-1997-9705-exz10'
PIC='https://xparts.kbsr.co.jp/catalog/M/878/8788a0d03b6b978e0b0284dbf17a17e3.png'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=63'
rows=[
 ('main-tube','Длинная металлическая трубка подачи топлива','Main fuel supply line','77251-46010'),
 ('return-tube','Длинная металлическая трубка обратной магистрали','Main fuel return line','77255-46010'),
 ('vapour-tube','Длинная трубка паров топлива к адсорберу','Fuel tank to canister tube','77261-46010'),
 ('main-rear-hose','Гибкий шланг подачи у насосного модуля','Rear supply connecting hose','95333-06020'),
 ('main-front-hose','Гибкая соединительная часть подачи к фильтру','Front filter supply hose',None),
 ('return-rear-hose','Гибкий шланг возврата у бака','Rear return connecting hose','95333-06020'),
 ('return-front-hose','Формованный шланг возврата у двигателя','Front return hose','23271-11241'),
 ('vapour-rear-hose','Шланг вентиляции бака к магистрали','Rear vapour connecting hose','77419-10010'),
 ('vapour-front-hose','Шланг магистрали вентиляции к адсорберу','Front vapour connecting hose','95333-06020'),
 ('filter-inlet-adapter','Условный открытый штуцер нижнего входа фильтра','Representative lower filter inlet adaptor',None),
 ('hose-clamp-main','Хомут шланга подачи','Main fuel hose spring clamp','96132-41100'),
 ('hose-clamp-small','Хомут малого топливного или вентиляционного шланга','Small return/vapour hose spring clamp','96135-41100'),
 ('protector-one','Штампованная защита топливных трубок №1','Fuel tube protector No.1','77266-10030'),
 ('protector-two','Штампованная защита топливных трубок №2','Fuel tube protector No.2','77267-46010'),
 ('holder-three','Открытый тройной держатель трубок №3','Fuel line holder No.3','77289-10030'),
 ('grommet-small','Эластичная втулка фиксации трубок','Fuel tube grommet','90480-01277'),
 ('grommet-wide','Широкая втулка фиксации трубок','Wide fuel tube grommet','90480-01565'),
 ('clip-three','Тройной защёлкивающийся фиксатор трубок','Three-pipe support clip','90464-00395'),
 ('support-plate','Штампованная опора втулки трубок №2','Fuel tube grommet support No.2','77412-10010'),
 ('protector-bolt','Болт крепления опоры трубок','Fuel tube support bolt','91651-B0614'),
 ('protector-clip','Фиксатор защитного кожуха магистралей','Fuel line protector push clip','90467-16023'),
 ('support-clip','Втулка-фиксатор опоры трубок','Fuel tube support retainer','90959-02002'),
]
def pid(n):return 'engine.fuel.lines_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/fuel-lines-'+n+'.glb',variant='Toyota Raum 2000 EXZ10 2WD, визуальная реконструкция; трассы не измерены',oemReference=oem,dimensionsMm=None,origin='Common engine datum, glTF metres Y up',sources=[EPC,X,PIC,MAN],geometryCertainty='Оригинальная 3D-геометрия по номенклатуре и схеме EXZ10. Изгибы, диаметры, длины, крепления и трасса условны; соединения согласованы с уже созданными визуальными моделями, не заводской CAD, не спецификация топлива, давления, материала или инструкция установки. Варианты длины гибких шлангов зависят от фактического маршрута.')
 if n=='return-tube':v['geometryCertainty']+=' Передний изгиб визуально обходит вновь добавленную рейку; прежняя конечная точка сохранена, точная трассировка неизвестна.'
 assert (P.parent.parent/v['asset']).is_file(),n
 new.append(v)
ids={v['id'] for v in new};m['parts']=[v for v in m['parts'] if v['id'] not in ids]+new
known={v['id']:v for v in m['parts']};p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def align(p,q):
 d=[q[k]-p[k] for k in range(3)];l=math.sqrt(sum(v*v for v in d));x,y,z=(v/l for v in d)
 return [math.atan2(z,y),0,-math.asin(max(-1,min(1,x)))]
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0),title=None):
  p=n if n.startswith('engine.') else pid(n);assert p in known,p
  i=dict(id=id,partId=p,position=mm(pos),rotation=list(rot),explode=mm(exp))
  if title:i['nameRu']=title
  group.append(i)
 return g,add,item
a_path=P/'assemblies.json';a=json.loads(a_path.read_text());by={v['id']:v for v in a['assemblies']}
g,add,i=groups()
for key,title,path_front,path_rear in [('main','Трубка подачи топлива, гибкие соединения и хомуты',MAIN_FRONT_HOSE,MAIN_REAR_HOSE),('return','Обратная магистраль и гибкие соединения',RETURN_FRONT_HOSE,RETURN_REAR_HOSE),('vapour','Магистраль паров топлива к адсорберу',VENT_FRONT_HOSE,VENT_REAR_HOSE)]:
 q=add(key,title)
 i(q,key+'-tube',key+'-tube',exp=(120 if key=='main' else 0 if key=='return' else -120,80,0))
 for label,pts in [('front',path_front),('rear',path_rear)]:
  i(q,key+'-'+label+'-hose',key+'-'+label+'-hose',exp=(140 if key=='main' else 0 if key=='return' else -140,115,65))
  for j,(p,z) in enumerate([(pts[0],pts[1]),(pts[-1],pts[-2])],1):
   # Clamp is seated a few mm inside each hose cuff.
   d=[z[k]-p[k] for k in range(3)];L=math.sqrt(sum(v*v for v in d))
   pos=tuple(p[k]+d[k]*4/L for k in range(3))
   i(q,f'{key}-{label}-clamp-{j}','hose-clamp-main' if key=='main' or key=='vapour' and (label=='rear' and j==1 or label=='front' and j==2) else 'hose-clamp-small',pos,(100 if key=='main' else -100,140,65),align(p,z))
 if key=='main':i(q,'filter-adapter','filter-inlet-adapter',FILTER_INLET,(0,125,0))
p=add('guards','Два штампованных защитных кожуха магистралей')
for n,(x,y,z,L) in enumerate(PROTECTORS,1):
 name='protector-two' if n==1 else 'protector-one';i(p,name,name,(x,y,z),(0,-180,0))
 for j,along in enumerate([-L/2+45,0,L/2-45],1):
  for k,s in enumerate([-1,1],1):
   i(p,f'{name}-clip-{j}-{k}','protector-clip',(x+s*47,y+13,z+along),(s*100,-130,0),(0,0,pi))
r=add('supports','Раздельные держатели, эластичные втулки, пластины и крепёж')
for n,((x,y,z),part) in enumerate(zip(SUPPORTS,['holder-three','grommet-small','grommet-wide','clip-three','grommet-small']),1):
 i(r,f'support-{n}',part,(x,y,z),(0,115,0))
 if part.startswith('grommet'):
  i(r,f'support-plate-{n}','support-plate',(x,y,z),(0,155,0))
  for j,v in enumerate([-32,32],1):
   i(r,f'support-bolt-{n}-{j}','protector-bolt',(x+v,y+12.5,z),(v*2,180,0))
   i(r,f'support-retainer-{n}-{j}','support-clip',(x+v,y+12.5,z),(v*2,220,0),(0,0,pi))
lines=dict(id='fuel_long_lines',title='Длинные топливные и вентиляционные магистрали EXZ10',subtitle='Подача · возврат · пары топлива · держатели · защитные кожухи',group='fuel',description='Оригинальная учебная компоновка трёх трубок 77251-46010, 77255-46010 и 77261-46010, шлангов, хомутов, втулок и двух защитных кожухов по EPC 770461E. Прокладка и число монтажных позиций оценочные, а не измеренные. В общей сборке подача согласована с визуальным насосом и нижним входом фильтра, возврат с выходом бака; передний конец обратной магистрали оставлен свободным до проверки подключения у двигателя. Вентиляция соединяет условный бак и адсорбер. Не заводской CAD, не регламент ремонта/монтажа или спецификация давления.',sources=[EPC,X,PIC,MAN],direction=[1.2,.8,1.5],groups=g)
# Complete preliminary system layout in the common ENGINE datum, no body
# meshes yet. Tank/cap alignment estimated from old exterior flap location.
def translate_instance(v,off,turn_y,instance_id,group_explode):
 r={**v,'id':instance_id}
 r['position']=[round(off[k]/1000+((-1 if k in (0,2) else 1)*v['position'][k] if turn_y else v['position'][k]),8) for k in range(3)]
 # Compose pi Y with XYZ rotation matrix using analytic same as bay.
 if turn_y:
  x,y,z=v['rotation'];c,s=math.cos,math.sin
  a,b=c(x),s(x);d,e=c(y),s(y);f,h=c(z),s(z)
  R=[[-d*f,d*h,-e],[a*h+b*e*f,a*f-b*e*h,-b*d],[-b*h+a*e*f,-b*f-a*e*h,-a*d]]
  yy=math.asin(max(-1,min(1,R[0][2])))
  if abs(R[0][2])<.9999999:xx=math.atan2(-R[1][2],R[2][2]);zz=math.atan2(-R[0][1],R[0][0])
  else:xx=math.atan2(R[2][1],R[1][1]);zz=0
  r['rotation']=[round(q,9) for q in (xx,yy,zz)]
 r['explode']=[round(((-1 if k in (0,2) else 1)*v['explode'][k] if turn_y else v['explode'][k])+group_explode[k],8) for k in range(3)]
 r['sectionExplode']=list(group_explode);return r
def external(id,inst):
 # Begin with the exterior; internal parts still accessible via groups or all.
 if id=='exhaust_system':
  return not any(n in inst['id'] for n in ['liner','cat-mat','cat-core','resonator-core','resonator-packing','muffler-core','baffle-','packing-'])
 if id=='fuel_tank':
  if inst['id'].startswith('module/'):return inst['id'] in ['module/carrier-plate','module/carrier-gasket','module/delivery','module/return','module/connector','module/wiring'] or 'carrier-screw-' in inst['id']
  return inst['id'] not in ['valve-float','valve-seal']
 if id=='evap_purge_system':return not any(n in inst['id'] for n in ['/charcoal','/foam','/screen','/spring','/vsv-plunger','/vsv-coil','/seat'])
 return True
sources=[('exhaust_system',by['exhaust_system'],(0,0,0),False,[.10,-.16,0],'Выпускная система'),
 ('fuel_tank',by['fuel_tank'],TANK_OFFSET,True,[-.16,.16,0],'Топливный бак и горловина'),
 ('fuel_long_lines',lines,(0,0,0),False,[-.23,-.10,0],'Длинные магистрали топлива и паров'),
 ('evap_purge_system',by['evap_purge_system'],EVAP_OFFSET,True,[-.18,.30,-.10],'Адсорбер и клапан продувки')]
def layout(with_bay):
 groups=[];sections=[];visible=[];physicalAliases={};allids=set()
 if with_bay:
  bay=by['engine_bay']
  for q in bay['groups']:
   ins=[]
   for v in q['instances']:
    j={**v,'id':'bay/'+v['id'],'sectionExplode':v['sectionExplode']}
    ins.append(j);allids.add(j['id'])
   groups.append(dict(id='bay-'+q['id'],title=q['title'],instances=ins))
  for s in bay['sections']:
   sections.append({**s,'id':'bay-'+s['id'],'groupIds':['bay-'+x for x in s['groupIds']],**({'sharedInstanceIds':['bay/'+x for x in s['sharedInstanceIds']]} if s.get('sharedInstanceIds') else {})})
  visible.extend('bay/'+v for v in bay['initialVisible'])
  physicalAliases.update({'bay/'+k:'bay/'+v for k,v in bay['physicalAliases'].items()})
  by_id={v['id']:v for q in groups for v in q['instances']}
 for id,src,offset,turn_y,explode,title in sources:
  sec=dict(id=id,title=title,sourceAssembly=id,groupIds=[]);sections.append(sec)
  for orig in src['groups']:
   q=dict(id=id+'__'+orig['id'],title=orig['title'],instances=[])
   for v in orig['instances']:
    uid=id+'/'+v['id']
    if with_bay and id=='exhaust_system' and orig['id'] in ('front-joint','front-clamping'):
     canonical='bay/exhaust_manifold/casting' if v['id']=='shared-manifold' else 'bay/exhaust_front_connection/'+v['id']
     cv=by_id[canonical]
     assert cv['partId']==v['partId'] and cv['position']==v['position'],(canonical,v)
     physicalAliases[uid]=canonical;sec.setdefault('sharedInstanceIds',[]).append(canonical);continue
    j=translate_instance(v,offset,turn_y,uid,explode);assert uid not in allids;allids.add(uid);q['instances'].append(j)
    if external(id,v):visible.append(uid)
   if q['instances']:groups.append(q);sec['groupIds'].append(q['id'])
 return groups,sections,visible,physicalAliases
base='Предварительная общая компоновка Toyota Raum EXZ10 2000 2WD в одной системе координат: X поперёк, Y вверх, Z вперёд. Положение бака, лючка и магистралей соотнесено с габаритами и прежней общей моделью автомобиля, не подтверждено измерениями шасси. Бак перемещён в предварительную позицию перед задней осью, выпуск с другой стороны проходит над балкой; положение горловины сохранено у прежнего лючка, магистрали перепроложены.  остов кузова, подвеска, коробка и фактические крепления и трассы пока не смоделированы в этой сборке. Внутренности доступны по узлам и по всем деталям. Не заводской CAD, не ремонтная схема и не полная машина.'
new=[lines]
for id,title,sub,flag in [('underbody_fuel_exhaust','Выпуск и топливная система Toyota Raum под кузовом','Бак · выпуск · три магистрали · адсорбер',False),('vehicle_systems','Общая 3D-компоновка систем Toyota Raum (без кузова)','Моторный отсек · выпуск · топливная система · магистрали',True)]:
 q,sec,vis,alias=layout(flag)
 new.append(dict(id=id,title=title,subtitle=sub,group='other',description=base+(' Канонические коллектор и переднее соединение выпуска общие с моторным отсеком, не дублируются.' if flag else ''),sources=list(dict.fromkeys([EPC,X,PIC,MAN]+sum((src['sources'] for _,src,*_ in sources),[]))),direction=[1.08,.85,1.55],groups=q,sections=sec,initialVisible=vis,physicalAliases=alias))
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in new}]+[new[0]];a_path.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
# Generated whole-vehicle views are large, keep them separate and compact.
vp=P/'vehicle_layouts.json'
existing=json.loads(vp.read_text()) if vp.exists() else {'assemblies':[]}
previous=next((q for q in existing['assemblies'] if q['id']=='vehicle_systems'),None)
base_vehicle=new[-1]
if previous is None:
 existing['assemblies']=[base_vehicle,new[-2]]
else:
 # Preserve later front/rear systems and independent assemblies. Refresh
 # exactly the fuel tank, long-line and exhaust group transforms from the source views.
 prefixes=('fuel_tank__','fuel_long_lines__','exhaust_system__')
 fresh={q['id']:q for q in base_vehicle['groups'] if q['id'].startswith(prefixes)}
 old_groups={q['id'] for q in previous['groups'] if q['id'].startswith(prefixes)}
 assert old_groups==set(fresh),(old_groups^set(fresh))
 previous['groups']=[fresh.get(g['id'],g) for g in previous['groups']]
 vis=set(base_vehicle['initialVisible'])
 previous['initialVisible']=[i for i in previous['initialVisible'] if not i.startswith(('fuel_tank/','fuel_long_lines/','exhaust_system/')) or i in vis]
 for i in base_vehicle['initialVisible']:
  if i.startswith(('fuel_tank/','fuel_long_lines/','exhaust_system/')) and i not in previous['initialVisible']:previous['initialVisible'].append(i)
 previous['sources']=list(dict.fromkeys(previous['sources']+base_vehicle['sources']))
 existing['assemblies']=[new[-2] if q['id']=='underbody_fuel_exhaust' else q for q in existing['assemblies']]
vp.write_text(json.dumps(existing,ensure_ascii=False,separators=(',',':'))+'\n')
for q in new:
 l=[v for g in q['groups'] for v in g['instances']];print(q['id'],len(l),len(set(v['partId'] for v in l)),'overview',len(q.get('initialVisible',[])),'sections',len(q.get('sections',[])),'aliases',len(q.get('physicalAliases',{})))
print('New physical meshes',len(rows))
