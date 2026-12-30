"""Compose the current EXZ10 engine bay visual layout from original physical assets.

Positions are preliminary estimates in a shared chassis coordinate system.
Hose inventory is deliberately kept as a separate layout until routing and
mounts can be validated, rather than displaying impossible hose connections.
"""
import json,math
from secondary_drive_datum import centres,SECONDARY_X
from pathlib import Path
P=Path(__file__).resolve().parent
path=P/'assemblies.json';m=json.loads(path.read_text())
by={a['id']:a for a in m['assemblies']}
parts={p['id'] for p in json.loads((P/'parts.json').read_text())['parts']}
pi=math.pi
# A standalone physical inventory of five coolant hoses plus the actual
# repeated clips listed in ToyotaEPC. Their engine bay routes are not claimed.
def part(name):return 'engine.cooling.radiator_'+name.replace('-','_')
def make(i,p,t,r=(0,0,0),e=(0,0,0)):
 assert p in parts
 return dict(id=i,partId=p,position=t,rotation=r,explode=e)
hose_groups=[]
# Separate layout locations in local metres; the second clip at each endpoint
# follows the illustrative hose path, not the real chassis mounting.
for id,title,pid,clip,a,end,rot0,rot1 in [
 ('upper','Верхний патрубок радиатора',part('hose-upper'),part('main-hose-clamp'),[0,0,0],[.072,.104,-.078],(pi/2,0,0),(0,0,0)),
 ('lower','Нижний патрубок радиатора',part('hose-lower'),part('main-hose-clamp'),[.16,0,0],[.133,.195,-.070],(pi/2,0,0),(0,0,0)),
 ('inlet','Входной шланг',part('hose-inlet'),part('inlet-hose-clamp'),[.33,0,0],[.12,.080,0],(0,0,-pi/2),(0,0,-pi/2)),
 ('bypass_one','Перепускной шланг №1','engine.cooling.bypass_hose','engine.cooling.bypass_clamp',[.52,0,0],[.059,.061,0],(0,0,0),(0,0,pi/2)),
 ('bypass_two','Перепускной шланг №2',part('hose-bypass-two'),'engine.cooling.bypass_clamp',[.68,0,0],[.108,.015,0],(0,0,0),(0,0,pi/2)),
]:
 # Earlier clamp shape is X axis; new radiator clamp shapes are +Y axis.
 el=[a[k]+end[k] for k in range(3)]
 hose_groups.append(dict(id=id,title=title,instances=[
  make(id+'_hose',pid,a,e=(0,0,0)),
  make(id+'_clamp_1',clip,a,rot0,e=(-.035,0,.045)),
  make(id+'_clamp_2',clip,el,rot1,e=(.035,.035,0))
 ]))
sources=['https://toyotaepc.com/toyota/raum/JP/radiator-water-outlet?model_dir=146110','https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-water-outlet-05-1997-9705']
hoses=dict(id='cooling_hose_set',title='Шланги охлаждения и хомуты',subtitle='Пять магистралей · десять хомутов',group='cooling',description='Раздельная учебная раскладка пяти шлангов и двух хомутов каждого по каталожной номенклатуре EXZ10. Это не штатная прокладка магистралей. Изгибы и посадки условные; точное расположение на машине будет уточняться по источникам. Шланг расширительного бачка находится в сборке самого бачка и здесь не повторяется.',sources=sources,direction=[.65,1.1,1.45],groups=hose_groups)
by[hoses['id']]=hoses
# Coordinate basis shared by engine_core: X = crankshaft, Y = up, Z =
# toward vehicle front (exhaust side). Water pump and alternator visual
# datums start from original monolithic 5E-FE geometry, transformed to
# the new positive-X timing face. Radiator, starter and reserve offsets
# are rough visual placement, not chassis measurement.
def mat_xyz(v):
 x,y,z=v;c=math.cos;s=math.sin
 a,b=c(x),s(x);d,e=c(y),s(y);f,g=c(z),s(z)
 return [[d*f,-d*g,e],[a*g+b*e*f,a*f-b*e*g,-b*d],[b*g-a*e*f,b*f+a*e*g,a*d]]
def mul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def mv(a,v):return [sum(a[i][k]*v[k] for k in range(3)) for i in range(3)]
def angles(a):
 y=math.asin(max(-1,min(1,a[0][2])))
 if abs(a[0][2])<.9999999:x=math.atan2(-a[1][2],a[2][2]);z=math.atan2(-a[0][1],a[0][0])
 else:x=math.atan2(a[2][1],a[1][1]);z=0
 return [round(v,9) for v in [x,y,z]]
