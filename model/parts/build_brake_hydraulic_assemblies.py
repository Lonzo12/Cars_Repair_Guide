"""Register the master cylinder and vacuum booster, preserving shared instances."""
from pathlib import Path
import json
from math import pi,asin,atan2
from front_arm_datum import mat as rotmat
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-master-cylinder-05-1997-9705'
ED='https://xparts.kbsr.co.jp/catalog/M/37e/37e4d69f451e587a3ef8faec60fb394c.png'
B='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-booster-vacuum-tube-07-1999-9907'
BD='https://xparts.kbsr.co.jp/catalog/M/451/451d04902fa3b4a0952764bed02768da.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=120'
MB='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=121'
A='https://www.fiverhope.com/goods-17231-Vacuum-booster-44610-46010-TOYOTA-RAUM-1999-2002.html'
EX='https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/2/diagram/4702/illustration/470440'
PHOTO='https://carfromjapan.com/pt/cheap-used-toyota-raum-1999-for-sale-5785dd4ca0d475a04742c4c8'
src=[E,ED,B,BD,M,MB,A,EX,PHOTO]
base='Оригинальная учебная реконструкция EXZ10 2000 2WD по EPC и схеме руководства. Точные размеры, внутренние сечения, соединения, материалы и посадки не измерены; не заводская CAD, не спецификация или руководство по обслуживанию тормозной системы.'
mc=base+' Два поршневых комплекта раскрыты на отдельные условно реконструированные поршни, манжеты, пружины и седла, как видно на схеме; размеры гидравлических каналов и поршней оценочные.'
bc=base+' Герметичный усилитель продаётся в сборе; устройство его внутренней диафрагмы, клапанов, поршня, возвратных пружин и штоков выполнено как иллюстрация общего принципа, не подтверждённая деталировка конкретного заводского изделия.'
rows=[
('master-body','Корпус главного тормозного цилиндра с двумя поршневыми камерами','Tandem brake master cylinder casting','47201-46031'),
('primary-piston','Поршень №1 главного тормозного цилиндра','Primary master cylinder piston','04493-16090 (комплект)'),
('secondary-piston','Поршень №2 главного тормозного цилиндра','Secondary master cylinder piston','04493-16090 (комплект)'),
('piston-cup','Рабочая манжета поршня главного цилиндра','Master cylinder pressure cup','04493-16090 (комплект)'),
('piston-secondary-seal','Вторая уплотнительная манжета поршня','Piston secondary lip seal','04493-16090 (комплект)'),
('primary-spring','Возвратная пружина поршня №1','Primary piston return spring','04493-16090 (комплект)'),
('secondary-spring','Возвратная пружина поршня №2','Secondary piston return spring','04493-16090 (комплект)'),
('spring-seat','Опорная чашка пружины главного цилиндра','Master piston spring seat','04493-16090 (комплект)'),
('snap-ring','Разрезное стопорное кольцо поршней','Master cylinder snap ring','04493-16090 (комплект)'),
('stop-bolt','Стопорный болт поршня','Master cylinder piston stop bolt','90109-06077'),
('stop-gasket','Уплотнительная шайба стопорного болта','Master cylinder stop bolt gasket','90029-43001'),
('reservoir-bolt','Винт крепления бачка к цилиндру','Master reservoir retaining screw','90149-40006'),
('reservoir-grommet','Резиновая втулка бачка главного цилиндра','Reservoir grommet','47255-16010'),
('reservoir','Бачок тормозной жидкости с выводом датчика уровня','Brake master cylinder reservoir','47220-46010'),
('reservoir-cap','Крышка заливной горловины бачка','Master reservoir cap','47230-12040'),
('reservoir-cap-seal','Внутренняя прокладка крышки бачка','Reservoir cap sealing diaphragm','47230-12040 (состав)'),
('reservoir-strainer','Открытый сетчатый фильтр бачка','Brake fluid reservoir strainer','47299-24010'),
('master-gasket','Прокладка фланца главного цилиндра и усилителя','Master cylinder mounting gasket','47275-12020'),
('master-long-bracket','Длинный кронштейн обратного клапана и главного цилиндра','Master cylinder vacuum check valve bracket','44758-46010'),
('master-short-bracket','Короткий кронштейн главного цилиндра','Master cylinder short bracket',None),
('master-mount-nut','Гайка крепления главного тормозного цилиндра','Master cylinder mounting nut','90179-08146 / 90179-08204 (вариант)'),
('booster-front-shell','Передняя штампованная половина корпуса вакуумного усилителя','Vacuum brake booster front shell','44610-46010 (в сборе)'),
('booster-rear-shell','Задняя половина корпуса вакуумного усилителя с крепежными шпильками','Vacuum brake booster rear shell','44610-46010 (в сборе)'),
('booster-crimp-ring','Обжимной стык двух половин усилителя','Booster shell crimp seam ring','44610-46010 (состав)'),
('booster-diaphragm','Рабочая диафрагма вакуумного усилителя (условная внутренняя модель)','Brake booster diaphragm (illustrative)','44610-46010 (состав, условно)'),
('booster-power-plate','Опорный диск диафрагмы усилителя (условный)','Booster power piston plate (illustrative)','44610-46010 (состав, условно)'),
('booster-return-spring','Основная возвратная пружина вакуумного усилителя (условная)','Booster return spring (illustrative)','44610-46010 (состав, условно)'),
('booster-control-hub','Корпус управляющего клапана усилителя (условный)','Booster control valve hub (illustrative)','44610-46010 (состав, условно)'),
('booster-reaction-disc','Реактивная эластомерная шайба усилителя (условная)','Brake booster reaction disc (illustrative)','44610-46010 (состав, условно)'),
('booster-output-rod','Выходной шток главного тормозного цилиндра','Booster output pushrod','44610-46010 (состав, условно)'),
('booster-input-rod','Входной шток вакуумного усилителя','Booster input actuating rod','44610-46010 (состав, условно)'),
('booster-control-poppet','Клапанный элемент управления воздухом (условный)','Booster air control poppet (illustrative)','44610-46010 (состав, условно)'),
('booster-valve-spring','Возвратная пружина управляющего клапана (условная)','Booster valve spring (illustrative)','44610-46010 (состав, условно)'),
('booster-rear-bellows','Задний пылезащитный чехол входного штока','Booster rear pushrod bellows','44610-46010 (состав)'),
('booster-firewall-gasket','Прокладка вакуумного усилителя к щиту передка','Booster firewall mounting gasket','44785-16020'),
('booster-firewall-nut','Гайка крепления вакуумного усилителя к кузову','Booster firewall nut','90179-08038'),
('booster-clevis','Вилка штока вакуумного усилителя','Brake booster pedal clevis','47264-20060'),
('booster-clevis-nut','Контргайка вилки штока главного цилиндра','Booster clevis lock nut','90179-10065'),
('booster-valve-grommet','Резиновая втулка обратного клапана усилителя','Booster check valve sealing grommet','90480-24439'),
('booster-check-valve','Угловой обратный клапан вакуумной магистрали','Brake booster vacuum check valve','44730-14050'),
('booster-vacuum-hose','Вакуумный шланг впускного коллектора к усилителю','Brake booster vacuum hose','44773-46010'),
('booster-hose-clip-a','Пружинный хомут вакуумного шланга','Booster vacuum hose spring clip','96134-51500 / 96133-41500 (замена)')]
def pid(n):return 'engine.brakes.hydraulic_'+n.replace('-','_')
p=P/'parts.json';reg=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/brake-hydraulic-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 d=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local X points forward from booster, Y up or hardware native',sources=src,geometryCertainty=bc if n.startswith('booster') else mc)
 if n in ('booster-firewall-nut','master-mount-nut','booster-clevis-nut','stop-gasket','reservoir-cap-seal','spring-seat'):d['minimumTriangles']=48
 new.append(d)
