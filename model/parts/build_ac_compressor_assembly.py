"""EXZ10 compressor clutch and representative SC08C scroll family assembly."""
import json,math
from pathlib import Path
P=Path(__file__).resolve().parent
S='https://xparts.kbsr.co.jp/chassis/EXZ10/heating-air-conditioning-compressor-05-1997-9705'
D='https://xparts.kbsr.co.jp/catalog/M/3da/3da49628a1df49a954dc7d00b705c672.png'
PHOTO='https://baza.drom.ru/g18458760525.html'
PULLEY='https://baza.drom.ru/g18515458665.html'
REMAN='https://www.oota-bihin.com/kensaku/p/88320-10521.html'
TYPE='https://www.toyotapartsandservice.com/wp-content/uploads/2021/08/01_AC_Compressor2021_hi.pdf'
SCROLL='https://www.jdmfsm.info/Auto/Japan/Toyota/Paseo/EL54%20Paseo%20Cynos%20%281995-1999%29/1997%20Paseo%20Tercel%20New%20Car%20Features%20USDM.pdf#page=8'
CROSS='https://www.fivercompressor.com/product/Air-conditioning-compressor-88320-10541--88320-10521-88320-10551-Toyota-Tercel.html'
R='88412-16190'; M='88411-16070'; H='88403-16020'; C='88320-10521'
# n, Russian, English, direct EPC part number, parent subassembly ref,
# internal type-dependent educational constituent
rows=[
 ('clutch-rotor','Поликлиновой шкив-ротор электромагнитной муфты','4PK magnetic clutch rotor pulley',None,R,False),
 ('bearing-outer','Наружное кольцо подшипника шкива','Clutch pulley bearing outer race',None,R,False),
 ('bearing-inner','Внутреннее кольцо подшипника шкива','Clutch pulley bearing inner race',None,R,False),
 ('bearing-cage','Сепаратор подшипника шкива','Clutch pulley bearing cage',None,R,False),
 ('bearing-ball','Шарик подшипника шкива','Clutch pulley bearing ball',None,R,False),
 ('bearing-shield','Защитная шайба подшипника','Clutch pulley bearing shield',None,R,False),
 ('snap-bearing','Стопорное кольцо ротора муфты','Clutch rotor retaining ring','90099-07063',None,False),
 ('snap-stator','Стопорное кольцо электромагнитной муфты','Magnetic clutch retaining ring','90099-07114',None,False),
 ('stator-case','Металлический стакан электромагнита','Magnetic clutch stator cup',None,M,False),
 ('stator-bobbin','Изолирующий каркас обмотки муфты','Clutch coil insulating bobbin',None,M,False),
 ('stator-coil','Медная обмотка электромагнитной муфты','Magnetic clutch coil winding',None,M,False),
 ('stator-connector','Корпус разъёма муфты','Clutch electrical connector shell',None,M,False),
 ('stator-pin','Контакт разъёма муфты','Clutch connector terminal',None,M,False),
 ('stator-lead','Локальный провод электромагнита','Clutch insulated lead',None,M,False),
 ('clutch-hub','Ступица и центральная пластина муфты','Clutch hub centre plate',None,H,False),
 ('clutch-friction-disc','Кольцо фрикционного диска муфты','Clutch armature friction annulus',None,H,False),
 ('clutch-strap','Упругая пластина муфты','Clutch armature spring strap',None,H,False),
 ('clutch-rivet','Заклёпка упругой пластины муфты','Clutch strap rivet',None,H,False),
 ('clutch-shim','Шайба регулировки муфты','Magnetic clutch shim washer','88335-14020',None,False),
 ('bolt-clutch','Центральный болт муфты','Magnetic clutch setting bolt','90099-04349',None,False),
 ('front-housing','Передний литой корпус компрессора','Compressor front housing',None,C,False),
 ('chamber','Корпус рабочей камеры компрессора','Compressor chamber barrel',None,C,False),
 ('rear-cover','Задняя крышка с присоединительными каналами','Compressor rear cap with open ports',None,C,False),
 ('housing-gasket','Кольцевое уплотнение корпуса компрессора','Compressor case gasket',None,C,True),
 ('shaft-seal','Уплотнение приводного вала компрессора','Compressor shaft seal',None,C,True),
 ('fixed-scroll','Неподвижная спираль (учебный вариант SC08C)','Representative fixed scroll',None,C,True),
 ('orbiting-scroll','Подвижная спираль (учебный вариант SC08C)','Representative orbiting scroll',None,C,True),
 ('crankshaft','Вал компрессора с эксцентриком','Representative compressor eccentric shaft',None,C,True),
 ('counterweight','Противовес приводного вала','Representative compressor counterweight',None,C,True),
 ('needle-outer','Наружная обойма игольчатого подшипника','Eccentric needle bearing outer race',None,C,True),
 ('needle-inner','Внутренняя обойма игольчатого подшипника','Eccentric needle bearing inner race',None,C,True),
 ('needle-cage','Сепаратор игольчатого подшипника','Eccentric needle bearing cage',None,C,True),
 ('needle-roller','Игольчатый ролик подшипника','Eccentric needle bearing roller',None,C,True),
 ('anti-rotation-ring','Кольцо ограничения вращения спирали','Representative scroll anti-rotation ring',None,C,True),
 ('discharge-valve','Лепестковый нагнетательный клапан','Representative discharge reed valve',None,C,True),
 ('discharge-stop','Ограничитель нагнетательного клапана','Representative discharge reed stop',None,C,True),
 ('bolt-case','Болт крышки компрессора (учебный)','Representative compressor case bolt',None,C,True),
 ('bolt-reed','Крепёж лепесткового клапана (учебный)','Representative reed valve bolt',None,C,True),
 ('mount-bracket','Кронштейн компрессора кондиционера','Compressor mounting bracket no.1','88431-16120',None,False),
 ('bolt-compressor','Длинный болт крепления компрессора','Compressor mounting bolt','90099-04356',None,False),
 ('bolt-bracket','Болт кронштейна компрессора','Compressor bracket bolt','90105-08100',None,False),
]
def pid(n):return 'engine.aircon.'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem,parent,internal in rows:
 variant='EXZ10 5E-FE; визуальная реконструкция, не обмер'
 if parent:variant+=f'; составная часть узла {parent}, самостоятельный номер OEM не установлен'
 if internal:variant+='; условная конструкция семейства SC08C, не подтверждена для конкретного VIN'
 refs=[S,D,PHOTO,REMAN]
 if n=='clutch-rotor':refs.append(PULLEY)
 if internal:refs += [TYPE,SCROLL,CROSS]
 certainty='Original visual geometry based on EPC 871293, EXZ10 photographs and references. Sizes, exact internal fit, fastener specifications, materials and orientations estimated; bearing counts, placement of snap rings and component details illustrative. No refrigerant service guidance or fitment assertion.'
 if parent:certainty+=' Parent OEM reference denotes the complete assembly, not this individually orderable component.'
 if internal:certainty+=' Educational scroll family reconstruction; corresponding Toyota catalog also describes TV12C family with the same clutch. Internal compressor variant for a specific vehicle not verified.'
 if n=='clutch-rotor':certainty+=' Four PK grooves; approximate outer diameter 110 mm from a used-part seller, not an OEM dimension. Nominal PK pitch 3.56 mm.'
 # very small contacts or reed valves have simple physical geometry.
 minimum=24 if n in ('stator-pin','clutch-strap','discharge-valve','discharge-stop') else 200
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/ac-'+n+'.glb',variant=variant,oemReference=oem,parentOemReference=parent,dimensionsMm=None,origin='local clutch/shaft assembly datum, glTF Y-up metres',sources=refs,geometryCertainty=certainty,minimumTriangles=minimum))
assert len(new)==41 and all((P.parent.parent/i['asset']).is_file() for i in new)
old=[i for i in m['parts'] if not i['id'].startswith('engine.aircon.')]
existing={i.get('oemReference') for i in old if i.get('oemReference')}
assert not existing.intersection(i['oemReference'] for i in new if i['oemReference'])
m['parts']=old+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
# Geometry is in a common compressor datum, except fasteners and small
# repeated components. Blender (x,y,z)->glTF (x,z,-y), mm->m.
pi=math.pi;groups=[]
def group(id,title):
 g=dict(id=id,title=title,instances=[]);groups.append(g);return g['instances']
