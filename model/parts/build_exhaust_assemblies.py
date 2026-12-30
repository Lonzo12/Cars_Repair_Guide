"""Compose detailed exhaust in illustrative shared engine datum; no chassis fit claim."""
from pathlib import Path
import json,math
from exhaust_datum import *
P=Path(__file__).resolve().parent;pi=math.pi
EPC='https://xparts.kbsr.co.jp/chassis/EXZ10/exhaust-pipe-05-1997-9705-5efe-exz10'
PIC='https://xparts.kbsr.co.jp/catalog/M/4c2/4c261078a8c200781d383e7181aee4f6.png'
MEGA='https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/exhaust-pipe-17761685'
PHOTO='https://www.farpost.ru/vladivostok/zapchasti/glushitel-toyota-raum-2000-174101B250-exz10-5efe-g17679808806.html'
G1='https://masuma.parts/product/exhaust-pipe-gasket-masuma-46-1x61-7x17-mos-202-16096/'
G2='https://masuma.parts/product/exhaust-pipe-gasket-masuma-40-47-mos-161-73278/'
F='17410-1B250'; T='17430-1B210'
rows=[
 ('front-flange','Двухболтовый фланец приёмной трубы','Two-bolt downpipe flange',F,None),
 ('front-gasket','Кольцевая прокладка выпускного коллектора','Front exhaust donut gasket','90917-06080',{'innerDiameter':46.1,'outerDiameter':61.7,'height':17}),
 ('front-downpipe','Изогнутая полая приёмная труба','Bent hollow downpipe',F,None),
 ('spring','Пружина соединения приёмной трубы','Front joint compression spring','90501-35036',None),
 ('spring-bolt','Пружинный болт соединения','Front joint spring bolt','90901-05020',None),
 ('front-clamp','Хомут крепления приёмной трубы','Front pipe clamp','90461-12412',None),
 ('front-clamp-bolt','Болт переднего хомута','Front pipe clamp bolt','91631-60618',None),
 ('flex-bellows','Гофрированная наружная оболочка компенсатора','Flex joint outer bellows',F,None),
 ('flex-liner','Внутренняя открытая трубка компенсатора','Flex joint liner',F,None),
 ('flex-ferrule','Концевая обойма компенсатора','Flex joint end ferrule',F,None),
 ('front-midpipe','Труба от компенсатора к нейтрализатору','Flex to catalyst pipe',F,None),
 ('catalyst-shell','Корпус каталитического нейтрализатора','Catalyst metal housing',F,None),
 ('catalyst-cone','Конусный переход нейтрализатора','Catalyst tapered transition',F,None),
 ('catalyst-mat','Теплоизолирующий упругий мат','Catalyst support and insulation mat',F,None),
 ('catalyst-core','Керамический блок со сквозными сотами','Ceramic honeycomb substrate',F,None),
 ('catalyst-shield','Нижний штампованный теплоэкран нейтрализатора','Lower catalyst heat shield','18435-11040',None),
 ('shield-bolt','Болт теплоэкрана нейтрализатора','Catalyst shield bolt','90105-06081',None),
 ('shield-nut','Гайка теплоэкрана нейтрализатора','Catalyst shield nut','90179-06007',None),
 ('bridge-pipe','Соединительная труба к резонатору','Catalyst to resonator pipe',F,None),
 ('resonator-shell','Корпус среднего резонатора','Centre resonator shell',F,None),
 ('resonator-endplate','Торцевая крышка резонатора','Resonator endplate',F,None),
 ('resonator-core','Перфорированная труба резонатора','Resonator perforated core',F,None),
 ('resonator-packing','Звукопоглощающее наполнение резонатора','Representative resonator packing',F,None),
 ('centre-pipe','Длинная центральная труба выпуска','Long formed centre pipe',F,None),
 ('centre-gasket','Плоская прокладка соединения средней и задней труб','Centre exhaust ring gasket','90917-06081',{'innerDiameter':40.4,'outerDiameter':47,'height':5}),
 ('tail-clamp','Хомут соединения задней трубы','Rear pipe joint clamp','90461-16066',None),
 ('tail-clamp-bolt','Болт заднего хомута','Rear clamp bolt','90119-08B02',None),
 ('tail-inlet','Входная труба заднего глушителя','Rear muffler inlet bend',T,None),
 ('muffler-shell','Ребристый овальный корпус заднего глушителя','Ribbed oval rear muffler casing',T,None),
 ('muffler-endplate','Торцевая крышка заднего глушителя','Rear muffler endplate',T,None),
 ('muffler-core','Перфорированная внутренняя труба глушителя','Muffler perforated core',T,None),
 ('muffler-baffle','Внутренняя перегородка глушителя','Muffler internal baffle',T,None),
 ('muffler-packing','Условное звукопоглощающее наполнение глушителя','Representative muffler acoustic packing',T,None),
 ('tail-outlet','Изогнутая выходная труба глушителя','Rear muffler tail outlet',T,None),
 ('hanger-front','Резиновая подвеска выпускной трубы №1','Exhaust hanger No. 1','17565-11160',None),
 ('hanger-rear','Резиновая подвеска выпускной трубы №2','Exhaust hanger No. 2','17566-11150',None),
 ('hanger-hook','Приваренный пруток подвески трубы','Welded bent exhaust hanger hook',None,None),
]
def pid(n):return 'engine.exhaust.pipe_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem,dims in rows:
 src=[EPC,PIC,MEGA,PHOTO]+([G1] if n=='front-gasket' else [G2] if n=='centre-gasket' else [])
 variant='Toyota Raum EXZ10 2WD, 5E-FE, 2000 г.; визуальная реконструкция'
 if oem in (F,T):variant+='; составная часть сварного узла, не отдельный заводской артикул'
 note='Оригинальная учебная геометрия по каталожной схеме EXZ10, датам применимости и внешней фотографии. Изгибы, крепления, оболочки, внутреннее устройство, размеры и материалы ориентировочны, не заводской CAD; не спецификация ремонта, подбора, пропускной способности или установки.'
 if dims:note+=' Габарит прокладки принят по аналогу MASUMA, не измерение Toyota.'
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/exhaust-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='glTF metres Y up; local component or shared engine route datum',sources=src,geometryCertainty=note)
 assert (P.parent.parent/v['asset']).is_file(),n
 new.append(v)