ids={x['id'] for x in new};reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.brakes.hydraulic_')]+new;
intake=next(x for x in reg['parts'] if x['id']=='engine.air.manifold_intake_casting')
intake['sources']=list(dict.fromkeys(intake.get('sources',[])+[MB,PHOTO]))
port_note=' Условный отдельный вакуумный штуцер усилителя имеет открытый канал в ресивер; точная заводская позиция не измерена.'
if port_note not in intake.get('geometryCertainty',''):intake['geometryCertainty']=intake.get('geometryCertainty','')+port_note
p.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def xyz(p):return [round(x/1000,9) for x in p]
def g(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=xyz(p),rotation=[round(k,9) for k in r],explode=xyz(e),_visible=visible))
def at(g,id,n,x,y,z,e=(0,0,0),r=(0,0,0),visible=True):put(g,id,n,(x,z,-y),e,r,visible)
# Cylinder axis local X. Main cylinder rear face local x=0.
body=g('master-casting','Корпус, фланцевая прокладка и стопорный болт')
put(body,'body','master-body',e=(55,0,0))
put(body,'gasket','master-gasket',(-1,0,0),(-50,0,0))
at(body,'stop-bolt','stop-bolt',91,0,-23,(80,-70,0),(pi,0,0))
at(body,'stop-gasket','stop-gasket',91,0,-21,(35,-50,10))
res=g('reservoir','Бачок, две втулки, сетчатый фильтр, крышка и винт')
put(res,'reservoir','reservoir',(30,40,0),(35,80,0))
for j,x in enumerate((59,113),1):at(res,'grommet-'+str(j),'reservoir-grommet',x,0,34,(j*20,45,0))
at(res,'strainer','reservoir-strainer',119,0,110,(105,145,0),visible=False)
at(res,'cap','reservoir-cap',119,0,112,(100,200,0))
at(res,'cap-seal','reservoir-cap-seal',119,0,113,(80,170,0),visible=False)
at(res,'reservoir-bolt','reservoir-bolt',113,29,39,(60,65,-60),(-pi/2,0,0))
primary=g('primary','Поршень №1, две манжеты, опора и пружина')
secondary=g('secondary','Поршень №2, две манжеты, опора и пружина')
for group,n,x,L in [(primary,'primary',8,40),(secondary,'secondary',84,30)]:
 off=-80 if n=='primary' else 115
 at(group,n+'-piston',n+'-piston',x,0,0,(off,55,0),visible=False)
 at(group,n+'-cup','piston-cup',x+8,0,0,(off-35 if off<0 else off+35,70,0),visible=False)
 at(group,n+'-seal','piston-secondary-seal',x+L-4.5,0,0,(off-70 if off<0 else off+70,85,0),visible=False)
 at(group,n+'-springseat','spring-seat',x+L,0,0,(off-100 if off<0 else off+100,100,0),visible=False)
 at(group,n+'-spring',n+'-spring',x+L+1,0,0,(off-145 if off<0 else off+145,115,0),visible=False)