def add(g,n,id=None,pos=(0,0,0),rot=(0,0,0),explode=(0,0,0)):
 x,y,z=pos;g.append(dict(id=id or n,partId=pid(n),position=[x/1000,z/1000,-y/1000],rotation=list(rot),explode=list(explode)))
def bolt(g,n,id,pos,positive=False,explode=(.10,0,0)):
 add(g,n,id,pos,(0,0,pi/2 if positive else -pi/2),explode)
cl=group('clutch','Электромагнитная муфта и шкив (наружные детали)')
add(cl,'clutch-rotor',explode=(.105,0,0))
add(cl,'clutch-friction-disc',pos=(13,0,0),explode=(.19,0,0))
add(cl,'clutch-hub',pos=(14,0,0),explode=(.24,0,0))
for j in range(3):
 a=2*pi*j/3
 add(cl,'clutch-strap',f'clutch-strap-{j+1}',(17,27.5*math.cos(a),27.5*math.sin(a)),(a,0,0),(.225,.044*math.sin(a),-.044*math.cos(a)))
 for k,r in enumerate([16,39.5]):
  add(cl,'clutch-rivet',f'clutch-rivet-{j+1}-{k+1}',(19,r*math.cos(a),r*math.sin(a)),explode=(.255,.065*math.sin(a),-.065*math.cos(a)))