ids={v['id'] for v in new};m['parts']=[v for v in m['parts'] if v['id'] not in ids]+new
known={v['id']:v for v in m['parts']};p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
g=[]
def add(id,title):
 r=dict(id=id,title=title,instances=[]);g.append(r);return r['instances']
def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0),title=None):
 p=n if n.startswith('engine.') else pid(n);assert p in known,p
 i=dict(id=id,partId=p,position=mm(pos),rotation=list(rot),explode=mm(exp))
 if title:i['nameRu']=title
 group.append(i)
a=json.loads((P/'assemblies.json').read_text());by={v['id']:v for v in a['assemblies']}
mfold=next(i for q in by['exhaust_manifold']['groups'] for i in q['instances'] if i['id']=='casting')
front=add('front-joint','Переднее пружинное соединение и приёмная труба')
man=dict(mfold,id='shared-manifold',position=[v+w for v,w in zip(mfold['position'],[0,.242,.093])],explode=[0,.22,.16]);front.append(man)
item(front,'flange','front-flange',(12,82,197),(0,-65,50))
item(front,'gasket','front-gasket',(12,94.5,197),(0,30,100))
item(front,'downpipe','front-downpipe',exp=(0,-95,85))
for i,x in enumerate((-21,43),1):
 # Existing flange bore centers at x=-21,+43 (33mm either side).
 item(front,f'spring-{i}','spring',(x,66,197),(45*(-1 if i==1 else 1),-95,75))
 item(front,f'spring-bolt-{i}','spring-bolt',(x,53,197),(80*(-1 if i==1 else 1),-140,72),(0,0,pi))
mount=add('front-clamping','Передний хомут и болт крепления')
item(mount,'front-clamp','front-clamp',(12,-80,198),(65,-45,63))
item(mount,'front-clamp-bolt','front-clamp-bolt',(43.5,-80,203),(95,-45,100),(pi/2,0,0))
flex=add('flex','Гибкое соединение: гофра, трубка и обоймы')
item(flex,'bellows','flex-bellows',(12,-210,-315),(0,-145,0));item(flex,'liner','flex-liner',(12,-210,-315),(95,55,0))
for j,z in enumerate((-242.5,-387.5),1):item(flex,f'ferrule-{j}','flex-ferrule',(12,-210,z),(60,20,(-1 if j==2 else 1)*75))
item(flex,'midpipe','front-midpipe',exp=(50,-70,-95))
cat=add('catalyst','Нейтрализатор: корпус, входы, сквозные соты и мат')
item(cat,'cat-shell','catalyst-shell',CAT,(0,-180,0));item(cat,'cat-mat','catalyst-mat',CAT,(-120,-60,0));item(cat,'cat-core','catalyst-core',CAT,(110,70,0))
item(cat,'cat-inlet','catalyst-cone',(10,-174,-531),(0,0,125))
item(cat,'cat-outlet','catalyst-cone',(10,-174,-749),(0,0,-125),(0,pi,0))
s=add('heatshield','Теплоэкран и четыре крепления')
item(s,'shield','catalyst-shield',CAT,(0,-260,0))
for j,(x,z) in enumerate([(x,z) for x in [-54,74] for z in [-574,-706]],1):
 item(s,f'shield-bolt-{j}','shield-bolt',(x,-178,z),(120 if x>0 else -120,-160,0),(0,0,pi))
 item(s,f'shield-nut-{j}','shield-nut',(x,-172,z),(95 if x>0 else -95,125,0))
