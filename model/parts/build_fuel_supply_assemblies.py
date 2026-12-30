"""EXZ10 fuel filter, feed hose and illustrative in-tank pump assemblies."""
from pathlib import Path
import json, math
from fuel_supply_datum import FILTER,RAIL,BANJO_TOP,BANJO_RAIL
P=Path(__file__).resolve().parent;pi=math.pi
EPC='https://toyotaepc.com/toyota/raum/JP/fuel-injection-system?model_dir=146110'
PIC='https://toyotaepc.com/diagrams/JP_A2/220292B.webp'
X='https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-injection-system-05-1997-9705'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=26'
MANN='https://www.mann-filter.com/en/catalog/search-results/product.html/wk614/24x_mann-filter.html'
HKT='https://www.hkt-jp.com/en/images/In_tank_pump_catalog.pdf#page=37'
HKTPIC='https://www.hkt-jp.com/en/images/In_tank_pump_catalog.pdf#page=4'
HELLA='https://www.hella.com/partnerworld/assets/documents/1835_Kurz-Info_Fuel_Feed_Unit_EN.pdf#page=1'
MAS='https://masuma.parts/find-car-parts/toyota-raum-exz10-1598/fuel-pump-118/?fromCMF=1'
rows=[
 ('filter-shell','Наружный корпус топливного фильтра','Fuel filter outer shell','23300-19395',{'outerDiameter':56}),
 ('filter-base','Нижняя завальцованная крышка со входом','Crimped filter inlet base','23300-19395',{'outerDiameter':71}),
 ('filter-outlet','Выходной штуцер и фиксирующий упор','Filter outlet fitting and stopper','23300-19395',None),
 ('filter-media','Складчатый фильтрующий элемент','Pleated filter media','23300-19395',None),
 ('filter-core','Перфорированная опорная трубка фильтра','Perforated centre support tube','23300-19395',None),
 ('filter-endplate','Торцевая шайба фильтрующего элемента','Filter element end disc','23300-19395',None),
 ('filter-element-seal','Уплотнение фильтрующего элемента','Filter element seal','23300-19395',None),
 ('filter-bracket','Кронштейн и обжимная лента фильтра','Filter support band and bracket','23300-19395',None),
 ('filter-mount-bolt','Болт крепления фильтра','Filter mounting bolt','91635-60625',None),
 ('filter-band-bolt','Болт стяжки ленты','Filter band bolt',None,None),
 ('filter-band-nut','Гайка стяжки ленты','Filter band nut',None,None),
 ('filter-gasket','Медная шайба штуцера фильтра','Fuel filter union gasket','90430-12026',None),
 ('filter-union-bolt','Полый соединительный болт фильтра','Fuel filter hollow union bolt','90401-12097',None),
 ('filter-supply-hose','Топливный шланг №1 с двумя наконечниками','No.1 fuel supply hose with two banjos','23271-11300',None),
 ('rail-gasket','Уплотнительная шайба соединения рампы','Fuel rail union gasket','23279-74010',None),
 ('return-pipe','Топливная трубка №1','No.1 formed fuel pipe','23801-11120',None),
 ('return-union-bolt','Полый соединительный болт трубки №2','No.2 union bolt','90401-08004',None),
 ('return-gasket','Уплотнительная шайба трубки №2','No.2 fuel pipe gasket','90430-08014',None),
 ('pump-shell','Металлическая обойма бензонасоса','Fuel pump metal outer case','23221-11050',None),
 ('pump-inlet-cover','Входная крышка насоса','Pump inlet cover','23221-11050',None),
 ('pump-chamber','Нижняя камера насосной части','Pump lower chamber','23221-11050',None),
 ('pump-impeller','Крыльчатка насосной части','Representative pump impeller','23221-11050',None),
 ('pump-partition','Разделительная пластина насосной части','Pump motor partition','23221-11050',None),
 ('pump-bushing','Втулка вала электродвигателя','Motor shaft bushing','23221-11050',None),
 ('pump-shaft','Вал ротора бензонасоса','Pump motor armature shaft','23221-11050',None),
 ('pump-magnet','Секторный магнит статора','Motor stator magnet segment','23221-11050',None),
 ('pump-rotor-core','Пакет пластин ротора','Laminated rotor core','23221-11050',None),
 ('pump-windings','Обмотка ротора','Motor rotor winding assembly','23221-11050',None),
 ('pump-commutator','Коллектор электродвигателя','Motor commutator','23221-11050',None),
 ('pump-brush-carrier','Щёткодержатель насоса','Pump brush carrier','23221-11050',None),
 ('pump-brush','Угольная щётка с выводом','Motor carbon brush','23221-11050',None),
 ('pump-brush-spring','Пружина щётки','Brush tension spring','23221-11050',None),
 ('pump-outlet-cover','Крышка с выходным патрубком','Pump outlet and connector cover','23221-11050',None),
 ('pump-terminal','Вывод электрического разъёма','Pump electrical terminal','23221-11050',None),
 ('pump-valve-seat','Седло обратного клапана','Non-return valve seat','23221-11050',None),
 ('pump-valve-ball','Шарик обратного клапана','Non-return valve ball','23221-11050',None),
 ('pump-valve-spring','Пружина обратного клапана','Non-return valve spring','23221-11050',None),
 ('pump-seal','Уплотнение торца насоса','Pump end seal','23221-11050',None),
 ('pump-strainer','Сетчатый фильтр бензонасоса','Fuel pump inlet strainer','23217-74030',None),
 ('pump-strainer-clip','Стопор сетчатого фильтра','Fuel pump strainer retainer','23229-16010',None),
 ('pump-cushion','Резиновая опора бензонасоса','Fuel pump cushion','23249-74610',None),
 ('pump-hose','Шланг бензонасоса','Fuel pump short hose','23239-74010',None),
 ('pump-hose-clip','Пружинный хомут шланга насоса','Fuel pump hose clip','90467-12067',None),
]
def pid(n):return 'engine.fuel.supply_'+n.replace('-','_') if not n.startswith('pump-') else 'engine.fuel.pump_'+n[5:].replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem,dims in rows:
 pump=n.startswith('pump-')
 sources=[X,EPC]+([HKT,HKTPIC,HELLA,MAS] if pump else [PIC,MAN,MANN])
 variant='EXZ10 5E-FE, визуальная реконструкция'
 if oem in ('23300-19395','23221-11050'):variant+='; отдельная составная часть узла, не отдельный заводской артикул'
 note=('Форма по номенклатуре EPC и внешним видам аналога HKT/MASUMA, внутренности насоса показаны по типовой конструкции из разреза HELLA. Состав, размеры, форма рабочих элементов и материалы условные; не спецификация давления, производительности, электрических параметров или ремонта.' if pump else 'Форма по EPC и руководству Toyota; наружный габарит аналога MANN WK614/24x (56/71×122 мм) используется для корпуса. Внутренности, геометрия креплений, болтов, уплотнений и трасса магистрали условные; не заводской CAD, не инструкция ремонта, подбора или затяжки.')
 v=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/fuel-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=dims,origin='local visual assembly datum; glTF metres, Y up',sources=sources,geometryCertainty=note)
 if n=='pump-terminal':v['minimumTriangles']=100
 assert (P.parent.parent/v['asset']).is_file(),n
 new.append(v)
