"""Register A244L planet, reverse brake and counter gear component models."""
from pathlib import Path
import json,math,copy
from math import pi,sin,cos
P=Path(__file__).resolve().parent
PL='https://xparts.kbsr.co.jp/chassis/EXZ10/planetary-gear-reverse-piston-counter-gear-atm-05-1997-a244l-a244f-9705'
PP='https://xparts.kbsr.co.jp/catalog/M/933/933f74d25d6961135f31e1428b36d36e.png'
RB='https://xparts.kbsr.co.jp/chassis/EXZ10/brake-no-3-1st-reverse-brake-atm-05-1997-a244l-a244f-9705'
RP='https://xparts.kbsr.co.jp/catalog/M/743/7437deda9d3858fcc588978271926d69.png'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[]
for key,ru,en,ref,ring,flange,snap in [('front','переднего','front','35720-12030','35743-32040','35076-32011','90521-99014'),('rear','заднего','rear','35760-12020','35761-32010','35762-32010','90521-90001')]:
 rows += [
 (key+'-carrier-front',f'Передняя пластина водила {ru} планетарного ряда',en+' planetary carrier front plate',ref),
 (key+'-carrier-rear',f'Задняя пластина водила {ru} планетарного ряда',en+' planetary carrier rear plate',ref),
 (key+'-pin',f'Ось сателлита {ru} планетарного ряда',en+' planetary pin shaft',ref),
 (key+'-gear',f'Отдельный сателлит {ru} планетарного ряда',en+' individual planetary pinion',ref),
 (key+'-needle-cage',f'Сепаратор игольчатого подшипника сателлита {ru} ряда',en+' planet needle cage',ref),
 (key+'-needle-roller',f'Отдельная игла подшипника сателлита {ru} ряда',en+' individual planet needle roller',ref),
 (key+'-thrust',f'Упорная шайба сателлита {ru} ряда',en+' planet pin thrust washer',ref),
 (key+'-ring-gear',f'Коронная шестерня {ru} планетарного ряда',en+' internal planetary ring gear',ring),
 (key+'-ring-flange',f'Фланец коронной шестерни {ru} ряда',en+' planetary ring flange',flange),
 (key+'-ring-snap',f'Стопор фланца коронной шестерни {ru} ряда',en+' ring flange snap ring',snap)]
for key,ru,en,race,bearing in [('front-flange','фланца передней коронной шестерни','front flange','35789-32050','90374-22001'),('front-row','переднего планетарного ряда','front planetary','35789-32060','90374-22009'),('rear-flange','фланца заднего ряда','rear flange','35789-32080','90374-24002')]:
 rows += [(key+'-thrust-race',f'Упорная дорожка подшипника {ru}',en+' thrust race',race),
 (key+'-thrust-cage',f'Сепаратор упорного игольчатого подшипника {ru}',en+' thrust needle bearing cage',bearing),
 (key+'-thrust-needle',f'Отдельный игольчатый ролик подшипника {ru}',en+' individual thrust needle',bearing)]