r=add('resonator','Средний резонатор с открытой трубой и торцами')
item(r,'bridge','bridge-pipe',exp=(0,65,70))
item(r,'resonator-shell','resonator-shell',RESONATOR,(-150,-130,0))
item(r,'resonator-core','resonator-core',RESONATOR,(100,100,0))
item(r,'resonator-packing','resonator-packing',RESONATOR,(-100,100,0))
for j,z in enumerate((-875,-1125),1):item(r,f'resonator-end-{j}','resonator-endplate',(10,-175,z),(0,20,(-1 if j==2 else 1)*95))
c=add('centre','Длинная средняя труба и заднее соединение')
item(c,'centre-pipe','centre-pipe',exp=(0,100,100))
item(c,'centre-gasket','centre-gasket',(300,-140,-2592.5),(0,95,135))
# Clamp and bolt are separate hardware. Joint orientation conceptual.
item(c,'tail-clamp','tail-clamp',(300,-140,-2592.5),(75,-85,0),(pi/2,0,0))
item(c,'tail-clamp-bolt','tail-clamp-bolt',(332.5,-135,-2592.5),(135,-50,0),(pi,0,0))
tail=add('muffler','Задний глушитель: сварной корпус и учебный разрез')
item(tail,'tail-inlet','tail-inlet',exp=(-65,90,100))
item(tail,'muffler-shell','muffler-shell',TAIL,(0,-250,0))
item(tail,'muffler-core','muffler-core',TAIL,(120,170,0))
for j,z in enumerate((TAIL[2]+200,TAIL[2]-200),1):item(tail,f'muffler-end-{j}','muffler-endplate',(345,-166,z),(0,30,(-1 if j==2 else 1)*120))
for j,z in enumerate((TAIL[2]+80,TAIL[2]-80),1):item(tail,f'baffle-{j}','muffler-baffle',(345,-166,z),(-135,170,0))
for j,z in enumerate((TAIL[2]+100,TAIL[2]-100),1):item(tail,f'packing-{j}','muffler-packing',(345,-166,z),(135,-110,0))
item(tail,'tail-outlet','tail-outlet',exp=(60,90,-80))
h=add('hangers','Три эластичные подвески и приваренные крючки')
for j,(x,y,z,n,spacing) in enumerate([(52,-175,-1060,'hanger-front',35),(370,-166,TAIL[2]+185,'hanger-front',35),(370,-166,TAIL[2]-185,'hanger-rear',45)],1):
 item(h,f'hanger-hook-{j}','hanger-hook',(x,y+5,z),(100,100,0))
 item(h,f'hanger-{j}',n,(x,y+5+spacing/2,z),(150,150,0))
desc='Оригинальная учебная реконструкция выпуска Toyota Raum EXZ10 2WD 5E-FE 2000 г., передний сварной узел 17410-1B250, задний 17430-1B210, нижний экран 18435-11040. Прокладки, пружины, болты, хомуты и подвески по номенклатуре EPC. Сварные части и внутренность показаны независимо для понимания конструкции, а не как штатно разборные детали. Соты, резонатор и глушитель представляют типовую внутреннюю конструкцию, не измеренную Toyota. Трасса, посадки, размеры и крепления к кузову оценочные. Не заводской CAD или руководство по ремонту.'
def assembly(id,title,subtitle,groups,initial=None):
 v=dict(id=id,title=title,subtitle=subtitle,group='exhaust',description=desc,sources=[EPC,PIC,MEGA,PHOTO,G1,G2],direction=[1.6,.9,1.1],groups=groups)
 if initial is not None:v['initialVisible']=initial
 return v
# Full assembly stays standalone so underbody route does not shrink the engine image.
newa=[
 assembly('exhaust_front_connection','Переднее соединение выпуска Toyota Raum','Коллектор · прокладка · пружины · приёмная труба',g[:2]),
 assembly('exhaust_catalyst','Гибкое соединение и нейтрализатор','Гофра · нейтрализатор · теплоэкран · резонатор',g[2:6]),
 assembly('exhaust_tail','Задняя часть выпускной системы','Средняя труба · глушитель · подвески',g[6:]),
 assembly('exhaust_system','Выпускная система Toyota Raum EXZ10','Приёмная труба · нейтрализатор · резонатор · глушитель · крепления',g),
]
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in newa}]+newa
(P/'assemblies.json').write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
for q in newa:
 l=[i for g in q['groups'] for i in g['instances']];print(q['id'],len(l),len({i['partId'] for i in l}))
print('New physical models:',len(new))
