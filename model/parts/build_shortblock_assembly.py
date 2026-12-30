"""Visual EXZ10 5E-FE short block: standalone parts and exploded placement.
Sources identify parts and a few nominal dimensions, not factory CAD.
"""
import json, math
from pathlib import Path
P=Path(__file__).resolve().parent
BLOCK='https://xparts.kbsr.co.jp/chassis/EXZ10/cylinder-block-05-1997-9705'
CRANK='https://xparts.kbsr.co.jp/chassis/EXZ10/crankshaft-piston-05-1997-9705'
PUMP='https://xparts.kbsr.co.jp/chassis/EXZ10/engine-oil-pump-05-1997-9705'
REAR='https://xparts.kbsr.co.jp/chassis/EXZ10/timing-gear-cover-rear-end-plate-05-1997-9705'
MANUAL='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
# asset suffix | Russian name | English name | OEM (or set reference) | reference group
rows=[
('cylinder-block','Блок цилиндров','Cylinder block','11401-19599',BLOCK),
('main-cap','Крышка коренного подшипника','Main bearing cap',None,BLOCK),
('main-bearing-upper','Верхний коренной вкладыш','Upper main bearing shell','11701-11012-01',CRANK),
('main-bearing-lower','Нижний коренной вкладыш','Lower main bearing shell','11701-11012-01',CRANK),
('crankshaft','Коленчатый вал','Crankshaft','13401-11040',CRANK),
('thrust-washer','Упорное полукольцо коленвала','Crankshaft thrust half washer','11011-11010',CRANK),
('connecting-rod','Шатун','Connecting rod body','13201-19088',CRANK),
('rod-cap','Крышка шатуна','Connecting rod cap',None,CRANK),
('rod-bearing-upper','Верхний шатунный вкладыш','Upper rod bearing shell','13041-11010-01',CRANK),
('rod-bearing-lower','Нижний шатунный вкладыш','Lower rod bearing shell','13041-11010-01',CRANK),
('piston','Поршень','Piston body','13101-11121-01',CRANK),
('piston-pin','Поршневой палец','Wrist pin',None,CRANK),
('piston-ring-top','Первое компрессионное кольцо','Top compression ring','13011-11140',CRANK),
('piston-ring-second','Второе компрессионное кольцо','Second compression ring','13011-11140',CRANK),
('oil-ring-rail','Диск маслосъёмного кольца','Oil control ring rail','13011-11140',CRANK),
('oil-ring-expander','Расширитель маслосъёмного кольца','Oil ring expander','13011-11140',CRANK),
('crank-timing-pulley','Зубчатый шкив коленвала','Crank timing pulley','13521-11030',CRANK),
('crank-timing-guide','Направляющая ремня ГРМ','Timing belt guide','13566-11020',CRANK),
('crank-key','Шпонка коленвала','Crankshaft key','90280-05005',CRANK),
('crank-pulley','Шкив коленвала','Crankshaft pulley','13470-11030',CRANK),
('crank-pulley-secondary','Дополнительный шкив коленвала','Secondary crank pulley','44319-10011',CRANK),
('front-crank-seal','Передний сальник коленвала','Front crankshaft oil seal','90311-35040',PUMP),
('rear-crank-seal','Задний сальник коленвала','Rear crankshaft oil seal','90311-80012',REAR),
('rear-seal-retainer','Держатель заднего сальника','Rear oil seal retainer','11381-10021',REAR),
('core-plug-1','Заглушка блока №1','Cylinder block core plug No.1','96411-62500',BLOCK),
('core-plug-2','Заглушка блока №2','Cylinder block core plug No.2','96411-63000',BLOCK),
('core-plug-3','Заглушка блока №3','Cylinder block core plug No.3','96411-63500',BLOCK),
('dowel-small','Малый установочный штифт','Small locating dowel','90250-06068',BLOCK),
('dowel-large','Большой установочный штифт','Large locating dowel','90250-10017',BLOCK),
('dowel-ring-large','Большая установочная втулка','Large ring dowel','90253-15003',BLOCK),
('dowel-ring-small','Малая установочная втулка','Small ring dowel','90253-12001',BLOCK),
('water-drain-cock','Кран слива ОЖ блока','Cylinder block water drain cock','90345-52001',BLOCK),
('dipstick-guide-oring','Уплотнение трубки щупа','Dipstick guide O-ring','96721-19010',BLOCK),
('main-cap-bolt','Болт крышки коренного подшипника','Main bearing cap bolt','90105-10007',BLOCK),
('rod-bolt','Болт шатуна','Connecting rod bolt','13265-10022',CRANK),
('rod-nut','Гайка шатуна','Connecting rod nut','90179-08014',CRANK),
('crank-pulley-bolt','Центральный болт шкива','Crankshaft pulley bolt','90105-12051',CRANK),
('secondary-pulley-bolt','Болт дополнительного шкива','Secondary pulley bolt','91611-60820',CRANK),
('oil-pan-bolt','Болт масляного поддона','Oil pan bolt','90119-06719',BLOCK),
('oil-pan-stud','Шпилька масляного поддона','Oil pan stud','90116-06151',BLOCK),
('oil-pan-nut','Гайка масляного поддона','Oil pan nut','90179-06106',BLOCK),
]
def part_id(s):return 'engine.shortblock.'+s.replace('-','_')
parts=[]
for suffix,ru,en,oem,source in rows:
 variant='EXZ10 5E-FE; визуальная интерпретация каталога'
 if oem is None:variant+='; физическая часть узла, отдельный артикул не подтверждён'
 if oem in ('11701-11012-01','13041-11010-01','13101-11121-01'):variant+='; условная размерная группа 01, не подбор детали'
 if oem=='13011-11140':variant+='; отдельная физическая часть комплекта колец, артикул комплекта'
 dims={'cylinder-block':{'nominalCylinderBore':74},'crankshaft':{'nominalMainJournalDiameter':50,'nominalRodJournalDiameter':43,'nominalStroke':87}}.get(suffix)
 p=dict(id=part_id(suffix),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/shortblock-'+suffix+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='local component datum; assembled placement in assemblies.json; glTF metres',sources=[source]+([MANUAL] if suffix in ('cylinder-block','crankshaft','connecting-rod','piston','piston-pin','piston-ring-top','piston-ring-second','oil-ring-rail','oil-ring-expander') else []),geometryCertainty='Nominal dimensions only where documented; all other shape, scale, machining, hole locations and placement illustrative. Not factory CAD or a dimensional/repair specification.')
 if suffix=="crank-key":p["minimumTriangles"]=150 # small bevelled key, deliberately simple
 parts.append(p)
path=P/'parts.json';m=json.loads(path.read_text());m['parts']=[p for p in m['parts'] if not p['id'].startswith('engine.shortblock.')]+parts
assert all((P.parent.parent/p['asset']).is_file() for p in parts)
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
groups=[]
def group(key,title):
 g={'id':key,'title':title,'instances':[]};groups.append(g);return g['instances']
def inst(g,part,pos,exp,id=None,rot=(0,0,0)):
 g.append(dict(id=id or part,partId=part if part.startswith('engine.') else part_id(part),position=pos,rotation=rot,explode=exp))
pi=math.pi
flip=(pi,0,0)
g=group('block','Литой блок цилиндров')
inst(g,'cylinder-block',[0,0,0],[0,.24,-.28])
g=group('main_bearings','Коренные опоры и крепёж')
for i,x in enumerate([-.176,-.088,0,.088,.176],1):
 inst(g,'main-cap',[x,0,0],[x*.18,-.16,.065],f'cap_{i}')
 inst(g,'main-bearing-upper',[x,0,0],[x*.18,.10,.09],f'main_upper_{i}')
 inst(g,'main-bearing-lower',[x,0,0],[x*.18,-.095,.09],f'main_lower_{i}')
 for j,z in enumerate([-.037,.037],1):
  inst(g,'main-cap-bolt',[x,-.034,z],[x*.18,-.24,z*1.7+.065],f'main_bolt_{i}_{j}',flip)
for i,x in enumerate([-.014,.014],1):
 for j,rot in enumerate([(0,0,0),flip],1):
  inst(g,'thrust-washer',[x,0,0],[x*4,.065 if j==1 else -.07,.12],f'thrust_{i}_{j}',rot)
g=group('crankshaft','Коленчатый вал')
inst(g,'crankshaft',[0,0,0],[0,0,.02])
for i,x in enumerate([-.132,-.044,.044,.132],1):
 y=.0435 if i in (1,4) else -.0435
 g=group('cylinder_'+str(i),'Цилиндр '+str(i)+' — поршень и шатун')
 spread=x*.52
 inst(g,'connecting-rod',[x,y,0],[spread,.14,.21],f'rod_{i}')
 inst(g,'rod-cap',[x,y,0],[spread,-.035,.21],f'rod_cap_{i}')
 inst(g,'rod-bearing-upper',[x,y,0],[spread,.083,.21],f'rod_upper_{i}')
 inst(g,'rod-bearing-lower',[x,y,0],[spread,.033,.21],f'rod_lower_{i}')
 for j,z in enumerate([-.028,.028],1):
  inst(g,'rod-bolt',[x,y+.030,z],[spread,.09,.21+2.2*z],f'rod_bolt_{i}_{j}')
  inst(g,'rod-nut',[x,y-.033,z],[spread,-.09,.21+2.2*z],f'rod_nut_{i}_{j}')
 pin=y+.1305
 inst(g,'piston',[x,pin,0],[spread,.26,.22],f'piston_{i}')
 inst(g,'piston-pin',[x,pin,0],[spread+.055,.19,.35],f'piston_pin_{i}')
 for part,dy,exp,j in [('piston-ring-top',.0233,.43,1),('piston-ring-second',.0183,.39,1),('oil-ring-rail',.0116,.32,1),('oil-ring-expander',.0125,.35,1),('oil-ring-rail',.0134,.37,2)]:
  inst(g,part,[x,pin+dy,0],[spread,exp,.22],f'{part}_{i}_{j}')
g=group('pulleys','Шкивы, шпонка и передний сальник')
inst(g,'front-crank-seal',[.205,0,0],[.10,0,-.03])
inst(g,'crank-timing-pulley',[.213,0,0],[.16,0,0])
inst(g,'crank-timing-guide',[.230,0,0],[.21,0,0])
inst(g,'crank-key',[.215,0,-.014],[.17,.11,0])
inst(g,'crank-pulley',[.247,0,0],[.29,0,0])
inst(g,'crank-pulley-secondary',[.267,0,0],[.38,0,0])
inst(g,'crank-pulley-bolt',[.280,0,0],[.48,0,0],rot=(0,0,-pi/2))
for j in range(4):
 a=j*pi/2;inst(g,'secondary-pulley-bolt',[.275,.029*math.cos(a),.029*math.sin(a)],[.42,.028*math.cos(a),.028*math.sin(a)],f'secondary_bolt_{j+1}',(0,0,-pi/2))
g=group('rear_seal','Задний сальник и держатель')
inst(g,'rear-crank-seal',[-.187,0,0],[-.16,0,0])
inst(g,'rear-seal-retainer',[-.187,0,0],[-.23,0,0])
g=group('block_fittings','Заглушки, штифты и кран')
for j,z in enumerate([-.093,.093],1):
 for k,x in enumerate([-.088,0,.088],1):
  inst(g,'core-plug-'+str(k),[x,.114,z],[x*.18,.24,z*1.7-.28],f'plug_{j}_{k}',(0,pi if z>0 else 0,0))
for k,(part,x,y,z) in enumerate([('dowel-small',.19,.16,.06),('dowel-large',-.19,.08,-.06),('dowel-ring-large',-.19,.105,.055),('dowel-ring-small',.19,.11,-.055)],1):
 inst(g,part,[x,y,z],[.15 if x>0 else -.15,.24,-.28],f'dowel_{k}')
inst(g,'water-drain-cock',[.13,.08,.093],[.10,.20,.20],rot=(pi/2,0,0))
inst(g,'dipstick-guide-oring',[.11,.015,.094],[.12,.10,.23])
g=group('sump','Поддон и крепёж')
inst(g,'engine.oil.pan',[0,-.029,0],[0,-.36,0])
inst(g,'engine.oil.drain_plug',[-.12,-.1686,-.04],[0,-.44,0])
inst(g,'engine.oil.drain_washer',[-.12,-.1606,-.04],[0,-.40,0])
for i,x in enumerate([-.172,-.086,0,.086,.172]):
 for j,z in enumerate([-.10,.10]):
  inst(g,'oil-pan-bolt',[x,-.033,z],[0,-.41,z*.33],f'pan_bolt_{i}_{j}',flip)
for i,x in enumerate([-.176,.176],1):
 inst(g,'oil-pan-stud',[x,-.029,0],[0,-.22,0],f'pan_stud_{i}')
 inst(g,'oil-pan-nut',[x,-.045,0],[0,-.43,0],f'pan_nut_{i}')
a=dict(id='shortblock',title='Блок цилиндров и КШМ 5E-FE',subtitle='4 цилиндра · 74 × 87 мм · 1,5 л',group='shortblock',description='Разборная визуальная модель: литой блок с открытыми цилиндрами и постелями, коленвал, вкладыши, шатуны и поршни с кольцами, сальники, заглушки, шкивы и отдельный крепёж. Положение поршней показывает одну фазу вращения. Номинальный диаметр цилиндров 74 мм и ход 87 мм; прочие размеры, размещение, количество показанных крепёжных элементов и сопряжения оценочные. Масляный насос, ГБЦ и часть периферии будут отдельными сборками. Это не заводская CAD-модель или порядок ремонта.',sources=[BLOCK,CRANK,PUMP,REAR,MANUAL],direction=[1,.45,1.6],groups=groups)
path=P/'assemblies.json';m=json.loads(path.read_text());m['assemblies']=[old for old in m['assemblies'] if old['id']!=a['id']]+[a];path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print(len(parts),'new parts;',sum(len(g['instances']) for g in groups),'instances;',len({i['partId'] for g in groups for i in g['instances']}),'unique including reused')
