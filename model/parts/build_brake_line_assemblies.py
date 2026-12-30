"""Register provisional brake pipe geometry, without a claimed hydraulic schematic."""
from pathlib import Path
from math import pi,asin,atan2,sqrt
import json
from brake_line_datum import *
from front_arm_datum import mat
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-tube-clamp-05-1997-9705-exz10'
D='https://xparts.kbsr.co.jp/catalog/M/bb8/bb85d70c3f03a437da779563a6746804.png'
Q='https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/brake-tube-clamp-17761751'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=126'
A='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=121'
B='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=133'
src=[E,D,Q,M,A,B]
cert='Оригинальная учебная визуальная реконструкция тормозных трубок и креплений Toyota Raum EXZ10 2000 2WD по EPC и руководству. Реальные размеры, назначение отдельных портов, заводская трасса и гидравлическая схема не измерены/не подтверждены. Только визуальная модель, не заводская CAD, не инструкция по тормозному ремонту и не схема подключения.'
rows=[
('pressure-valve','Четырёхпортовый регулятор давления задних тормозов','Four-port brake proportioning valve','47150-33020'),
('pressure-valve-bolt','Болт крепления регулятора давления','Proportioning valve mounting bolt','91515-60645'),
('flare-nut','Накидная гайка развальцованной тормозной трубки','Brake tube captive flare nut',None),
('banjo-bolt','Полый болт штуцера переднего тормозного шланга','Front flexible brake hose banjo bolt','90401-10015'),
('banjo-washer','Медная уплотнительная шайба тормозного шланга','Front brake hose crush washer','90430-10074'),
('front-union-1','Штуцер тормозной трубки с крепёжной площадкой №1','Front brake tube union with mounting tab No.1','90412-10116'),
('front-union-2','Штуцер тормозной трубки с крепёжной площадкой №2','Front brake tube union with mounting tab No.2','90412-10169'),
('clip-double','Двухканальный зажим тормозных трубок (условная форма)','Two-line brake tube support clip','47371-46010'),
('clip-triple','Трёхканальный зажим тормозных трубок (условная форма)','Three-line brake tube support clip','47371-16050'),
('clip-single','Одиночный держатель тормозной трубки (условная форма)','Single brake tube support clip','90461-06055'),
('hose-retaining-clip','Пружинный фиксатор тормозного шланга','Brake hose retaining fork clip','90468-08035 / 90468-A0007'),
('tube-support-bolt','Болт крепления держателя тормозной трубки','Brake tube clip mounting bolt','91651-B0614 / 91651-60614 (вариант)')]
for j,ref in enumerate(['47311-46030','47312-46030','47313-46030','47314-10230','47315-46030','47316-46030','47317-46030','47318-46010'],1):rows.append((f'front-tube-{j}',f'Передняя жёсткая тормозная трубка №{j} (оценочная трасса)',f'Front brake tube No.{j} (illustrative route)',ref))
for j in range(1,5):rows.append((f'rear-tube-{j}',f'Задняя жёсткая тормозная трубка №{j} (оценочная трасса)',f'Rear brake tube No.{j} (illustrative route)',f'4732{j}-46010'))
rows += [('front-hose-rh','Правый передний гибкий тормозной шланг с серьгой','Right front flexible brake hose','90947-02813'),('front-hose-lh','Левый передний гибкий тормозной шланг с серьгой','Left front flexible brake hose','90947-02814'),('rear-hose','Задний гибкий тормозной шланг (два одинаковых экземпляра)','Rear flexible brake hose','90947-02637')]
def pid(n):return 'engine.brakes.lines_'+n.replace('-','_')
p=P/'parts.json';reg=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/brake-lines-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres; tube origin is first route point, hardware native',sources=src,geometryCertainty=cert+( ' Условная отдельная форма: точный порт назначения не подтверждён, не устанавливается в общей машине.' if n in UNPLACED else ''),minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.brakes.lines_')]+new
for s in ('lh','rh'):
 q=next(x for x in reg['parts'] if x['id']=='engine.brakes.front_brake_body_'+s)
 q['sources']=list(dict.fromkeys(q.get('sources',[])+src))
 warn=' Добавлено отдельное условное открытое гнездо давления и опорная площадка для полого болта шланга; размеры не измерены.'
 if warn not in q['geometryCertainty']:q['geometryCertainty']+=warn