add(cl,'clutch-shim',pos=(20.8,0,0),explode=(.28,0,0))
bolt(cl,'bolt-clutch','centre-bolt',(23.8,0,0),explode=(.31,0,0))
b=group('clutch_bearing','Подшипник шкива, кольца и сепаратор')
add(b,'bearing-outer',explode=(.11,.10,.055))
add(b,'bearing-inner',explode=(.08,.12,.09))
add(b,'bearing-cage',explode=(.14,.10,.075))
for j in range(10):
 a=2*pi*j/10
 add(b,'bearing-ball',f'bearing-ball-{j+1}',(0,17.45*math.cos(a),17.45*math.sin(a)),explode=(.15,.10+.028*math.sin(a),.075-.028*math.cos(a)))
for j,x in enumerate([-8.6,8.6],1):
 add(b,'bearing-shield',f'bearing-shield-{j}',(x,0,0),explode=(.13+.03*j,.10,.07))
add(b,'snap-bearing',pos=(9.4,0,0),explode=(.20,.09,.08))
add(b,'snap-stator',pos=(8.8,0,0),explode=(.21,.09,.08))
st=group('stator','Неподвижный электромагнит, обмотка и разъём')
add(st,'stator-case',explode=(.022,.09,0))
add(st,'stator-bobbin',explode=(.06,.12,0))
add(st,'stator-coil',explode=(.10,.15,0))
add(st,'stator-connector',explode=(.035,.09,-.06))
add(st,'stator-lead',explode=(.035,.10,-.065))
for j,x in enumerate([-19,-13],1):
 add(st,'stator-pin',f'stator-pin-{j}',(x,59,0),explode=(.035,.1,-.10))
body=group('body','Корпус компрессора, рабочая камера и задняя крышка')
add(body,'front-housing',explode=(.025,0,0))
add(body,'chamber',explode=(-.07,0,0))
add(body,'rear-cover',explode=(-.22,0,0))
add(body,'shaft-seal',pos=(-22,0,0),explode=(.065,-.06,.045))
for j,x in enumerate([-79,-125],1):
 add(body,'housing-gasket',f'housing-gasket-{j}',(x,0,0),explode=(-.025-.052*j,0,.055))