rows += [
 ('carrier-washer-two','Упорная шайба водила №2','Carrier thrust washer No.2','35738-12010'),
 ('carrier-washer-three','Упорная шайба водила №3','Carrier thrust washer No.3','35739-32011'),
 ('intermediate-seal','Разрезное кольцо уплотнения промежуточного вала','Intermediate shaft seal ring','35748-32010'),
 ('oneway-two-inner','Внутренняя обойма муфты свободного хода №2','No.2 one-way clutch inner race','35792-32011'),
 ('oneway-two-outer','Зубчатая наружная обойма муфты свободного хода №2','No.2 one-way clutch outer race','35795-32010'),
 ('oneway-two-sprag','Отдельный элемент муфты свободного хода №2','No.2 one-way clutch individual sprag','35792-32011'),
 ('oneway-two-cage','Сепаратор муфты свободного хода №2','No.2 one-way clutch cage','35792-32011'),
 ('oneway-two-snap','Стопор муфты свободного хода №2','No.2 one-way clutch snap ring','90521-99010'),
 ('oneway-outer-snap','Стопор наружной обоймы муфты','Outer race snap ring','90521-99011'),
 ('reverse-piston','Кольцевой поршень тормоза первой и задней передач','1st and reverse brake piston','35623-12040'),
 ('reverse-inner-seal','Внутреннее уплотнение поршня тормоза первой и задней передач','Reverse brake piston inner O-ring','90301-94001'),
 ('reverse-outer-seal','Наружное уплотнение поршня тормоза первой и задней передач','Reverse brake piston outer O-ring','90301-99022'),
 ('reverse-return-retainer','Обойма пружин тормоза первой и задней передач','Reverse brake return spring retainer','35068-20010'),
 ('reverse-return-spring','Отдельная возвратная пружина тормоза первой и задней передач','Reverse brake individual return spring','35068-20010'),
 ('reverse-snap','Стопорное кольцо возвратных пружин тормоза','Reverse brake return spring snap ring','90520-90001'),
 ('reverse-friction','Фрикционный диск тормоза первой и задней передач','1st and reverse brake friction disc','35677-12060'),
 ('reverse-steel','Стальной диск тормоза первой и задней передач','1st and reverse brake steel plate','35648-32020'),
 ('counter-drive-shaft','Вал с ведущей шестернёй промежуточной передачи','Counter drive gear shaft','35097-16010'),
 ('counter-driven-gear','Ведомая шестерня промежуточной передачи','Counter driven gear','35097-16010'),
 ('counter-nut','Гайка ведомой шестерни промежуточной передачи','Counter driven gear nut','90179-20013'),
 ('counter-bearing-inner','Внутренняя обойма шарикового подшипника','Counter ball bearing inner race','90363-40024'),
 ('counter-bearing-outer','Наружная обойма шарикового подшипника','Counter ball bearing outer race','90363-40024'),
 ('counter-ball','Отдельный шарик подшипника','Counter bearing individual ball','90363-40024'),
 ('counter-ball-cage','Сепаратор шарикового подшипника','Counter ball bearing cage','90363-40024'),
 ('counter-bearing-snap','Стопор шарикового подшипника','Counter bearing retaining snap','90521-76003'),
 ('counter-roller-cup','Наружная обойма роликового подшипника ведомой шестерни','Counter driven gear roller outer ring','90365-37001'),
 ('counter-roller-cone','Внутренняя обойма роликового подшипника','Counter driven gear roller inner ring','90365-37001'),
 ('counter-roller','Отдельный цилиндрический ролик подшипника','Counter individual cylindrical roller','90365-37001'),
 ('counter-roller-cage','Сепаратор цилиндрического роликового подшипника','Counter driven gear roller cage','90365-37001'),
 ('counter-thrust-race','Упорная дорожка подшипника ведомой шестерни','Counter driven thrust race','90374-41001'),
 ('counter-thrust-cage','Сепаратор упорного игольчатого подшипника ведомой шестерни','Counter driven thrust needle cage','90374-41001'),
 ('counter-thrust-needle','Отдельная игла упорного подшипника ведомой шестерни','Counter individual thrust needle','90374-41001'),
]
def pid(n):return 'engine.transmission.a244l_planet_'+n.replace('-','_')
note='Оригинальная учебная реконструкция по каталогу. Геометрия зубьев, число зубьев и повторных компонентов, размеры, положения и передаточные отношения не подтверждены; не заводская CAD, расчёт или регламент ремонта.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[RB,RP,MAN] if n.startswith('reverse') else [PL,PP,MAN]
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, иллюстративная геометрия'
 if n.startswith(('front-carrier','front-pin','front-gear','front-needle','front-thrust','rear-carrier','rear-pin','rear-gear','rear-needle','rear-thrust','counter-','oneway-two','reverse-return')):variant+='; артикул может относиться к заводскому узлу в сборе'
 if oem=='35720-12030':variant+='; также 35720-17010/-32010, разновидность уточнить по VIN'
 if n=='front-flange-thrust-cage' or n=='front-flange-thrust-needle':variant+='; также 90374-22005'
 asset='public/parts/raum-5efe/a244l-planet-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; X along shaft',sources=src,geometryCertainty=note)
 if n.endswith(('needle','needle-roller','sprag','counter-roller')):q['minimumTriangles']=80
 assert (P.parent.parent/asset).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