def R(v):return [round(x,8) for x in v]
secondary_centres=centres()
ac_offset=[SECONDARY_X,*secondary_centres[1][1:]]
ps_offset=[SECONDARY_X,*secondary_centres[2][1:]]
specs=[
 ('engine_core','Двигатель — блок, ГБЦ, ГРМ, масляный насос',[0,0,0],[0,0,0],[0,-.06,-.27],.60,None),
 ('ignition_system','Зажигание DIS-2 — катушки, провода, свечи',[0,0,0],[0,0,0],[-.36,.30,.02],.7,None),
 ('intake_manifold','Впускной коллектор',[0,.242,-.093],[0,0,0],[0,.13,-.35],.7,None),
 ('throttle_body','Дроссельный узел',[-.153,.386,-.198],[0,0,0],[-.34,.15,-.31],.72,{'housing','gasket','cam','spring','shaft-washer','shaft-nut','TPS','isc-housing','isc-cover','throttle_nut_1','throttle_nut_4','throttle_bolt_2','throttle_bolt_3'}),
 ('air_cleaner','Воздушный фильтр и воздухозабор',[-.492,.343,-.204],[0,pi,0],[-.40,.09,-.20],.68,{'case','cap','clip-1','clip-2','hose','inlet','resonator','clamp-cleaner','clamp-throttle','clamp-resonator','case-bolt-1','case-bolt-2','inlet-bracket','inlet-bolt','bracket-bolt','connector-bracket','connector-bolt','connector-nut'}),
 ('fuel_delivery','Топливная рампа и форсунки',[0,.323,-.115],[0,0,0],[0,.24,-.25],.7,{'rail','regulator','damper',*(f'injector_{n}' for n in range(1,5)),*(f'injector_oring_{n}' for n in range(1,5)),*(f'injector_insulator_{n}' for n in range(1,5)),*(f'spacer_{n}' for n in range(1,3)),*(f'rail_bolt_{n}' for n in range(1,3))}),
 ('fuel_filter_supply','Топливный фильтр и подающая магистраль',[-.390,.150,-.300],[0,0,0],[-.26,-.12,-.32],.68,{'shell','base','outlet','bracket','mount-bolt-1','mount-bolt-2','band-bolt','band-nut','filter-union-bolt','filter-gasket-1','filter-gasket-2','supply-hose','rail-gasket-1','rail-gasket-2'}),
 ('exhaust_manifold','Выпускной коллектор и теплоэкран',[0,.242,.093],[0,0,0],[0,.05,.32],.68,None),
 ('exhaust_front_connection','Переднее соединение выпуска и приёмная труба',[0,0,0],[0,0,0],[0,-.12,.30],.65,None),
 ('oxygen_sensor_interface','Лямбда-зонд на выпуске',[0,0,0],[0,0,0],[.11,.10,.38],.67,None),
 ('pcv_intake_interface','Вентиляция картера PCV и впуск',[0,0,0],[0,0,0],[.05,.26,-.15],.67,None),
 ('intake_air_temperature_interface','Датчик температуры воздуха',[0,0,0],[0,0,0],[-.35,.23,-.24],.67,None),
 ('water_pump','Водяной насос',[.197,.17646899,.06166927],[0,0,0],[.31,.02,.09],.70,{'pump-coupling','pump-front','pump-gasket','pump-pulley','pump-hub',*(f'pulley_nut_{n}' for n in range(1,4)),*(f'front_bolt_{n}' for n in range(1,6))}),
 ('thermostat_inlet','Термостат и входная трубка',[-.218,.145,-.115],[0,pi,0],[-.32,.04,-.1],.68,{'thermostat-housing','thermostat-inlet','inlet-pipe','inlet-pipe-clamp','inlet-pipe-bolt','cover_bolt_1','cover_bolt_2'}),
 ('alternator_70','Генератор 70 А',[.240,.12997985,.17172520],[0,0,-pi/2],[.30,.10,.22],.70,{'front_frame','rear_frame','rear_cover','pulley','pulley_nut','stator'}),
 ('accessory_drive','Привод генератора и помпы 4PK820',[.263,0,0],[0,0,0],[.32,.13,.12],.70,None),
 ('ac_compressor','Компрессор кондиционера и муфта',ac_offset,[0,0,0],[.12,-.16,-.43],.68,{'clutch-rotor','clutch-friction-disc','clutch-hub','centre-bolt','front-housing','chamber','rear-cover','stator-case','stator-connector','stator-lead','mount-bracket',*(f'clutch-strap-{i}' for i in range(1,4)),*(f'clutch-rivet-{i}-{j}' for i in range(1,4) for j in [1,2]),*(f'cap-bolt-{i}' for i in range(1,5)),*(f'compressor-bolt-{i}' for i in range(1,4)),*(f'bracket-bolt-{i}' for i in range(1,5))}),
 ('power_steering_pump_core','Насос ГУР и его крепления',ps_offset,[0,0,0],[.22,.22,-.40],.68,{'pulley','pulley-nut','front-housing','rear-cover','snap-cover','pressure-union','suction-union','pump-bracket','adjusting-strut','mount-spacer','pivot-bolt','lower-pump-mount-bolt','adjusting-bolt','lock-nut',*(f'suction-bolt-{i}' for i in range(1,3)),*(f'strut-bolt-{i}' for i in range(1,3)),*(f'bracket-bolt-{i}' for i in range(1,4)),*(f'adjust-nut-{i}' for i in range(1,3))}),
 ('secondary_accessory_drive','Привод ГУР и кондиционера 4PK1100',[SECONDARY_X,0,0],[0,0,0],[.42,0,-.24],.68,None),
 ('starter_08','Стартер — рядом с картером маховика',[-.235,.02,.145],[0,0,-pi/2],[-.35,-.04,.19],.70,{'drive_housing','yoke','rear_frame','rear_cover','solenoid','terminal_nut'}),
 ('radiator_module','Радиатор, вентилятор и теплообменник АКПП',[0,.125,.390],[0,0,0],[0,0,.46],.64,None),
 ('coolant_reservoir','Расширительный бачок',[.360,-.075,.280],[0,-pi/2,0],[.34,.03,.30],.60,{'tank','cap','bracket','bracket_bolt'}),
 ('cooling_hose_set','Шланги и хомуты — отдельная раскладка, не монтаж',[-.34,.04,-.30],[0,0,0],[0,-.08,-.30],.72,set()),
]
groups=[];sections=[];initial=[];ids=set(); by_id={}
# Three physical pulleys are already present as the original engine,
# pump and alternator instances. In the drive's separate illustration they
# are reused, not three extra physical pulleys in this engine bay.
aliases={
 'oxygen_sensor_interface/shared-manifold':'exhaust_manifold/casting',
 'pcv_intake_interface/shared-cover':'engine_core/cylinderhead/engine.oil.head_cover',
 'pcv_intake_interface/shared-intake':'intake_manifold/casting',
 'intake_air_temperature_interface/shared-cap':'air_cleaner/cap',
 'exhaust_front_connection/shared-manifold':'exhaust_manifold/casting',
 **{f'fuel_filter_supply/shared-{n}':f'fuel_delivery/{n}' for n in ['rail','damper','regulator']},
 **{f'ignition_system/plug-{n}':f'engine_core/cylinderhead/spark_plug_{5-n}' for n in range(1,5)},
 'accessory_drive/crank-pulley':'engine_core/timing_drive/engine.shortblock.crank_pulley',
 'accessory_drive/pump-pulley':'water_pump/pump-pulley',
 'accessory_drive/alternator-pulley':'alternator_70/pulley',
 'secondary_accessory_drive/secondary-crank-pulley':'engine_core/timing_drive/engine.shortblock.crank_pulley_secondary',
 'secondary_accessory_drive/compressor-pulley':'ac_compressor/clutch-rotor',
 'secondary_accessory_drive/ps-pulley':'power_steering_pump_core/pulley',
}
for key in aliases:assert key.startswith(('accessory_drive/','secondary_accessory_drive/','ignition_system/','fuel_filter_supply/','exhaust_front_connection/','oxygen_sensor_interface/','pcv_intake_interface/','intake_air_temperature_interface/'))