for j in range(4):
 a=pi/4+j*pi/2
 bolt(body,'bolt-case',f'cap-bolt-{j+1}',(-145,49*math.cos(a),49*math.sin(a)),True,(-.27,.025*math.sin(a),-.025*math.cos(a)))
s=group('scroll','Спиральный механизм SC08C (представительный, не проверен по VIN)')
add(s,'crankshaft',explode=(.015,-.14,0))
add(s,'counterweight',explode=(-.04,-.14,.055))
add(s,'anti-rotation-ring',pos=(-87,0,0),explode=(-.04,-.14,-.07))
add(s,'orbiting-scroll',explode=(-.085,-.13,0))
add(s,'fixed-scroll',explode=(-.16,-.13,0))
add(s,'discharge-valve',pos=(-124.6,7,0),explode=(-.19,-.13,-.04))
add(s,'discharge-stop',pos=(-126.5,7,0),explode=(-.21,-.13,-.04))
bolt(s,'bolt-reed','discharge-reed-bolt',(-128,17,0),True,(-.23,-.13,-.04))
n=group('needle_bearing','Игольчатый подшипник эксцентрика (учебный)')
for part,offset in [('needle-outer',-.02),('needle-inner',.02),('needle-cage',0)]:
 add(n,part,pos=(-87.5,1.4,0),explode=(offset,-.22,.095))
for j in range(12):
 a=2*pi*j/12
 add(n,'needle-roller',f'needle-roller-{j+1}',(-87.5,1.4+9.45*math.cos(a),9.45*math.sin(a)),explode=(.015,-.22+.02*math.sin(a),.095-.02*math.cos(a)))
g=group('mount','Кронштейн, три длинных болта и четыре крепёжных болта')
add(g,'mount-bracket',explode=(-.28,.08,.065))
for j,(y,z) in enumerate([(-50,-38),(50,-38),(50,38)],1):
 bolt(g,'bolt-compressor',f'compressor-bolt-{j}',(-58.5,y,z),explode=(.07,.055*(1 if z>0 else -1),-.05*(1 if y>0 else -1)))
for j,(y,z) in enumerate([(-96,-19),(-96,19),(-66,-19),(-66,19)],1):
 bolt(g,'bolt-bracket',f'bracket-bolt-{j}',(-147,y,z),explode=(-.30,.12,.065))
a=dict(id='ac_compressor',title='Компрессор кондиционера и муфта Toyota Raum EXZ10',subtitle='Четырёхручьевой шкив, разборная муфта и учебный спиральный механизм',group='aircon',
 description='Наружный вид и отдельные крепления восстановлены по EPC 871293 и фотографиям EXZ10 с OEM 88320-10521 (вариант 88320-16461 также встречается). Внутренний механизм представляет учебную реконструкцию семейства SC08C со спиралями; для конкретного VIN тип и конструкция не подтверждены, родственный TV12C использует ту же муфту. Число шариков, роликов и заклёпок, размеры, форма деталей и положения крепежа условны. Номера составных компонентов не выдаются за индивидуальные товарные артикулы. Не заводской чертёж, не инструкция по ремонту, сборке под давлением или работе с хладагентом. Узел пока не привязан к моторному отсеку.',
 sources=[S,D,PHOTO,PULLEY,REMAN,TYPE,SCROLL,CROSS],direction=[1.45,.8,1.35],groups=groups)
p=P/'assemblies.json';m=json.loads(p.read_text());m['assemblies']=[x for x in m['assemblies'] if x['id']!=a['id']]+[a];p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
items=[i for g in groups for i in g['instances']]
assert len({i['partId'] for i in items})==len(new)
print('AC compressor:',len(items),'physical occurrences',len({i['partId'] for i in items}),'unique',[(g['id'],len(g['instances'])) for g in groups])