known={x['id'] for x in m['parts']}
def mm(v):return [round(x/1000,8) for x in v]
def radial(x,r,a,c=(0,0)):return (x,c[1]+r*sin(a),-c[0]-r*cos(a))
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  part=n if n.startswith('engine.') else pid(n);assert part in known,n
  group.append(dict(id=id,partId=part,position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[PL,PP,RB,RP,MAN],direction=[1.15,.85,1.45],groups=g)
layout=P/'transmission_layouts.json';data=json.loads(layout.read_text());by={x['id']:x for x in data['assemblies']}
# Reuse exact physical sun gear from previous brake assembly when combined.
sun=next(z for g in by['a244l_second_brake']['groups'] for z in g['instances'] if z['id']=='sun-gear')
g,add,i=groups();s=add('sun','Общая солнечная шестерня обоих рядов')
s.append({**sun,'id':'shared-sun-gear','explode':mm((0,85,0))})
def row(key,x,w,label):
 s=add(key+'-ring',f'{label}: коронная шестерня и фланец')
 i(s,'ring-'+key,key+'-ring-gear',(x,0,0),(0,110,0))
 i(s,'flange-'+key,key+'-ring-flange',(x+(w/2+5)*(1 if key=='front' else -1),0,0),(95 if key=='front' else -95,0,0))
 i(s,'snap-'+key,key+'-ring-snap',(x+(w/2+2)*(1 if key=='front' else -1),0,0),(130 if key=='front' else -130,20,0))
 s=add(key+'-carrier',f'{label}: водило, три сателлита, оси, шайбы и игольчатые ролики')
 i(s,key+'-carrier-front',key+'-carrier-front',(x+w/2+2,0,0),(55,0,0))
 i(s,key+'-carrier-rear',key+'-carrier-rear',(x-w/2-2,0,0),(-55,0,0))
 for j in range(3):
  a=2*pi*j/3;center=radial(x,37.5,a)
  i(s,f'{key}-pin-{j+1}',key+'-pin',center,radial(100,16,a),(a,0,0))
  i(s,f'{key}-gear-{j+1}',key+'-gear',center,radial(15,32,a),(a+.06,0,0))
  i(s,f'{key}-needle-cage-{j+1}',key+'-needle-cage',center,radial(-25,34,a),(a,0,0))
  for k in range(12):
   b=2*pi*k/12
   pos=(x,center[1]+5.83*sin(b),center[2]-5.83*cos(b))
   i(s,f'{key}-planet-{j+1}-needle-{k+1:02d}',key+'-needle-roller',pos,radial(-20,48,a))
  for k,sign in enumerate([-1,1],1):
   i(s,f'{key}-planet-{j+1}-washer-{k}',key+'-thrust',radial(x+sign*(w/2+.7),37.5,a),radial(sign*40,42,a))
row('front',-306,24,'Передний ряд')
row('rear',-336.5,21,'Задний ряд')
s=add('thrust-bearings','Упорные подшипники и шайбы между рядами')
for key,x,r in [('front-flange',-287,31.5),('front-row',-322,31),('rear-flange',-354,32)]:
 i(s,key+'-race',key+'-thrust-race',(x-1.5,0,0),(0,-65,0))
 i(s,key+'-cage',key+'-thrust-cage',(x,0,0),(0,-85,0))
 for j in range(18):
  a=2*pi*(j+.5)/18;i(s,f'{key}-needle-{j+1:02d}',key+'-thrust-needle',radial(x,r,a),radial(0,19,a),(a,pi/2,0))
i(s,'carrier-washer-two','carrier-washer-two',(-320,0,0),(30,-65,0));i(s,'carrier-washer-three','carrier-washer-three',(-349,0,0),(-35,-65,0))
i(s,'intermediate-seal','intermediate-seal',(-357,0,0),(-65,-65,0))
s=add('oneway','Муфта свободного хода №2: обоймы, сепаратор и элементы')
for n,ex in [('oneway-two-inner',(-45,-85,0)),('oneway-two-outer',(-80,-85,0)),('oneway-two-cage',(-60,-100,0))]:i(s,n,n,(-355,0,0),ex)
for j in range(18):
 a=2*pi*j/18;i(s,f'oneway-sprag-{j+1:02d}','oneway-two-sprag',radial(-355,40,a),radial(-70,25,a),(a,0,0))
i(s,'oneway-snap','oneway-two-snap',(-363,0,0),(-110,-80,0));i(s,'race-snap','oneway-outer-snap',(-347,0,0),(30,-80,0))
# Separate the two rows at full explosion without changing actual assembly positions.
for q in g:
 if q['id'].startswith(('front-','rear-')):
  for z in q['instances']:z['explode'][0]=round(z['explode'][0]+(.12 if q['id'].startswith('front-') else -.12),8)
planet=g;newa=[assembly('a244l_planetary_rows','Передний и задний планетарные ряды A244L','Общая солнечная шестерня · водила · венцы · отдельные иглы',g,'Три сателлита в каждом учебном ряду и условное сочетание 30/15/60 зубьев; точное количество и передаточное отношение A244L не заявлены.')]
g,add,i=groups();s=add('reverse-piston','Поршень тормоза первой и задней передач и возвратные пружины')
i(s,'piston','reverse-piston',(-391,0,0),(-145,0,0),(0,pi,0))
i(s,'inner-seal','reverse-inner-seal',(-388,0,0),(-125,40,0))
i(s,'outer-seal','reverse-outer-seal',(-388,0,0),(-125,0,45))
i(s,'retainer','reverse-return-retainer',(-380,0,0),(-80,0,0))
for j in range(18):
 a=2*pi*j/18;i(s,f'return-spring-{j+1:02d}','reverse-return-spring',radial(-384,68,a),radial(-105,25,a))
i(s,'spring-snap','reverse-snap',(-378,0,0),(-65,35,0))
s=add('reverse-pack','Пакет тормоза первой и задней передач')
for j in range(5):
 x=-376+3.9*j
 i(s,f'steel-{j+1}','reverse-steel',(x,0,0),(30+j*19,0,0))
 i(s,f'friction-{j+1}','reverse-friction',(x+1.95,0,0),(40+j*19,0,0))
# Same EPC 35676-12030 model; this is a second physical occurrence, not
# an alias of the 2nd brake's backing flange.
i(s,'backing-flange','engine.transmission.a244l_clutch_second_flange',(-355,0,0),(145,0,0))
reverse=g;newa.append(assembly('a244l_reverse_brake','Тормоз первой и задней передач A244L','Поршень · пружины · фрикционы · упорная пластина',g,'Пластина 35676-12030 повторно используется как отдельный физический экземпляр того же типа. Пять фрикционов показаны условно.'))
g,add,i=groups();s=add('counter-gears','Промежуточные шестерни и вал')
i(s,'drive-shaft','counter-drive-shaft',(-365,0,0),(75,0,0))
i(s,'driven-gear','counter-driven-gear',(-365,14,-82),(-75,0,-55))
i(s,'nut','counter-nut',(-381,14,-82),(-145,0,-55),(0,0,0))
s=add('ball-bearing','Шариковый подшипник первичного вала промежуточной передачи')
for key,ex in [('inner',(55,35,0)),('outer',(90,35,0))]:i(s,'ball-'+key,'counter-bearing-'+key,(-327,0,0),ex)
i(s,'ball-cage','counter-ball-cage',(-327,0,0),(75,35,0));i(s,'snap','counter-bearing-snap',(-319,0,0),(130,35,0))
for j in range(14):
 a=2*pi*j/14;i(s,f'ball-{j+1:02d}','counter-ball',radial(-327,23,a),radial(75,20,a))
s=add('roller-bearing','Цилиндрический роликовый подшипник ведомой шестерни')
for key,ex in [('cup',(-75,55,-55)),('cone',(-45,55,-55)),('cage',(-60,55,-55))]:i(s,'roller-'+key,'counter-roller-'+key,(-350,14,-82),ex)
for j in range(16):
 a=2*pi*j/16;i(s,f'roller-{j+1:02d}','counter-roller',radial(-350,21,a,(82,14)),radial(-60,20,a))
s=add('counter-thrust','Упорный игольчатый подшипник ведомой шестерни')
i(s,'race','counter-thrust-race',(-378,14,-82),(-80,-55,-55));i(s,'cage','counter-thrust-cage',(-380,14,-82),(-100,-55,-55))
for j in range(18):
 a=2*pi*(j+.5)/18;i(s,f'thrust-needle-{j+1:02d}','counter-thrust-needle',radial(-380,23,a,(82,14)),radial(-100,20,a),(a,pi/2,0))
counter=g;newa.append(assembly('a244l_counter_gears','Промежуточная передача A244L','Ведущая и ведомая шестерни · шарики · ролики · иглы',g,'Число зубьев и осевые/радиальные положения иллюстративны; вторичный привод и повышающая ступень ещё не сведены.'))
# Shared sun gear is deduplicated when with the clutch train. Reverse
# flange is a distinct physical occurrence of the identical type.
clutch=by['a244l_clutch_train'];g=[]
for prefix,gs,shift in [('clutches',clutch['groups'],470),('planetary',planet,-260),('reverse',reverse,-610),('counter',counter,-800)]:
 for src in gs:
  q=copy.deepcopy(src);q['id']=prefix+'-'+q['id']
  q['instances']=[z for z in q['instances'] if not(prefix=='planetary' and z['id']=='shared-sun-gear')]
  if not q['instances']:continue
  for z in q['instances']:
   z['id']=prefix+'/'+z['id'];z['explode'][0]=round(z['explode'][0]+shift/1000,8)
  g.append(q)
newa.append(assembly('a244l_mechanical_train','Механическая часть АКПП A244L: сцепления и планетарные передачи','Разборные осевые пакеты · два ряда · тормоз · промежуточная передача',g,'Солнечная шестерня физически одна. Учебная осевая компоновка; повышающая ступень, гидроблок, регулятор и финальная привязка картера ещё не включены.'))
data['assemblies']=[x for x in data['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa
layout.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for s in q['groups'] for z in s['instances']];print(q['id'],len(l),len(set(z['partId'] for z in l)))
print('NEW_MODELS',len(new))