for source,title,offset,rot,explode,scale,overview in specs:
 a=by[source];r=mat_xyz(rot)
 if overview is None:overview=set(a.get('initialVisible') or (i['id'] for g in a['groups'] for i in g['instances']))
 # Some standalone catalog IDs are the full stable part ID rather than slug.
 # Include physical instances by name explicitly, never by part count.
 sec={'id':source,'title':title,'sourceAssembly':source,'groupIds':[]};sections.append(sec)
 shared=[v for k,v in aliases.items() if k.startswith(source+'/')]
 if shared:sec['sharedInstanceIds']=shared
 for orig in a['groups']:
  g=dict(id=source+'__'+orig['id'],title=orig['title'],instances=[])
  for i in orig['instances']:
   id=source+'/'+i['id'];assert id not in ids and i['partId'] in parts
   pos=mv(r,i['position']);e=mv(r,i['explode'])
   if id in aliases:
    actual=by_id[aliases[id]]
    assert actual['partId']==i['partId'],(id,actual)
    if i.get('nameRu'):actual['nameRu']=i['nameRu']
    assert max(abs(x-y) for x,y in zip(actual['position'],[x+y for x,y in zip(pos,offset)]))<1e-6,(id,actual['position'],pos)
    continue
   ids.add(id)
   j={**i,'id':id,'sourceAssembly':source,'sourceInstanceId':i['id'],'position':R([x+y for x,y in zip(pos,offset)]),'rotation':angles(mul(r,mat_xyz(i['rotation']))),'explode':R([x*scale+y for x,y in zip(e,explode)]),'sectionExplode':explode}
   g['instances'].append(j);by_id[id]=j
   # Source ID fallback for pump/thermostat uses same names from builder.
   if i['id'] in overview:initial.append(id)
  if g['instances']:groups.append(g);sec['groupIds'].append(g['id'])
