"""Original EXZ10 power steering pump/remote reservoir illustrative assembly."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
S='https://xparts.kbsr.co.jp/chassis/EXZ10/vane-pump-reservoir-power-steering-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/89f/89f425a8602fc75964f3ba2023d29c94.png'
T='https://xparts.kbsr.co.jp/chassis/EXZ10/power-steering-tube-05-1997-9705'
TD='https://xparts.kbsr.co.jp/catalog/M/261/261b0fdd0096fcfcb8786d7990769b1a.png'
M='https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/vane-pump-reservoir-power-steering-17761736'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=115'
PHOTO='https://baza.drom.ru/g17486676205.html'
RES='https://baza.drom.ru/g16668266459.html'
REF='https://www.oota-bihin.com/kensaku/p/44320-16260.html'
# OEM variants chosen only to represent the unmarked matched set and
# 2000 model year parts, not the actual grade inside a given VIN pump.
rows=[
 ('pulley','Шкив насоса ГУР','Vane pump pulley','44311-10030',None),
 ('pulley-nut','Гайка шкива насоса','Vane pump pulley nut','90178-12003',None),
 ('woodruff-key','Сегментная шпонка шкива','Pulley Woodruff key','90280-05008',None),
 ('shaft','Вал лопастного насоса','Vane pump shaft','44312-12030',None),
 ('shaft-seal','Передний сальник вала','Vane pump shaft oil seal','90311-18007',None),
 ('shaft-bush','Опорная втулка вала (учебная составляющая)','Representative shaft support bush',None,'44302-12120'),
 ('front-housing','Передний корпус насоса с монтажными ушками','Front vane pump housing','44302-12120',None),
 ('front-side-plate','Передний распределительный диск','Vane pump front side plate','44341-32010',None),
 ('front-inner-ring','Внутреннее уплотнение переднего диска','Front side plate inner O-ring','90301-25001',None),
 ('housing-ring','Наружное уплотнение переднего диска и крышки','Shared front plate and cover O-ring','90301-52001',None),
 ('rotor','Ротор с радиальными пазами (без маркировки)','Vane pump slotted rotor, unmarked grade','44313-22040',None),
 ('vane','Лопатка ротора, номинальная осевая длина 14,997 мм','Unmarked-set sliding vane','44345-12010',None),
 ('cam-ring','Статорное кольцо (без маркировки)','Vane pump cam ring, unmarked grade','44325-12110',None),
 ('pin-short','Короткий установочный штифт','Cam-ring short locating pin','90250-04047',None),
 ('pin-long','Длинный установочный штифт','Cam-ring long locating pin','90250-04049',None),
 ('snap-shaft','Стопорное кольцо вала','Vane pump shaft snap ring','90520-10003',None),
 ('rear-side-plate','Задний распределительный диск','Vane pump rear side plate','44342-32010',None),
 ('rear-side-ring','Уплотнение заднего диска','Rear side plate O-ring','90301-53006',None),
 ('wave-washer','Волнистая пружинная шайба','Rear wave spring washer','90206-30002',None),
 ('rear-cover','Задняя крышка насоса','Vane pump rear cover','44324-12031',None),
 ('snap-cover','Стопорное кольцо задней крышки','Rear cover snap ring','90521-62002',None),
 ('pressure-union','Штуцер нагнетательного трубопровода','Pressure port union','44308-18011',None),
 ('pressure-seal','Уплотнительное кольцо нагнетательного штуцера','Pressure port union seal','90301-19013',None),
 ('flow-valve','Клапан регулирования расхода (вариант A)','Flow control valve, mark A','44330-20070',None),
 ('flow-spring','Пружина клапана регулирования расхода','Flow control valve spring','90501-12103',None),
 ('suction-union','Штуцер всасывающего шланга','Power steering suction port union','44337-10060',None),
 ('suction-ring','Кольцо всасывающего штуцера','Suction port O-ring','90301-11016',None),
 ('bolt-suction','Болт штуцера всасывающего шланга','Suction union bolt','90119-08035',None),
 ('mount-spacer','Втулка крепления насоса','Vane pump mounting spacer','90560-10008',None),
 ('reservoir','Бачок рабочей жидкости ГУР','Power steering reservoir','44360-10040',None),
 ('reservoir-cap','Крышка бачка ГУР','Vane pump reservoir cap','44305-22030',None),
 ('cap-seal','Уплотнение крышки бачка (учебная составляющая)','Representative reservoir cap seal',None,'44305-22030'),
 ('reservoir-bracket','Кронштейн бачка гидроусилителя','Oil reservoir bracket','44369-16010',None),
 ('reservoir-cushion','Резиновая подушка крепления бачка','Oil reservoir bracket cushion','90540-09020',None),
 ('reservoir-spacer','Распорная втулка крепления бачка','Oil reservoir spacer','90560-06014',None),
 ('bolt-reservoir','Болт крепления бачка с шайбой','Oil reservoir fixing bolt','90119-06394',None),
 ('suction-hose','Шланг от бачка к насосу ГУР','Oil reservoir to pump hose','44348-46010',None),
 ('hose-clip','Пружинный хомут шланга бачка','Reservoir hose spring clip','90467-21010',None),
 ('pump-bracket','Кронштейн насоса ГУР','Power steering pump bracket','44443-10030',None),
 ('adjusting-strut','Регулировочная планка насоса ГУР','Power steering adjusting strut','44446-16051',None),
 ('bolt-adjust','Регулировочный болт кронштейна','Pump bracket adjust bolt','90101-08144',None),
 ('bolt-pivot','Поворотный болт крепления насоса','Vane pump mounting pivot bolt','90105-10113',None),
 ('bolt-mount','Болт с шайбой крепления насоса','Vane pump washer based mount bolt','90119-10719',None),
 ('bolt-strut','Болт крепления регулировочной планки','Adjusting strut bolt','91511-60812',None),
 ('bolt-pump-bracket','Болт крепления кронштейна насоса','Pump bracket fixing bolt','91512-61030',None),
 ('adjust-nut','Гайка регулировочной планки','Adjusting strut nut','90170-08006',None),
 ('lock-nut','Контргайка регулировочного элемента','Adjusting strut lock nut','90179-08177',None),
]
replacements={'front-inner-ring':'90301-25008','rear-side-ring':'90301-53007','pressure-seal':'90301-19018','flow-valve':'44330-32730','reservoir-cap':'44305-22050','bolt-strut':'91511-B0812'}
dims={'pin-short':{'diameter':4,'length':28},'pin-long':{'diameter':4,'length':43},'vane':{'length':14.997},'pressure-seal':{'innerDiameter':19.2,'outerDiameter':22.3}}
grades={'rotor','cam-ring','vane'}
tanknames={'reservoir','reservoir-cap','cap-seal','reservoir-bracket','reservoir-cushion','reservoir-spacer','bolt-reservoir'}
tubenames={'suction-hose','hose-clip','pump-bracket','adjusting-strut','bolt-adjust','bolt-pivot','bolt-mount','bolt-strut','bolt-pump-bracket','adjust-nut','lock-nut'}
def pid(n):return 'engine.pspump.'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem,parent in rows:
 variant='EXZ10 5E-FE, насос Toyoda Koki 44320-16260; визуальная реконструкция'
 if n in grades:variant+='; выбран условный комплект без маркировки, фактическая группа 0–4 не установлена по VIN'
 if n=='flow-valve':variant+='; показана группа A, фактическая группа A–F не установлена'
 if n in replacements:variant+='; каталожная замена '+replacements[n]
 if parent:variant+=f'; составная часть {parent}, самостоятельный OEM номер не подтверждён'
 refs=[S,D,M,MAN,PHOTO,REF]
 if n in tanknames:refs.append(RES)
 if n in tubenames:refs += [T,TD]
 certainty='Original visual geometry based on EPC EXZ10 450544-C, manual p.115 and photographs. Exact sizes, ports, number of rotor slots, shape, mounting, internal tolerance and materials estimated. No pressure, installation or repair specification.'
 if n in dims:certainty+=' Only explicitly listed dimensions are nominal EPC values; all remaining dimensions visual.'
 if n in grades:certainty+=' Matched unmarked illustrative rotor, cam ring and vane; alternate service grades not assumed interchangeable.'
 if n in tubenames:certainty+=' Hose and mounting layout is an educational placement, not established installed chassis routing.'
 if parent:certainty+=' Parent OEM denotes complete subassembly, not an independent service part.'
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/ps-'+n+'.glb',variant=variant,oemReference=oem,parentOemReference=parent,dimensionsMm=dims.get(n),origin='local pump/reservoir datum, glTF Y-up metres',sources=refs,geometryCertainty=certainty,minimumTriangles=120 if n in ('adjust-nut','lock-nut','vane','woodruff-key') else 200))
assert len(new)==47 and all((P.parent.parent/i['asset']).is_file() for i in new)
old=[i for i in m['parts'] if not i['id'].startswith('engine.pspump.')]
assert not {i.get('oemReference') for i in old if i.get('oemReference')}.intersection(i['oemReference'] for i in new if i['oemReference'])
m['parts']=old+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
pi=math.pi;groups=[]
def group(id,title):
 g=dict(id=id,title=title,instances=[]);groups.append(g);return g['instances']
def add(g,n,id=None,pos=(0,0,0),rot=(0,0,0),explode=(0,0,0)):
 x,y,z=pos;g.append(dict(id=id or n,partId=pid(n),position=[x/1000,z/1000,-y/1000],rotation=list(rot),explode=list(explode)))
def bolt(g,n,id,pos,axis='X-',explode=(.10,0,0)):
 rot={'X-':(0,0,-pi/2),'X+':(0,0,pi/2),'Y+':(pi/2,0,0),'Z-':(0,0,0),'Z+':(0,0,pi)}[axis]
 add(g,n,id,pos,rot,explode)
p=group('drive','Четырёхручьевой шкив, вал, шпонка и уплотнение')
add(p,'pulley',explode=(.10,0,0));add(p,'pulley-nut',pos=(11,0,0),explode=(.16,0,0))
add(p,'woodruff-key',pos=(0,0,9),explode=(.105,.065,0))
add(p,'shaft',explode=(.11,-.07,0))
add(p,'shaft-seal',pos=(-18,0,0),explode=(.07,.045,0))
add(p,'shaft-bush',pos=(-27,0,0),explode=(.055,.045,.04))
body=group('housing','Передний корпус, уплотнения и задняя крышка')
add(body,'front-housing',explode=(0,0,0))
add(body,'front-inner-ring',pos=(-31.5,0,0),explode=(-.04,.05,0))
add(body,'housing-ring','front-outer-ring',(-31.5,0,0),explode=(-.05,.055,.035))
add(body,'rear-side-ring',pos=(-57.7,0,0),explode=(-.13,.045,.04))
add(body,'housing-ring','rear-cover-o-ring',(-60.0,0,0),explode=(-.17,.03,0))
add(body,'wave-washer',pos=(-58.8,0,0),explode=(-.16,.0,.055))
add(body,'rear-cover',explode=(-.19,0,0))
add(body,'snap-cover',pos=(-67,0,0),explode=(-.225,0,0))
rotor=group('vane_mechanism','Ротор, десять лопаток, статорное кольцо и распределительные диски')
add(rotor,'front-side-plate',explode=(-.045,-.09,0))
add(rotor,'rotor',explode=(-.075,-.09,0))
add(rotor,'cam-ring',explode=(-.09,-.09,.07))
add(rotor,'rear-side-plate',explode=(-.135,-.09,0))
add(rotor,'snap-shaft',pos=(-52.6,0,0),explode=(-.105,-.09,-.045))
for j in range(10):
 a=2*pi*j/10;r=22.4+1.8*math.cos(2*a)-4.3-.30
 add(rotor,'vane',f'vane-{j+1}',(-44.5,r*math.cos(a),r*math.sin(a)),(a,0,0),(-.075,-.09+.04*math.sin(a),-.04*math.cos(a)))
add(rotor,'pin-short',pos=(-44.5,0,26.5),explode=(-.12,-.05,.095))
add(rotor,'pin-long',pos=(-43,0,-26.5),explode=(-.12,-.13,.095))
valve=group('flow','Клапан расхода, нагнетательный и всасывающий штуцеры')
add(valve,'pressure-union',pos=(-39,23,57.5),explode=(0,.125,0))
add(valve,'pressure-seal',pos=(-39,23,46.0),explode=(0,.105,0))
add(valve,'flow-valve',pos=(-39,23,35.5),explode=(0,.085,0))
add(valve,'flow-spring',pos=(-39,23,18.5),explode=(0,.075,0))
add(valve,'suction-union',explode=(0,.025,.10))
add(valve,'suction-ring',pos=(-45,-41,-8),explode=(0,.025,.065))
for j,x in enumerate([-57,-33],1):
 bolt(valve,'bolt-suction',f'suction-bolt-{j}',(x,-44,-8),'Y+',(.02,.025,.12))
mount=group('mount','Кронштейн насоса, регулировочная планка и крепёж')
add(mount,'pump-bracket',explode=(-.10,.12,-.07))
add(mount,'adjusting-strut',explode=(-.005,-.07,-.10))
add(mount,'mount-spacer',pos=(-18,-29,43),explode=(.10,.08,-.05))
bolt(mount,'bolt-pivot','pivot-bolt',(-20,-29,43),'X-',(.14,.08,-.05))
bolt(mount,'bolt-mount','lower-pump-mount-bolt',(-42,37,-31),'X-',(.095,-.08,-.07))
# Adjuster and pump bracket bolts shown as illustrative fastening arrangement.
bolt(mount,'bolt-adjust','adjusting-bolt',(-43,61,8),'X-',(.10,-.11,-.09))
for j,z in enumerate([-31,20],1):
 bolt(mount,'bolt-strut',f'strut-bolt-{j}',(-43,37 if j==1 else 62,z),'X-',(.09,-.075,-.11))
for j,(y,z) in enumerate([(-29,43),(37,-31),(20,0)],1):
 bolt(mount,'bolt-pump-bracket',f'bracket-bolt-{j}',(-77,y,z),'X+',(-.14,.095,-.10))
for j,z in enumerate([7,-6],1):
 add(mount,'adjust-nut',f'adjust-nut-{j}',(-82,61,z),(0,0,-pi/2),(-.13,-.1,-.12))
add(mount,'lock-nut',pos=(-92,61,8),rot=(0,0,-pi/2),explode=(-.175,-.1,-.12))
# Reservoir offset is a separated instructional arrangement, not measured vehicle position.
r=group('reservoir','Бачок, крышка, крепёж и подушки')
cx,cy,cz=-115,-115,100
def tank(n,id=None,pos=(0,0,0),rot=(0,0,0),explode=(0,0,0)):
 add(r,n,id,(cx+pos[0],cy+pos[1],cz+pos[2]),rot,explode)
tank('reservoir',explode=(0,0,.02))
tank('reservoir-cap',pos=(0,0,50),explode=(0,.10,.02))
tank('cap-seal',pos=(0,0,45),explode=(0,.06,.02))
tank('reservoir-bracket',explode=(.085,-.025,.035))
for j,y in enumerate([-14,0,14],1):
 tank('reservoir-cushion',f'reservoir-cushion-{j}',(58,y,-8),explode=(.11,-.025,.04))
 tank('reservoir-spacer',f'reservoir-spacer-{j}',(58,y,-8),explode=(.14,-.025,.04))
 tank('bolt-reservoir',f'reservoir-bolt-{j}',(58,y,-3.5),explode=(.15,.045,.04))
h=group('hose','Всасывающий шланг и два хомута (условный маршрут)')
add(h,'suction-hose',explode=(0,.045,.075))
for j,(x,y,z) in enumerate([(-115,-115,49),(-45,-50,39)],1):
 add(h,'hose-clip',f'hose-clip-{j}',(x,y,z),(0,0,pi/2),(.025,.065,.085))
a=dict(id='power_steering_pump',title='Насос ГУР и бачок Toyota Raum EXZ10',subtitle='Лопастной насос Toyoda Koki, клапан расхода, крепление и бачок',group='pspump',
 description='Разборная учебная модель насоса 44320-16260 и бачка, сделанная по EPC 450544-C, 450545-D, руководству Toyota Raum и фотографиям снятых деталей. Ротор, лопасти и статор представлены условным комплектом без маркировки, клапан — условная группа A; существующие сервисные маркировки требуют проверки конкретного насоса. Число лопаток и большинство размеров, внутренние каналы, посадки, положения бачка, кронштейна и маршрут шланга визуально оценочные. Указанные в карточках 4×28, 4×43, осевая длина лопатки 14,997 и размеры кольца 19,2/22,3 мм — номиналы из EPC. Не чертёж, не инструкция по ремонту или проверке давления.',
 sources=[S,D,T,TD,M,MAN,PHOTO,RES,REF],direction=[1.5,.9,1.3],groups=groups)
# Use this core route later in the combined motor bay; no duplicate asset.
core=dict(a,id='power_steering_pump_core',title='Лопастной насос ГУР Toyota Raum EXZ10',subtitle='Насос, привод, клапаны и крепления без удалённого бачка',groups=groups[:5])
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id'] not in {a['id'],core['id']}]+[a,core];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
items=[i for g in groups for i in g['instances']]
assert len({i['partId'] for i in items})==47
print('PS:',len(items),'physical occurrences',len({i['partId'] for i in items}),'unique',[(g['id'],len(g['instances'])) for g in groups])