ids={v['id'] for v in new};m['parts']=[v for v in m['parts'] if v['id'] not in ids]+new
known={v['id']:v for v in m['parts']};p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
def groups():
 g=[]
 def add(id,title):
  r=dict(id=id,title=title,instances=[]);g.append(r);return r['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0),title=None):
  p=n if n.startswith('engine.') else pid(n);assert p in known
  i=dict(id=id,partId=p,position=mm(pos),rotation=list(rot),explode=mm(exp))
  if title:i['nameRu']=title
  group.append(i)
 return g,add,item
g,add,i=groups();shell=add('housing','Наружный корпус и завальцованные крышки')
i(shell,'shell','filter-shell',exp=(90,100,0));i(shell,'base','filter-base',exp=(0,-120,0));i(shell,'outlet','filter-outlet',exp=(0,155,0))
internal=add('media','Учебный разрез неразборного фильтра')
i(internal,'media','filter-media',exp=(-70,85,0));i(internal,'core','filter-core',exp=(-145,80,0))
for j,y in enumerate((-33,33),1):
 i(internal,f'endplate-{j}','filter-endplate',(0,y,0),(0,(-1 if j==1 else 1)*95,48))
 i(internal,f'element-seal-{j}','filter-element-seal',(0,y+(-1 if j==1 else 1)*2.2,0),(0,(-1 if j==1 else 1)*130,70))
mounts=add('mounts','Обжимная лента и крепления')
i(mounts,'bracket','filter-bracket',(0,-12,0),(-110,-10,-45))
for j,z in enumerate((-20,20),1):i(mounts,f'mount-bolt-{j}','filter-mount-bolt',(-35,-12,z),(-155,-45,z*2),(0,0,-pi/2))
i(mounts,'band-bolt','filter-band-bolt',(35,-12,6.8),(115,-50,90),(pi/2,0,0))
i(mounts,'band-nut','filter-band-nut',(35,-12,-6.8),(115,-50,-90),(-pi/2,0,0))
gaskets=add('union','Штуцер и медные уплотнения')
i(gaskets,'filter-union-bolt','filter-union-bolt',(0,60.4,0),(0,205,0))
for j,y in enumerate((50.6,59.8),1):i(gaskets,f'filter-gasket-{j}','filter-gasket',(0,y,0),(40,130+40*j,0))
# Standalone filter shows 17 physical instances; without the banjo eye
# the top bolt/gaskets are an adjacent associated group (not a real service order).
filter_assembly=dict(id='fuel_filter',title='Топливный фильтр Toyota Raum 5E-FE',subtitle='Корпус · фильтрующий элемент · кронштейн · крепёж',group='fuel',description='Оригинальная разборная учебная модель металлического фильтра 23300-19395. Наружный габарит интерпретирован по аналогу MANN WK 614/24 x: 56 мм корпус, 71 мм завальцовка, высота 122 мм. Корпус и завальцованные крышки, бумажный элемент, перфорированная трубка, уплотнения показаны раздельно только для понимания устройства герметичного сменного узла. Монтажная лента и крепёж по EPC; соединительный болт с шайбами показаны в отдельной сборке подачи и схематическим посадкам; число/форма внутренних частей оценочны. Не инструкция разгерметизации или ремонта.',sources=[EPC,PIC,X,MAN,MANN],direction=[1.25,.8,1.5],groups=g[:3])
# Read and correct illustrative rail damper position to make room for the
# banjo eye and two washers on the same physical connector.
p=P/'assemblies.json';a=json.loads(p.read_text());by={v['id']:v for v in a['assemblies']}
rail=by['fuel_delivery'];rail_items=[v for t in rail['groups'] for v in t['instances']]
for v in rail_items:
 if v['id']=='damper':v['position'][0]=-.1712
# Compare filter and the same rail/damper/regulator physically, with one flexible hose.
g2=[json.loads(json.dumps(q)) for q in g];feed=dict(id='feed-hose',title='Подающая магистраль с двумя соединительными проушинами',instances=[])
i(feed['instances'],'supply-hose','filter-supply-hose',exp=(0,140,100))
for n,x in enumerate((236.6,227.4),1):i(feed['instances'],f'rail-gasket-{n}','rail-gasket',(x,173,185),(x-170,80+35*n,65),(0,0,pi/2))
g2.append(feed)
reused=dict(id='rail-interface',title='Те же физические детали рампы',instances=[])
for old in [v for v in rail_items if v['id'] in {'rail','damper','regulator'}]:
 pos=[round(old['position'][k]+RAIL[k]/1000-FILTER[k]/1000,8) for k in range(3)]
 reused['instances'].append({**old,'id':'shared-'+old['id'],'position':pos,'explode':[.15,.10,.10]})
g2.append(reused)
supply=dict(id='fuel_filter_supply',title='Топливный фильтр и подача к рампе',subtitle='Фильтр · подающий шланг · соединения рампы',group='fuel',description=filter_assembly['description']+' Шланг 23271-11300 имеет две открытые проушины; модель согласована с условными посадками фильтра и демпфера рампы, кузовная прокладка не измерена. Рампа, регулятор и демпфер повторно используются по каноническим ссылкам в моторном отсеке, без увеличения физического числа. Не является регламентом ремонта, гидравлической схемой или спецификацией давления.',sources=filter_assembly['sources'],direction=[1.1,.9,-1.65],groups=g2)
g,add,i=groups();r=add('return','Трубка, полый болт и две уплотнительные шайбы')
i(r,'pipe','return-pipe',exp=(80,40,0))
i(r,'union','return-union-bolt',(-6,4.6,0),(-45,90,0))
for n,y in enumerate((-3.5,3.5),1):i(r,f'gasket-{n}','return-gasket',(-6,y,0),(-45,35+25*n,0))
ret=dict(id='fuel_return_pipe',title='Топливная трубка и соединения',subtitle='Трубка №1 · полый болт и шайбы',group='fuel',description='Отдельная учебная компоновка номенклатуры 23801-11120, 90401-08004, 90430-08014×2 по EPC. Точные изгибы, соединения с трубопроводами и кузовная трасса не измерены; до проверки не включены в общую компоновку. Не схема монтажа или спецификация давления.',sources=[EPC,PIC,X],direction=[1.15,.85,1.7],groups=g)
g,add,i=groups();pump=add('shell','Оболочка, входная и выходная крышки')
i(pump,'outer-shell','pump-shell',exp=(105,0,0));i(pump,'inlet-cover','pump-inlet-cover',exp=(0,-105,0));i(pump,'outlet-cover','pump-outlet-cover',exp=(0,140,0))
for n,y in enumerate((-41,40),1):i(pump,f'end-seal-{n}','pump-seal',(0,y,0),(50,(-1 if n==1 else 1)*85,0))
hyd=add('pumping','Нижняя насосная часть и обратный клапан')
i(hyd,'chamber','pump-chamber',exp=(-55,-58,0));i(hyd,'impeller','pump-impeller',exp=(-90,-28,0));i(hyd,'partition','pump-partition',exp=(-110,0,0))
i(hyd,'valve-seat','pump-valve-seat',(0,49,0),(65,100,20));i(hyd,'valve-ball','pump-valve-ball',(0,51.5,0),(65,130,20));i(hyd,'valve-spring','pump-valve-spring',(0,55,0),(65,160,20))
motor=add('motor','Электродвигатель · ротор и статор')
i(motor,'shaft','pump-shaft',exp=(-120,45,0));i(motor,'rotor-core','pump-rotor-core',exp=(-80,30,0));i(motor,'winding','pump-windings',exp=(-130,15,45));i(motor,'commutator','pump-commutator',exp=(-90,90,0))
for n,r in enumerate((0,pi),1):i(motor,f'magnet-{n}','pump-magnet',exp=(0,15,(-1 if n==1 else 1)*85),rot=(0,r,0))
for n,y in enumerate((-28,36.7),1):i(motor,f'bushing-{n}','pump-bushing',(0,y,0),(-45,(-1 if n==1 else 1)*110,40))
contacts=add('contacts','Щётки, щёткодержатель и два вывода')
i(contacts,'brush-carrier','pump-brush-carrier',exp=(0,100,70))
for n,side in enumerate((-1,1),1):
 i(contacts,f'brush-{n}','pump-brush',(side*8.8,28,0),(side*60,90,30),(0,0 if side==1 else pi,0))
 i(contacts,f'brush-spring-{n}','pump-brush-spring',(side*13.2,28,0),(side*105,90,30),(0,0,side*pi/2))
for n,x in enumerate((-10,-4),1):i(contacts,f'terminal-{n}','pump-terminal',(x,53,-4),(x*7,150,-25))
installation=add('mount','Сетчатый фильтр, хомуты и опора')
i(installation,'strainer','pump-strainer',(0,-60,0),(-45,-145,30));i(installation,'strainer-clip','pump-strainer-clip',(0,-52.5,0),(50,-125,0))
i(installation,'cushion','pump-cushion',(0,-43,0),(85,-75,0));i(installation,'pump-hose','pump-hose',(0,56,0),(0,185,45))
for n,y in enumerate((59,97),1):i(installation,f'hose-clip-{n}','pump-hose-clip',(0,y,0),(35,145+35*n,60))
pump=dict(id='fuel_pump',title='Погружной бензонасос Toyota Raum',subtitle='Электродвигатель · насосная часть · сетка · крепления',group='fuel',description='Внешний образ электронасоса 23221-11050 (замена -11070) на основе HKT GIP-502 и каталога EXZ10; сетка 23217-74030, стопор, резиновая опора, шланг и хомуты по EPC. Типовой учебный разрез электромотора и насосной части на основе общего разреза HELLA: отдельные обойма, вал, ротор, обмотка, магниты, коллектор, щётки, пружины, втулки, крыльчатка, крышки, клапан и уплотнения. Герметичный насос показан разборным только в учебных целях. Конкретная внутренняя конструкция, число лопаток, геометрия и размеры не подтверждены производителем; не заводской CAD, не инструкция разборки/ремонта, не гидравлическая или электрическая спецификация. Узел пока показан отдельно от бака.',sources=[X,EPC,HKT,HKTPIC,HELLA,MAS],direction=[1.15,.8,1.45],groups=g)
newa=[filter_assembly,supply,ret,pump]
a['assemblies']=[v for v in a['assemblies'] if v['id'] not in {q['id'] for q in newa}]+newa
p.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
for a in newa:
 l=[v for g in a['groups'] for v in g['instances']];print(a['id'],len(l),len({v['partId'] for v in l}))
print('New physical models:',len(new))
