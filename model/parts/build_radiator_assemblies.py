"""Original educational radiator, fan motor, reservoir and cooling components."""
import json,math
from math import sin,cos,pi
from pathlib import Path
P=Path(__file__).resolve().parent
T='https://toyotaepc.com/toyota/raum/JP/radiator-water-outlet?model_dir=146110'
X='https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-water-outlet-05-1997-9705'
F='https://www.fenixcooling.co.nz/products/toy2225pa26a'
M='https://www.megazip.net/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahssk-912732/radiator-water-outlet-17761680'
# Kit reference denotes a physical subpart, not an individually orderable item.
rows=[
 ('tube','Плоская трубка сердцевины радиатора','Radiator core flat coolant tube','16403-11820','core'),
 ('fin-strip','Гофрированная лента оребрения радиатора','Radiator core corrugated fin strip','16403-11820','core'),
 ('header-plate','Коллекторная пластина сердцевины радиатора','Radiator header plate','16403-11820','core'),
 ('side-rail','Боковой профиль сердцевины радиатора','Radiator side rail','16403-11820','core'),
 ('upper-tank','Верхний бачок радиатора','Radiator upper tank','16400-11820','kit'),
 ('lower-tank','Нижний бачок радиатора','Radiator lower tank','16400-11820','kit'),
 ('tank-gasket','Прокладка бачка радиатора','Radiator tank perimeter gasket',None,'unknown'),
 ('crimp-tab','Обжимной лепесток коллектора радиатора','Radiator header crimp tab','16403-11820','kit'),
 ('fan-wheel','Крыльчатка вентилятора радиатора','Cooling fan molded wheel','16361-11030',''),
 ('fan-shroud','Диффузор вентилятора радиатора','Cooling fan shroud','16711-11260',''),
 ('motor-can','Корпус электродвигателя вентилятора','Cooling fan motor housing','16363-11110','kit'),
 ('motor-magnet','Ферритовый магнит электродвигателя вентилятора','Cooling fan motor permanent magnet','16363-11110','kit'),
 ('motor-armature','Якорь электродвигателя вентилятора','Cooling fan motor armature and commutator','16363-11110','kit'),
 ('motor-bearing','Подшипник электродвигателя вентилятора','Cooling fan motor bearing','16363-11110','kit'),
 ('motor-endplate','Задняя крышка электродвигателя вентилятора','Cooling fan motor endplate','16363-11110','kit'),
 ('motor-brush-holder','Щёткодержатель электродвигателя вентилятора','Cooling fan motor brush carrier','16363-11110','kit'),
 ('motor-brush','Графитовая щётка электродвигателя вентилятора','Cooling fan motor carbon brush','16363-11110','kit'),
 ('motor-brush-spring','Пружина щётки электродвигателя вентилятора','Cooling fan motor brush spring','16363-11110','kit'),
 ('motor-connector','Разъём электродвигателя вентилятора','Cooling fan motor connector and pigtail','16363-11110','kit'),
 ('motor-screw','Винт корпуса электродвигателя вентилятора','Cooling fan motor housing screw',None,'unknown'),
 ('shroud-bolt','Болт диффузора вентилятора','Cooling fan shroud mounting bolt','90099-04117',''),
 ('support-bolt','Болт верхней опоры радиатора','Radiator upper support bolt','90119-06802',''),
 ('fan-nut','Гайка крыльчатки вентилятора','Cooling fan wheel lock nut','90099-05164',''),
 ('pressure-cap-shell','Корпус крышки радиатора','Radiator pressure cap shell','16401-72090','kit'),
 ('pressure-cap-seal','Уплотнение крышки радиатора','Radiator cap gasket','16401-72090','kit'),
 ('pressure-cap-valve','Тарелка клапана крышки радиатора','Radiator cap valve plate','16401-72090','kit'),
 ('pressure-cap-valve-seal','Эластичное уплотнение клапана крышки радиатора','Radiator cap valve seal','16401-72090','kit'),
 ('pressure-cap-spring','Пружина крышки радиатора','Radiator cap valve spring','16401-72090','kit'),
 ('pressure-cap-pin','Шток крышки радиатора','Radiator cap centre pin','16401-72090','kit'),
 ('upper-support','Верхняя опора радиатора','Radiator upper support','16533-11050',''),
 ('lower-support','Нижняя резиновая опора радиатора','Radiator lower support','90916-04004',''),
 ('reserve-tank','Расширительный бачок системы охлаждения','Coolant reserve tank','16470-11090',''),
 ('reserve-cap','Крышка расширительного бачка','Coolant reserve tank cap','16405-11090',''),
 ('reserve-bracket','Кронштейн расширительного бачка','Coolant reserve tank mounting bracket','16611-11050',''),
 ('hose-upper','Верхний шланг радиатора','Radiator inlet hose','16571-11240',''),
 ('hose-lower','Нижний шланг радиатора','Radiator outlet hose','16572-11260',''),
 ('hose-inlet','Входной шланг системы охлаждения','Water inlet hose','16262-10040',''),
 ('hose-bypass-two','Перепускной шланг №2','Water bypass hose No.2','16264-11080',''),
 ('hose-reserve','Шланг расширительного бачка','Coolant reserve tank hose','90445-12078',''),
 ('main-hose-clamp','Хомут верхнего и нижнего патрубка радиатора','Radiator hose spring clamp','90467-31003',''),
 ('inlet-hose-clamp','Хомут входного шланга охлаждения','Water inlet hose spring clamp','90467-34003',''),
 ('reserve-hose-clamp','Хомут шланга расширительного бачка','Coolant reserve tank spring clamp','90467-11085',''),
 ('at-oil-cooler','Масляный теплообменник АКПП в радиаторе','Automatic transmission oil cooler','16491-16310',''),
 ('at-cooler-fitting','Штуцер теплообменника АКПП','Automatic transmission cooler fitting',None,'unknown'),
 ('at-cooler-oring','Уплотнительное кольцо теплообменника АКПП','Automatic transmission cooler O-ring','16492-62060',''),
 ('at-cooler-washer','Шайба теплообменника АКПП','Automatic transmission cooler washer','16493-74520',''),
 ('at-cooler-nut','Гайка штуцера теплообменника АКПП','Automatic transmission cooler flare nut','16495-70420',''),
]
def pid(s):return 'engine.cooling.radiator_'+s.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for name,ru,en,oem,kind in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция'
 if kind in ('core','kit'):variant+='; физический компонент узла '+str(oem)+', не утверждается отдельный артикул'
 if kind=='unknown':variant+='; отдельный артикул не подтверждён'
 if name.startswith('pressure-cap-'):variant+='; один каталожный вариант крышки, применимость уточнить по номеру кузова'
 if name=='inlet-hose-clamp':variant+='; 05/1997–04/2002, поздний вариант 90467-34004'
 if kind=='core':variant+='; ориентир по габаритам сердцевины аналога Fenix TOY2225-PA26A 628×325×26 мм; шаг трубок и лент условный'
 sources=[T,X,M]+([F] if kind=='core' or name in ('upper-tank','lower-tank') else [])
 new.append(dict(id=pid(name),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/radiator-'+name+'.glb',variant=variant,oemReference=oem,dimensionsMm={'equivalentCoreTubeAndFinWidth':628,'equivalentCoreTubeAndFinHeight':325,'equivalentCoreThickness':26} if name=='tube' else None,origin='local visual datum; glTF Y-up, metres',sources=sources,geometryCertainty='Original education model based on EPC and Fenix replacement core nominal dimensions, not exact OEM measurements. Geometry, number of tubes, corrugations, magnets, wire turns, valve structure, routing, clearances and placement illustrative. No flow, electrical, pressure or repair simulation.'))
assert all((P.parent.parent/x['asset']).is_file() for x in new)
m['parts']=[x for x in m['parts'] if not x['id'].startswith('engine.cooling.radiator_')]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
allparts={x['id'] for x in m['parts']}
def groups():
 gs=[];initial=[]
 def g(id,title):
  x={'id':id,'title':title,'instances':[]};gs.append(x);return x['instances']
 def i(g,part,pos,exp,id=None,r=(0,0,0),visible=True):
  def conv(v):return [round(v[0]/1000,8),round(v[2]/1000,8),round(-v[1]/1000,8)]
  part=part if part.startswith('engine.') else pid(part)
  id=id or part
  assert part in allparts
  g.append(dict(id=id,partId=part,position=conv(pos),rotation=r,explode=conv(exp)))
  if visible:initial.append(id)
 return gs,initial,g,i
gs,initial,g,i=groups()
core=g('core_tubes','Сердцевина: плоские трубки')
pitch=(628-3.2)/69;positions=[-312.4+j*pitch for j in range(70)]
for j,x in enumerate(positions):
 i(core,'tube',[x,0,0],[x*.18,-45,0],f'tube_{j+1:02d}')
fins=g('core_fins','Сердцевина: гофрированное оребрение')
for j,x in enumerate(positions[:-1]):
 i(fins,'fin-strip',[x+pitch/2,0,0],[x*.18,45,0],f'fin_strip_{j+1:02d}')
frame=g('core_frame','Сердцевина: коллекторы и боковые профили')
for j,s in enumerate([-1,1],1):
 i(frame,'header-plate',[0,0,s*164],[0,0,s*60],f'header_{j}')
 i(frame,'side-rail',[s*320,0,0],[s*52,0,0],f'side_rail_{j}')
tanks=g('tanks','Бачки и уплотнения')
i(tanks,'upper-tank',[0,0,166],[0,0,150],'upper-tank')
i(tanks,'lower-tank',[0,0,-166],[0,0,-150],'lower-tank',(pi,0,0))
for j,s in enumerate([-1,1],1):
 i(tanks,'tank-gasket',[0,0,166*s],[0,0,s*90],f'tank_gasket_{j}')
crimp=g('crimps','Обжимные лепестки коллекторов')
for j,s in enumerate([-1,1],1):
 for k in range(22):
  x=-308+k*29.3
  for side in [-1,1]:
   i(crimp,'crimp-tab',[x,side*26,166*s],[x*.07,side*55,s*75],f'crimp_{j}_{side}_{k+1}',(pi if s<0 else 0,0,0))
fan=g('fan','Диффузор и крыльчатка')
i(fan,'fan-shroud',[0,30,0],[0,170,0],'fan-shroud')
i(fan,'fan-wheel',[-125,51,0],[-45,225,0],'fan-wheel')
i(fan,'fan-nut',[-125,65,0],[-45,265,0],'fan-nut',(pi/2,0,0))
for j,(x,z) in enumerate([(x,z) for x in [-310,310] for z in [-154,154]],1):
 i(fan,'shroud-bolt',[x,34,z],[x*.1,185,z*.1],f'shroud_bolt_{j}',(pi/2,0,0))
motor=g('motor','Электродвигатель и внутренние детали')
# Fan motor datum along Blender Y; nose faces wheel.
i(motor,'motor-can',[-125,66,0],[-38,275,0],'motor-can')
for j in range(4):
 i(motor,'motor-magnet',[-125,70,0],[-38+62*cos(j*pi/2),310,62*sin(j*pi/2)],f'magnet_{j+1}',(0,0,j*pi/2),False)
i(motor,'motor-armature',[-125,66,0],[-38,350,0],'motor-armature',visible=False)
for j,y in enumerate([63,112],1):i(motor,'motor-bearing',[-125,y,0],[-38,280+j*75,0],f'motor_bearing_{j}',visible=False)
i(motor,'motor-brush-holder',[-125,109,0],[-38,400,0],'motor-brush-holder',visible=False)
for j,s in enumerate([-1,1],1):
 i(motor,'motor-brush',[-125+s*21,112,0],[-38+s*70,410,0],f'motor_brush_{j}',visible=False)
 i(motor,'motor-brush-spring',[-125+s*28,112,0],[-38+s*92,410,0],f'motor_spring_{j}',visible=False)
i(motor,'motor-endplate',[-125,114,0],[-38,440,0],'motor-endplate')
i(motor,'motor-connector',[-84,109,0],[35,420,0],'motor-connector')
for j in range(3):
 a=j*math.tau/3
 i(motor,'motor-screw',[-125+35*cos(a),116,35*sin(a)],[-38+55*cos(a),473,55*sin(a)],f'motor_screw_{j+1}',(pi/2,0,0))
cap=g('cap','Крышка радиатора и детали клапана')
for name,z,e,show in [('pressure-cap-shell',222,240,True),('pressure-cap-seal',217,205,False),('pressure-cap-valve',196,125,False),('pressure-cap-valve-seal',194,105,False),('pressure-cap-spring',197,155,False),('pressure-cap-pin',195,175,False)]:
 i(cap,name,[235,0,z],[25,0,e],name,visible=show)
mount=g('mounts','Верхние и нижние опоры')
for j,s in enumerate([-1,1],1):
 i(mount,'upper-support',[s*295-20,0,219],[s*30,0,180],f'upper_support_{j}')
 i(mount,'support-bolt',[s*295-47,0,222],[s*30,0,215],f'support_bolt_{j}')
 i(mount,'lower-support',[s*295,0,-224],[s*35,0,-186],f'lower_support_{j}')
at=g('at_cooler','Внутренний теплообменник АКПП')
i(at,'at-oil-cooler',[0,0,-185],[0,0,-220],'at-oil-cooler',visible=False)
for j,s in enumerate([-1,1],1):
 for name,z,exp in [('at-cooler-fitting',-205,-245),('at-cooler-oring',-206,-266),('at-cooler-washer',-209,-287),('at-cooler-nut',-218,-306)]:
  i(at,name,[s*210,0,z],[s*40,0,exp],f'{name}_{j}',visible=name=='at-cooler-nut')
# Hose positions deliberately not asserted until vehicle placement; separate
# catalogue entries and dedicated local reservoir/hoses assembly.
a=dict(id='radiator_module',title='Радиатор, вентилятор и теплообменник АКПП',subtitle='Сердцевина · бачки · электродвигатель · крепления',group='cooling',description='Визуальная разборная реконструкция радиатора EXZ10: 628×325×26 мм по сердцевине аналога Fenix (не штатный заводской размер), отдельные трубки и гофрированные ленты, коллекторы, бачки, вентилятор, физические части условного электродвигателя, клапан крышки, опоры и теплообменник АКПП. Скрытые компоненты можно выбирать по узлам. Число трубок и лопасти визуальные, размеры крепежа, охлаждающие каналы, посадки, расположение и тип мотора оценочные. Не регламент ремонта.',sources=[T,X,M,F],direction=[.8,.5,-1.6],groups=gs,initialVisible=initial)
gs,initial,g,i=groups()
r=g('reservoir','Расширительный бачок, крышка и кронштейн')
i(r,'reserve-tank',[0,0,0],[-30,0,0],'tank')
i(r,'reserve-cap',[0,0,171],[0,0,74],'cap')
i(r,'reserve-bracket',[0,39,60],[25,80,0],'bracket')
i(r,'support-bolt',[0,42,102],[25,110,0],'bracket_bolt',(pi/2,0,0))
i(r,'hose-reserve',[0,0,188],[0,-65,90],'reserve_hose')
i(r,'reserve-hose-clamp',[0,3,187],[0,-35,115],'reserve_clamp',(pi/2,0,0))
i(r,'reserve-hose-clamp',[165,130,282],[30,25,50],'reserve_clamp_far',(0,0,pi/2))
b=dict(id='coolant_reservoir',title='Расширительный бачок и шланг охлаждения',subtitle='Бачок · крышка · шланг · крепления',group='cooling',description='Физические детали расширительного бачка и его крепления по EXZ10 EPC. Форма бачка и трубки, размеры, материал и положение крепления визуально оценочные. Отдельные магистрали радиатора, входной и перепускной шланги доступны в каталоге; их трассы будут уточняться в общей компоновке.',sources=[T,X,M],direction=[1,.65,1.4],groups=gs)
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id'] not in (a['id'],b['id'])]+[a,b];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
for obj in (a,b):
 instances=[j for g in obj['groups'] for j in g['instances']]
 assert len({j['id'] for j in instances})==len(instances)
 print(obj['id'],len(instances),'instances',len({j['partId'] for j in instances}),'unique')
print(len(new),'new models')