for q in reg['parts']:
 if q['id'] in ['engine.brakes.rear_drum_cylinder_lh','engine.brakes.rear_drum_cylinder_rh','engine.brakes.rear_drum_abs_sensor_lh','engine.brakes.rear_drum_abs_sensor_rh','engine.brakes.rear_drum_backing_lh','engine.brakes.rear_drum_backing_rh']:
  q['sources']=list(dict.fromkeys(q.get('sources',[])+src))
  warn=' Условная площадка давления и трасса кабеля согласованы с визуальными трубками; заводской монтаж и размеры не подтверждены.'
  if warn not in q['geometryCertainty']:q['geometryCertainty']+=warn
p.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def g(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,p,r=(0,0,0),e=(0,80,0)):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
def unit(a,b):
 v=[y-x for x,y in zip(a,b)];norm=sqrt(sum(x*x for x in v));return [x/norm for x in v]
def rot_x(d):return (0,atan2(-d[2],d[0]),asin(max(-1,min(1,d[1]))))
def rot_y(d):return (atan2(d[2],d[1]),0,-asin(max(-1,min(1,d[0]))))
front=g('front','Передние жёсткие тормозные трубки — оценочная укладка')
rear=g('rear','Две длинные задние трубки и два коротких участка')
det=g('detached','Отдельные каталожные трубки: неизвестная точная трасса')
frontflex=g('front-flex','Передние гибкие шланги, полые болты, шайбы и штуцеры')
rearflex=g('rear-flex','Два задних гибких шланга')
valve=g('p-valve','Регулятор давления и крепление')
supports=g('supports','Держатели трубок под днищем')
extra=g('loose-hardware','Отдельные держатели оценочного профиля')
def line(g,n,route,anchor=None):
 origin=route[0];off=[0,0,0] if anchor is None else [a-b for a,b in zip(anchor,origin)]
 put(g,n,n,[a+b for a,b in zip(origin,off)],e=(15,75 if g is not rear else -70,20))
 for j,(p,pnext) in enumerate([(route[0],route[1]),(route[-1],route[-2])],1):
  d=unit(p,pnext);pos=[x+6.6*y+z for x,y,z in zip(p,d,off)]
  put(g,n+'/nut-'+str(j),'flare-nut',pos,rot_x(d),(30,125 if g is not rear else -105,25))
for j,(n,route) in enumerate(FRONT_ROUTES.items()):
 if n in UNPLACED:line(det,n,route,(0,520+j*16,-650))
 else:line(front,n,route)
for n,route in REAR_ROUTES.items():line(rear,n,route)
for j,(s,sg) in enumerate([('lh',-1),('rh',1)],1):
 n='front-hose-'+s;put(frontflex,n,n,FRONT_HOSES[n][0],e=(sg*80,80,0))
 u=UNION_LH if s=='lh' else UNION_RH
 put(frontflex,'union-'+s,'front-union-'+str(j),u,(0,0,pi/2),(sg*40,70,0))
 span=24 if j==1 else 20
 put(frontflex,'union-mount-bolt-'+s,'tube-support-bolt',(u[0]+span,u[1]+4,u[2]),e=(sg*70,65,0))
 put(frontflex,'hose-clip-'+s,'hose-retaining-clip',u,e=(sg*55,28,0))
 inst=I['frontbrakes/'+s+'/body'];R=mat(inst['rotation']);d=[-R[k][0] for k in range(3)]
 for name,x in [('washer-inner',-91.8),('washer-outer',-100.2)]:
  put(frontflex,name+'-'+s,'banjo-washer',apply('frontbrakes/'+s+'/body',(x,-10,-sg*10)),rot_y(d),(sg*32,80,0))
 put(frontflex,'banjo-bolt-'+s,'banjo-bolt',apply('frontbrakes/'+s+'/body',(-101.1,-10,-sg*10)),rot_y(d),(sg*56,90,0))
 put(rearflex,'rear-hose-'+s,'rear-hose',REAR_HOSE_START[s],e=(sg*70,-60,0))
 put(rearflex,'rear-hose-clip-'+s,'hose-retaining-clip',REAR_HOSE_START[s],e=(sg*45,-85,0))