raw=sum(len(g['instances']) for source,*_ in specs for g in by[source]['groups'])
assert raw-len(aliases)==len(ids) and len(initial)==len(set(initial)) and set(initial)<=ids
bay=dict(id='engine_bay',title='Моторный отсек Toyota Raum — компоновка систем',subtitle='Двигатель · впуск · выпуск · топливо · ремённый привод · охлаждение',group='engine_core',description='Предварительная единая учебная компоновка уже созданных физических узлов: ядро двигателя, система зажигания DIS-2, впускной и выпускной коллекторы, передняя часть выпускной трубы, лямбда-зонд, клапан PCV с шлангом до впуска, датчик температуры воздуха, дроссельный узел, воздушный фильтр с впускным трактом, топливная рампа, фильтр и подающая магистраль, водяной насос, термостат, стартер, генератор, оба ременных привода 4PK820 и 4PK1100, насос ГУР, компрессор кондиционера, радиатор и расширительный бачок. Узлы размещены ориентировочно по каталожным позициям и прежней наглядной модели 5E-FE; точные посадочные координаты не подтверждены. Схема двух ремней по руководству; насос ГУР и кондиционер расположены по другую сторону генератора и помпы, визуальные межосевые расстояния скомпонованы без измерения заводских координат. Воздушный тракт совмещён с условным входным горлом дросселя, посадки и расположение креплений кузова оценочные. Картер коробки передач, бачок ГУР и его магистрали, полная выпускная магистраль (отдельная учебная сборка), кузов и фактическая трасса шлангов ещё предстоят; шланги и хомуты представлены отдельной раскладкой вне начального вида; неподключённый шланг бачка также скрыт по умолчанию. Разборка и независимый выбор всех имеющихся физических компонентов доступны; шесть общих шкивов двух ременных приводов, четыре свечи зажигания, три детали топливной рампы, выпускной и впускной коллекторы, крышка ГБЦ и крышка воздушного фильтра сведены к исходным физическим экземплярам, без дублирования. Не заводской CAD, не полная машина и не регламент ремонта.',sources=list(dict.fromkeys(s for source,*_ in specs for s in by[source].get('sources',[]))),direction=[1.3,.9,-1.6],groups=groups,sections=sections,initialVisible=initial,physicalAliases=aliases)
m['assemblies']=[x for x in m['assemblies'] if x['id'] not in (bay['id'],hoses['id'])]
m['assemblies'].append(hoses)
m['assemblies'].insert(0,bay)
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
allinst=[i for g in groups for i in g['instances']]
print('engine bay:',len(ids),'physical instances',len({i['partId'] for i in allinst}),'unique GLBs, overview',len(initial),'instances',len({i['partId'] for i in allinst if i['id'] in initial}),'unique')
print('initial per system',[(s[0],sum(i.startswith(s[0]+'/') for i in initial)) for s in specs])
