"""Original educational cylinder head assembly (EXZ10 5E-FE).
Dimensional numbers are only documented nominal values; placements estimated.
"""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
HEAD='https://xparts.kbsr.co.jp/chassis/EXZ10/cylinder-head-05-1997-9705'
CAM='https://xparts.kbsr.co.jp/chassis/EXZ10/camshaft-valve-05-1997-9705'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
rows=[
('casting','Головка блока цилиндров','Cylinder head casting','11101-19436',HEAD,None),
('gasket','Прокладка ГБЦ','Cylinder head gasket','11115-11071',HEAD,None),
('valve-intake','Впускной клапан','Intake valve','13711-11012',CAM,{'nominalLengthMin':93.15,'nominalLengthMax':93.75}),
('valve-exhaust','Выпускной клапан','Exhaust valve','13715-11030',CAM,{'nominalLengthMin':93.59,'nominalLengthMax':94.19}),
('guide-intake','Направляющая впускного клапана','Intake valve guide','11122-15030',HEAD,{'nominalLength':38.5}),
('guide-exhaust','Направляющая выпускного клапана','Exhaust valve guide',None,HEAD,{'nominalLength':40.5}),
('seat-intake','Седло впускного клапана','Intake valve seat','11131-11020',HEAD,None),
('seat-exhaust','Седло выпускного клапана','Exhaust valve seat','11135-11020',HEAD,None),
('seal-intake','Маслосъёмный колпачок впускного клапана','Intake valve stem seal',None,CAM,None),
('seal-exhaust','Маслосъёмный колпачок выпускного клапана','Exhaust valve stem seal',None,CAM,None),
('valve-spring','Пружина клапана','Valve spring','90501-25049',CAM,{'nominalFreeLength':39.8}),
('spring-seat','Опорная шайба пружины клапана','Valve spring seat','90201-16020',CAM,None),
('spring-retainer','Тарелка пружины клапана','Valve spring retainer','13741-16010',CAM,None),
('valve-keeper','Сухарь клапана (половина)','Valve split keeper',None,CAM,None),
('lifter','Толкатель клапана','Valve lifter bucket','13751-11010',CAM,{'nominalDiameterMin':27.975,'nominalDiameterMax':27.985}),
('shim','Регулировочная шайба клапана','Valve adjustment shim',None,CAM,None),
('cam-intake','Распределительный вал впускных клапанов','Intake camshaft','13501-11050',CAM,{'nominalLobeHeightMin':42.31,'nominalLobeHeightMax':42.41,'nominalFirstJournalDiameterMin':24.949,'nominalFirstJournalDiameterMax':24.965,'nominalOtherJournalDiameterMin':22.949,'nominalOtherJournalDiameterMax':22.965}),
('cam-exhaust','Распределительный вал выпускных клапанов','Exhaust camshaft',None,CAM,{'nominalLobeHeightMin':41.61,'nominalLobeHeightMax':41.71,'nominalFirstJournalDiameterMin':24.949,'nominalFirstJournalDiameterMax':24.965,'nominalOtherJournalDiameterMin':22.949,'nominalOtherJournalDiameterMax':22.965}),
('cam-cap-first','Крышка первой опоры распредвала','First cam bearing cap',None,HEAD,None),
('cam-cap','Крышка опоры распредвала','Camshaft journal bearing cap',None,HEAD,None),
('cam-subgear','Вспомогательная шестерня распредвала','Camshaft anti-backlash subgear','13529-74900',CAM,None),
('cam-wave-washer','Волнистая шайба шестерни распредвала','Camshaft subgear wave washer','90206-42001',CAM,None),
('cam-snap-ring','Стопорное кольцо вспомогательной шестерни','Camshaft subgear retaining ring',None,CAM,None),
('cam-seal','Сальник распредвала','Camshaft oil seal','90311-35035',HEAD,None),
('half-plug','Полукруглая заглушка распредвала','Camshaft semicircular plug','11183-11010',HEAD,None),
('cam-plug','Заглушка корпуса распредвала','Camshaft housing plug','11188-11010',HEAD,None),
('head-bolt','Болт ГБЦ вариант 1','Cylinder head bolt variant 1','90910-02100',HEAD,None),
('head-bolt-long','Болт ГБЦ вариант 2','Cylinder head bolt variant 2','90910-02101',HEAD,None),
('head-washer','Шайба болта ГБЦ','Cylinder head bolt washer','90201-09024',HEAD,None),
('cam-cap-bolt','Болт крышки опоры распредвала','Camshaft bearing cap bolt',None,HEAD,None),
('cover-stud','Шпилька клапанной крышки','Cylinder head cover stud','90109-06080',HEAD,None),
('screw-plug','Резьбовая заглушка ГБЦ','Cylinder head screw plug','90341-20002',HEAD,None),
('plug-gasket','Шайба резьбовой заглушки','Cylinder head plug gasket','90430-20004',HEAD,None),
('core-plug','Технологическая заглушка ГБЦ','Cylinder head core plug','96411-42800',HEAD,None),
('ring-dowel','Установочная втулка ГБЦ','Cylinder head ring dowel','90253-08003',HEAD,None),
]
def pid(s):return 'engine.cylinderhead.'+s.replace('-','_')
path=P/'parts.json';m=json.loads(path.read_text())
parts=[]
for suffix,ru,en,oem,source,dims in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция'
 if oem is None:variant+='; отдельный артикул или точный вариант не подтверждён'
 if suffix=='cam-exhaust':variant+='; EPC 13502-11010/13502-11050, выбор по дате/VIN не проверен'
 if suffix=='guide-exhaust':variant+='; EPC 11122-10040 вероятный референс, назначение требует проверки'
 if suffix.startswith('seal-'):variant+='; EPC 90913-02086/02088, соответствие цвета и стороны не подтверждено'
 if suffix=='shim':variant+='; один визуальный пример семейства 13753, не подбор толщины'
 if suffix=='cam-snap-ring':variant+='; EPC 90520-41004/47002, размерный вариант не проверен'
 if suffix in ('head-bolt','head-bolt-long'):variant+='; отличие длины и расположение только условны'
 sources=[source]+([MAN+'#page=37',MAN+'#page=38',MAN+'#page=39'] if dims else [])
 p=dict(id=pid(suffix),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/cylinderhead-'+suffix+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='local part datum, glTF Y-up; assembly transforms are illustrative',sources=sources,geometryCertainty='Manual nominal dimensions documented only when listed; all other geometry, machining, offsets and placements visual estimates. Not factory CAD, fitment, valve timing, repair or machining advice.')
 parts.append(p)
assert all((P.parent.parent/p['asset']).is_file() for p in parts)
m['parts']=[p for p in m['parts'] if not p['id'].startswith('engine.cylinderhead.')]+parts;path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
groups=[]
def group(id,title):
 g={'id':id,'title':title,'instances':[]};groups.append(g);return g['instances']
def inst(g,part,p,e,id=None,r=(0,0,0)):
 g.append(dict(id=id or part,partId=part if part.startswith('engine.') else pid(part),position=p,rotation=r,explode=e))
pi=math.pi;angle=math.radians(10)
g=group('casting','ГБЦ, прокладка и установочные детали')
inst(g,'casting',[0,0,0],[0,-.03,-.23])
inst(g,'gasket',[0,0,0],[0,-.24,-.10])
for i,x in enumerate([-.174,-.088,0,.088,.174],1):
 for j,z in enumerate([-.061,.061],1):
  inst(g,'head-bolt-long' if j==2 else 'head-bolt',[x,.094,z],[x*.13,.09,z*.9-.23],f'head_bolt_{i}_{j}')
  inst(g,'head-washer',[x,.0913,z],[x*.13,.045,z*.9-.23],f'head_washer_{i}_{j}')
for i,x in enumerate([-.17,.17],1):
 inst(g,'ring-dowel',[x,0,.06],[x*.10,-.12,-.13],f'head_dowel_{i}')
inst(g,'screw-plug',[.16,.035,.094],[.10,-.03,.17],r=(pi/2,0,0))
inst(g,'plug-gasket',[.16,.035,.094],[.06,-.03,.13],r=(pi/2,0,0))
inst(g,'core-plug',[-.16,.035,-.094],[-.09,-.03,-.19],r=(-pi/2,0,0))
# Valve local axis +Y -> outward s, glTF Z negative Blender Y. Separate banks
# move outward in exploded view; every repeated physical part has its own ID.
for i,x in enumerate([-.132,-.044,.044,.132],1):
 for side,s in [('intake',-1),('exhaust',1)]:
  g=group(f'{side}_{i}',f'Цилиндр {i} — '+('впуск' if side=='intake' else 'выпуск')+' (2 клапана)')
  for j,dx in enumerate([-.016,.016],1):
   xx=x+dx
   def pos(d):return [xx,.007+d*math.cos(angle),-s*(.0135+d*math.sin(angle))]
   def exp(d,lat=0):
    # spread twin valve columns and separate the four cylinder groups.
    return [x*.38+dx*.8,d,-s*(.16+lat)]
   r=(-s*angle,0,0);stem=93.45 if side=='intake' else 93.89
   for part,d,dy,l in [
    ('valve-'+side,0,-.225,.06),('seat-'+side,.003,-.115,.055),('guide-'+side,.031,-.05,.045),
    ('seal-'+side,.067,.045,.045),('spring-seat',.055,.08,.065),('valve-spring',.0565,.105,.07),
    ('spring-retainer',.087,.19,.07),('valve-keeper',.0875,.225,.083),
    ('lifter',.089,.27,.09),('shim',.104,.325,.095),
   ]:
    inst(g,part,pos(d),exp(dy,l),f'{side}_{i}_{j}_{part}',r)
   # Both halves are genuine instances; the second is mirrored around the valve axis.
   inst(g,'valve-keeper',pos(.0875),[x*.38+dx*.8+.015,.236,-s*.243],f'{side}_{i}_{j}_keeper_half2',(-s*angle,pi,0))
g=group('cams','Распредвалы и опоры')
for side,s in [('intake',-1),('exhaust',1)]:
 z=-s*.032
 inst(g,'cam-'+side,[0,.126,z],[0,.36,-s*.085])
 for i,x in enumerate([-.176,-.088,0,.088,.176],1):
  inst(g,'cam-cap-first' if i==1 else 'cam-cap',[x,.126,z],[x*.13,.43,-s*.085],f'{side}_cap_{i}')
  for j,dz in enumerate([-.015,.015],1):
   inst(g,'cam-cap-bolt',[x,.146,z+dz],[x*.13,.5,-s*.085+dz*.6],f'{side}_cap_bolt_{i}_{j}')
g=group('cam_drive','Шестерня распредвала, шайба, стопор и уплотнения')
inst(g,'cam-subgear',[.195,.126,-.032],[.14,.36,-.10])
inst(g,'cam-wave-washer',[.199,.126,-.032],[.20,.36,-.10])
inst(g,'cam-snap-ring',[.203,.126,-.032],[.24,.36,-.10])
inst(g,'cam-seal',[.207,.126,.032],[.23,.24,.08])
inst(g,'cam-plug',[-.20,.126,.032],[-.18,.24,.075])
inst(g,'half-plug',[-.20,.126,-.032],[-.18,.24,-.075],r=(0,0,pi/2))
g=group('cover','Клапанная крышка, свечи и уплотнения')
coverY=.126
# Existing separately modeled cover's wells are shifted +3 mm to align stations.
coverX=.003
inst(g,'engine.oil.head_cover',[coverX,coverY,0],[0,.49,0])
inst(g,'engine.oil.head_cover_gasket',[coverX,coverY,0],[0,.32,0])
inst(g,'engine.oil.filler_cap',[coverX-.174,coverY+.0745,-.048],[-.12,.56,-.03])
inst(g,'engine.oil.filler_gasket',[coverX-.174,coverY+.072,-.048],[-.12,.51,-.03])
for i,x in enumerate([-.132,-.044,.044,.132],1):
 inst(g,'engine.oil.spark_tube_gasket',[x,coverY+.048,0],[x*.12,.57,0],f'plug_seal_{i}')
 inst(g,'engine.ignition.spark_plug',[x,.026,0],[x*.23,.32,0],f'spark_plug_{i}')
for i,(x,y) in enumerate([(-.134,-.048),(.043,-.048),(.173,-.048),(-.125,.05),(.067,.05),(.113,.05)],1):
 x+=coverX
 inst(g,'cover-stud',[x,coverY-.015,-y],[x*.12,.43,-y*.70],f'cover_stud_{i}')
 inst(g,'engine.oil.cover_seal_washer',[x,coverY+.0515,-y],[x*.12,.57,-y*.70],f'cover_washer_{i}')
 inst(g,'engine.oil.cover_cap_nut',[x,coverY+.0536,-y],[x*.12,.625,-y*.70],f'cover_nut_{i}')
a=dict(id='cylinderhead',title='Головка блока цилиндров 5E-FE',subtitle='DOHC · 16 клапанов · 4 цилиндра',group='cylinderhead',description='Разборная визуальная реконструкция алюминиевой головки с камерами сгорания, проходами, направляющими, впускными и выпускными клапанами, тарелками, пружинами, сухарями, толкателями, шайбами, двумя распредвалами и их опорами. Фазы, углы, размеры клапанных тарелок, внутренние каналы, зазоры и взаимодействие деталей условны. Крышка и свечи повторно используются из каталога; ГРМ и остальной двигатель будут связаны отдельными сборками. Это не заводская CAD-модель, схема фаз или инструкция ремонта.',sources=[HEAD,CAM,MAN+'#page=37',MAN+'#page=38',MAN+'#page=39'],direction=[.65,.58,1.7],groups=groups)
# Correct assembly positions are local to head underside. Combined engine
# implementation will translate this subassembly to the shortblock deck.
path=P/'assemblies.json';m=json.loads(path.read_text());m['assemblies']=[old for old in m['assemblies'] if old['id']!=a['id']]+[a];path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print(len(parts),'new models;',sum(len(g['instances']) for g in groups),'instances;',len({i['partId'] for g in groups for i in g['instances']}),'unique including reused')