put(valve,'pressure-valve','pressure-valve',PVALVE,e=(85,30,0))
for j,z in enumerate((-522,-578),1):put(valve,'mount-bolt-'+str(j),'pressure-valve-bolt',(450,21,z),e=(120,70,20))
for j,z in enumerate((-840,-1120,-1500,-1860),1):
 put(supports,'clip-'+str(j),'clip-double',(448.5,-156,z),e=(60,-120,0))
 put(supports,'bolt-'+str(j),'tube-support-bolt',(448.5,-149,z),e=(65,-170,0))
put(extra,'clip-triple','clip-triple',(0,560,-735),e=(-30,55,0))
put(extra,'clip-single','clip-single',(42,560,-735),e=(40,55,0))
goods=[front,frontflex,valve,rear,rearflex,supports,det,extra];visible=[i['id'] for q in goods if q not in (det,extra) for i in q['instances']]
a=dict(id='brake_pipe_network',title='Тормозные магистрали Toyota Raum EXZ10',subtitle='Трубки · гибкие шланги · регулятор давления · штуцеры и крепления',group='brakes',description=cert+' Трубки №3 и №8 представлены отдельно: точные соединения не подтверждены. Назначение остальных соединений и трассы также условные, без проверки гидравлической функции. Кузовные опоры будут уточнены после создания кузова.',sources=src,direction=[1.35,.9,1.5],groups=goods,initialVisible=visible)
def embed(target,bay=False):
 prefix='brakelines' if not bay else 'brakelines-bay'
 target['groups']=[q for q in target['groups'] if not q['id'].startswith(prefix+'-')]
 target['sections']=[q for q in target['sections'] if not q['id'].startswith(prefix+'-')]
 target['initialVisible']=[x for x in target['initialVisible'] if not x.startswith(prefix+'/')]
 sets=[('front','Передние трубки и шланги',[front,frontflex]),('valve','Регулятор давления',[valve])]
 if not bay:sets.append(('rear','Задние трубки и шланги',[rear,rearflex,supports]))
 for key,title,gs in sets:
  target['sections'].append(dict(id=prefix+'-'+key,title=title,sourceAssembly=a['id'],groupIds=[prefix+'-'+q['id'] for q in gs]))
  for q in gs:
   group=dict(id=prefix+'-'+q['id'],title=q['title'],instances=[])
   for i in q['instances']:
    uid=prefix+'/'+i['id'];group['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.32,.18,.25]})
    target['initialVisible'].append(uid)
   target['groups'].append(group)
 target['sources']=list(dict.fromkeys(target['sources']+src));note=' Оценочно размещены тормозные магистрали и регулятор; трубки №3 и №8 не установлены, точная гидравлическая схема не подтверждена.'
 if note not in target['description']:target['description']+=note
ap=P/'assemblies.json';ad=json.loads(ap.read_text());bay=next(x for x in ad['assemblies'] if x['id']=='engine_bay');embed(bay,True);ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');embed(car);vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in [a,bay,car]:
 i=[i for q in x['groups'] for i in q['instances']];print(x['id'],len(i),len({v['partId'] for v in i}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