put(primary,'snap-ring','snap-ring',(2,0,0),(-175,0,0),visible=False)
br=g('brackets','Кронштейны и гайки крепления к усилителю')
at(br,'long-bracket','master-long-bracket',11,-29,-6,(-25,-70,65),(pi,0,0))
at(br,'short-bracket','master-short-bracket',11,29,-6,(-25,-60,-65),(pi,0,0))
for j,y in enumerate((-29,29),1):at(br,'mount-nut-'+str(j),'master-mount-nut',15,y,0,(45,20,-y*2),(0,0,-pi/2))
# booster local front mounting flange at X=0 (master shifted +1.5 mm).
shell=g('shell','Две половины корпуса, соединительный обжим')
put(shell,'front-shell','booster-front-shell',e=(120,0,0))
put(shell,'rear-shell','booster-rear-shell',e=(-120,0,0))
put(shell,'crimp','booster-crimp-ring',e=(-15,75,0))
di=g('diaphragm','Диафрагма, опорный диск, основная возвратная пружина')
put(di,'diaphragm','booster-diaphragm',e=(55,105,0),visible=False)
put(di,'power-plate','booster-power-plate',e=(-50,135,0),visible=False)
put(di,'return-spring','booster-return-spring',(-39,0,0),(155,95,0),visible=False)
control=g('control','Управляющий клапан, штоки, реактивный диск')
put(control,'hub','booster-control-hub',(-41,0,0),(-120,105,0),visible=False)
put(control,'reaction','booster-reaction-disc',(-24,0,0),(145,130,0),visible=False)
put(control,'output-rod','booster-output-rod',(-12,0,0),(205,110,0),visible=False)
put(control,'input-rod','booster-input-rod',(-85,0,0),(-215,100,0))
put(control,'poppet','booster-control-poppet',(-54,0,0),(-165,145,0),visible=False)
put(control,'poppet-spring','booster-valve-spring',(-72,0,0),(-210,155,0),visible=False)
put(control,'bellows','booster-rear-bellows',(-97,0,0),(-165,0,0))
fire=g('firewall','Прокладка и гайки моторного щита, вилка педали')
put(fire,'firewall-gasket','booster-firewall-gasket',(-99,0,0),(-140,0,0))
for j,(y,z) in enumerate([(y,z) for y in (-37,37) for z in (-37,37)],1):at(fire,'firewall-nut-'+str(j),'booster-firewall-nut',-113.5,y,z,(-160,1.7*z,-1.7*y),(0,0,-pi/2))
put(fire,'clevis','booster-clevis',(-143,0,0),(-235,0,0))
put(fire,'clevis-locknut','booster-clevis-nut',(-125,0,0),(-190,0,0),(0,0,-pi/2))
vac=g('vacuum','Обратный клапан, втулка, шланг и хомуты')
at(vac,'valve-grommet','booster-valve-grommet',-14,-54,55,(60,100,55))
at(vac,'check-valve','booster-check-valve',-18,-54,55,(95,80,70))
# Hose end is placed over the elbow spigot and leads to the dedicated
# manifold takeoff at the existing plenum in a representative route.
at(vac,'vacuum-hose','booster-vacuum-hose',3,-54,30,(85,-65,85))
at(vac,'clip-valve','booster-hose-clip-a',3,-54,32,(145,-45,80))
at(vac,'clip-manifold','booster-hose-clip-a',332,-315,82,(175,100,150))
def assembly(id,title,sub,desc,groups):
 vis=[i['id'] for g in groups for i in g['instances'] if i['_visible']]
 groups=[{**g,'instances':[{k:v for k,v in i.items() if k!='_visible'} for i in g['instances']]} for g in groups]
 return dict(id=id,title=title,subtitle=sub,group='brakes',description=desc,sources=src,direction=[1.25,.85,1.45],groups=groups,initialVisible=vis)
