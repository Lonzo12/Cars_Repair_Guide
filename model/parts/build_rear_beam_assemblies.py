"""Rear dead axle and lateral linkage catalog; keep separate until body datum reconciled."""
from rear_beam_datum import *
from math import pi,atan2
A='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-spring-shock-absorber-05-1997-9705-exz10'
AD='https://xparts.kbsr.co.jp/catalog/M/94b/94b52a914d169b517e73cee3663b0507.png'
AE='https://toyotaepc.com/toyota/raum/JP/rear-spring-shock-absorber?model_dir=146110'
AQ='https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/2/diagram/4804/illustration/480252C'
PHOTO='https://autoparts.beforward.jp/detail/Chassis/Axle-Beams/PA43467977/'
HUB='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-axle-shaft-hub-05-1997-9705-exz10'
DIM='https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60012598/'
src=[A,AD,AE,AQ,PHOTO,HUB,DIM,"https://spareto.com/products/blue-print-wheel-bearing-kit/adt38327","https://manuals.plus/m/c8897e90cdbd32395fdd729dfaf6ecee73f32d0d51037cdcb2dbcbc9c78a560a.pdf#page=21","https://www.nokcn-seals.com/products/38-65-11-18differential-pinion-shaft-oil-seal-for-toyota.html"]
note='Учебная реконструкция задней неприводной балки Toyota Raum EXZ10 2WD с продольными рычагами, ступичными цапфами и поперечной тягой на основе EPC. Точные размеры, форма сварных элементов, резьбы, количество и конфигурация внутренних элементов сайлентблоков и посадок не измерены. Не заводская CAD и не руководство ремонта.'
rows=[
('axle','Неприводная задняя балка с продольными рычагами и интегральными цапфами','Rear dead axle beam with integral trailing arms and spindles','42110-46010','EXZ10; одна сварная физическая единица; цапфы интегральные'),
('pivot-bushing','Резинометаллический шарнир продольного рычага задней балки','Rear trailing arm bonded pivot bushing','42110-46010 (в комплекте)','геометрия внутреннего упругого элемента условная; два физических шарнира'),
('pivot-seat','Опорная шайба заднего продольного рычага','Rear suspension arm seat','48726-46010','2 по EPC'),
('pivot-bolt','Болт крепления заднего продольного рычага','Rear trailing arm pivot bolt','90119-12159','2 по диаграмме'),
('panhard-rod','Поперечная тяга задней балки с двумя интегральными ушами','Rear lateral control rod / Panhard rod','48740-16080','EXZ10, не EXZ15'),
('panhard-bush-body','Резинометаллическая втулка поперечной тяги со стороны кузова','Body-side lateral rod bonded bushing','48740-16080 (в комплекте)','отдельная физическая вставка, размеры оценочные'),
('panhard-bush-beam','Резинометаллическая втулка поперечной тяги со стороны балки','Beam-side lateral rod bonded bushing','48740-16080 (в комплекте)','отдельная физическая вставка, размеры оценочные'),
('panhard-bolt','Болт крепления поперечной тяги','Rear lateral control rod bolt','90105-12070','1 в EPC'),
('panhard-washer','Плоская опорная шайба поперечной тяги №1','Rear lateral control rod cushion washer No.1','90201-12037','1'),
('panhard-spring-washer','Шайба поперечной тяги №2','Rear lateral control rod plate washer No.2','94612-11800','1'),
('panhard-nut','Шестигранная гайка поперечной тяги задней балки','Rear lateral control rod retaining nut','90179-12025','две в диаграмме')]
def pid(n):return 'engine.suspension.rear_beam_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,ex in rows:
 asset='public/parts/raum-5efe/rear-beam-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000; '+ex,oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; rear axle local origin at wheel axis; hardware local',sources=src,geometryCertainty=note))
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0)):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
beam=group('beam','Цельная балка, цапфы, кронштейны и передние шарниры')
put(beam,'axle','axle',e=(0,-80,-35))
for side,sg in [('lh',-1),('rh',1)]:
 x,y,z=PIVOTS[side]
 put(beam,side+'-pivot-bushing','pivot-bushing',(x,y,z),(sg*115,35,60),(0,0,sg*pi/2))
 put(beam,side+'-pivot-seat','pivot-seat',(x+sg*34,y,z),(sg*155,60,90),(0,0,sg*pi/2))
 put(beam,side+'-pivot-bolt','pivot-bolt',(x+sg*40,y,z),(sg*205,60,100),(0,0,-sg*pi/2))
lat=group('lateral','Поперечная тяга, две втулки, болт, шайбы и гайки')
theta=atan2(PAN_BEAM[1]-PAN_BODY[1],PAN_BEAM[0]-PAN_BODY[0])
put(lat,'panhard','panhard-rod',PAN_CENTRE,(0,65,-100),(0,0,theta))
for side,(x,y,z),sg in [('body',PAN_BODY,-1),('beam',PAN_BEAM,1)]:
 put(lat,'panhard-bush-'+side,'panhard-bush-'+side,(x,y,z),(sg*55,60,-150),(pi/2,0,0))
 put(lat,'panhard-nut-'+side,'panhard-nut',(x,y,z-21),(sg*110,60,-200),(pi/2,0,0))
x,y,z=PAN_BODY
put(lat,'panhard-bolt','panhard-bolt',(x,y,z+19),(-130,115,40),(pi/2,0,0))
x,y,z=PAN_BEAM
put(lat,'panhard-washer','panhard-washer',(x,y,z-15),(120,75,-155),(pi/2,0,0))
put(lat,'panhard-washer-2','panhard-spring-washer',(x,y,z+15),(100,85,40),(pi/2,0,0))
a=dict(id='rear_axle_beam',title='Задняя балка и поперечная тяга Toyota Raum EXZ10',subtitle='Неприводная балка · продольные рычаги · сайлентблоки · тяга Панара',group='suspension',description=note+' Включены только отдельные элементы балки и поперечной тяги; задние ступицы, барабанные тормоза, стойки и кузовные крепления будут добавлены отдельно. Общая компоновка кузова требует согласования положения прежнего учебного топливного бака с задней осью; эта сборка пока имеет собственные координаты.',direction=[1.3,.95,1.4],sources=src,groups=[beam,lat],initialVisible=[i['id'] for g in [beam,lat] for i in g['instances']])
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text())
v=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
warning='Задняя балка уже доступна отдельно; её место в общей компоновке требует согласования прежней позиции бака с задней осью.'
if warning not in v['description']:v['description']+=' '+warning
vd['assemblies']=[q for q in vd['assemblies'] if q['id']!=a['id']]+[a];vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
print(a['id'],len(a['initialVisible']),len(new),'new models, vehicle unchanged pending tank placement reconciliation')