master=assembly('brake_master_cylinder','Главный тормозной цилиндр Toyota Raum EXZ10','Два поршня · бачок · уплотнения · крепёж',mc,[body,res,primary,secondary,br])
booster=assembly('brake_vacuum_booster','Вакуумный усилитель тормозов Toyota Raum EXZ10','Корпус · диафрагма · штоки · клапан · вакуумный шланг',bc,[shell,di,control,fire,vac])
goods=[];vis=[];sections=[]
for pref,a,dx in [('master',master,1.5),('booster',booster,0)]:
 sec=dict(id=pref,title=a['title'],sourceAssembly=a['id'],groupIds=[])
 for group in a['groups']:
  q=dict(id=pref+'__'+group['id'],title=group['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in group['instances']:
   uid=pref+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(i['position'][0]+dx/1000,9),*i['position'][1:]],'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.26 if pref=='master' else -.22,0,0]})
   if i['id'] in a['initialVisible']:vis.append(uid)
  goods.append(q)
 sections.append(sec)
unit=dict(id='brake_hydraulic_unit',title='Главный тормозной цилиндр и вакуумный усилитель Toyota Raum EXZ10',subtitle='Тандемный цилиндр · вакуумный усилитель · соединение с впуском',group='brakes',description=mc+' '+bc+' Магистраль вакуума проложена к ранее созданному впускному коллектору по оценочной трассе. Остальные тормозные магистрали и ABS добавляются отдельно.',sources=src,direction=[1.25,.85,1.45],groups=goods,initialVisible=vis,sections=sections)
# Install to right side of the firewall relative to earlier motor bay.
# Local X -> vehicle +Z; original Blender Y -> vehicle +X.
ORIGIN=(.430,.380,-.530)
def matmul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def euler(R):
 y=asin(max(-1,min(1,R[0][2])))
 if abs(R[0][2])<.9999999:x,z=atan2(-R[1][2],R[2][2]),atan2(-R[0][1],R[0][0])
 else:x,z=atan2(R[2][1],R[1][1]),0
 return [round(k,9) for k in (x,y,z)]
R=rotmat((0,-pi/2,0))
def vmap(p):return [round(-p[2],9),round(p[1],9),round(p[0],9)]
def embed(a,prefix):
 a['groups']=[x for x in a['groups'] if not x['id'].startswith(prefix+'-')]
 a['sections']=[x for x in a['sections'] if not x['id'].startswith(prefix+'-')]
 a['initialVisible']=[x for x in a['initialVisible'] if not x.startswith(prefix+'/')]
 for sec in sections:
  a['sections'].append({**sec,'id':prefix+'-'+sec['id'],'groupIds':[prefix+'-'+x for x in sec['groupIds']]})
 for group in goods:
  q=dict(id=prefix+'-'+group['id'],title=group['title'],instances=[])
  for i in group['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(x+y,9) for x,y in zip(vmap(i['position']),ORIGIN)],'rotation':euler(matmul(R,rotmat(i['rotation']))),'explode':vmap(i['explode']),'sectionExplode':[.18,.16,-.23]})
   if i['id'] in vis and i['id']!='booster/input-rod':a['initialVisible'].append(uid)
  a['groups'].append(q)
 a['sources']=list(dict.fromkeys(a['sources']+src))
 warn=' Главный тормозной цилиндр и вакуумный усилитель размещены у условного моторного щита справа; магистраль вакуума оценочно соединена с впускным коллектором, внутренние элементы усилителя иллюстративные.'
 if warn not in a['description']:a['description']+=warn
 return a
ap=P/'assemblies.json';ad=json.loads(ap.read_text());bay=next(a for a in ad['assemblies'] if a['id']=='engine_bay');embed(bay,'hydraulics')
ad['assemblies']=[a for a in ad['assemblies'] if a['id'] not in (master['id'],booster['id'],unit['id'])]+[master,booster,unit];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());vehicle=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');embed(vehicle,'bay-hydraulics')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (master,booster,unit,bay,vehicle):
 i=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(i),len(set(x['partId'] for x in i)),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
