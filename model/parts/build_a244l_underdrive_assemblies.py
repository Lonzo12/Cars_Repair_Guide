"""Register A244L countershaft underdrive and governor visual components."""
from pathlib import Path
import json, math,copy
from math import sin,cos,pi
P=Path(__file__).resolve().parent
UD='https://xparts.kbsr.co.jp/chassis/EXZ10/overdrive-gear-atm-05-1997-a244l-a244f-9705'
UP='https://xparts.kbsr.co.jp/catalog/M/9a5/9a5de7038207975f64028f6b1e36dd93.png'
GV='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-oil-pump-governor-atm-05-1997-a244l-a244f-9705'
GP='https://xparts.kbsr.co.jp/catalog/M/d51/d51fba70cc2b5af0d37035b23edcc480.png'
TR='https://gt4.mwp.id.au/Toyota%20Manuals/Mechanics%20Training/Toyota%20-%20Automatic%20Transmissions%20-%2005%20Power%20Flow.pdf#page=20'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[
('ud-input-shaft','Входной вал дополнительной планетарной ступени','Underdrive input countershaft','34301-20010'),
('ud-sun-gear','Полая солнечная шестерня дополнительной ступени','Underdrive planetary sun gear','34302-20010'),
('ud-sun-snap','Стопор солнечной шестерни дополнительной ступени','Underdrive sun gear snap ring','90521-48001'),
('ud-carrier-front','Передняя пластина водила дополнительной ступени','Underdrive planetary carrier front plate','34330-12030'),
('ud-carrier-rear','Задняя пластина водила дополнительной ступени','Underdrive planetary carrier rear plate','34330-12030'),
('ud-planet-pinion','Отдельный сателлит дополнительной ступени','Underdrive individual planet pinion','34330-12030'),
('ud-planet-pin','Ось сателлита дополнительной ступени','Underdrive planet pin shaft','34330-12030'),
('ud-planet-cage','Сепаратор игольчатого подшипника сателлита дополнительной ступени','Underdrive planet needle cage','34330-12030'),
('ud-planet-needle','Отдельная игла подшипника сателлита дополнительной ступени','Underdrive planet individual needle','34330-12030'),
('ud-planet-washer','Упорная шайба сателлита дополнительной ступени','Underdrive planet pin thrust washer','34330-12030'),
('ud-ring-gear','Коронная шестерня дополнительной ступени','Underdrive internal ring gear','34341-20010'),
('ud-ring-snap','Стопор коронной шестерни дополнительной ступени','Underdrive ring gear snap ring','90521-98001'),
('ud-clutch-drum','Барабан сцепления дополнительной ступени','Underdrive clutch drum','34204-12020'),
('ud-clutch-piston','Кольцевой поршень сцепления дополнительной ступени','Underdrive clutch piston','34205-12020'),
('ud-clutch-inner-seal','Внутреннее уплотнение поршня дополнительного сцепления','Underdrive clutch inner seal','90301-98001'),
('ud-clutch-outer-seal','Наружное уплотнение поршня дополнительного сцепления','Underdrive clutch outer seal','90301-98003'),
('ud-clutch-return-retainer','Пластина возвратных пружин дополнительного сцепления','Underdrive clutch spring retainer','34246-12010'),
('ud-clutch-return-spring','Отдельная возвратная пружина дополнительного сцепления','Underdrive individual clutch return spring','34206-12010'),
('ud-clutch-return-snap','Стопор возвратной пружины дополнительного сцепления','Underdrive return spring snap ring','90520-52262'),
('ud-clutch-disc-one','Фрикционный диск дополнительного сцепления №1','Underdrive clutch friction disc No.1','34261-20010'),
('ud-clutch-plate-one','Стальной диск дополнительного сцепления №1','Underdrive clutch steel plate No.1','34263-12010'),
('ud-clutch-flange-one','Подборочная упорная пластина дополнительного сцепления №1','Underdrive clutch flange No.1','34265-12030'),
('ud-clutch-flange-snap','Стопор упорной пластины дополнительного сцепления','Underdrive clutch flange snap ring','90521-99015'),
('ud-brake-piston','Кольцевой поршень тормоза дополнительной ступени','Underdrive brake piston','34253-12010'),
('ud-brake-inner-seal','Внутреннее уплотнение поршня дополнительного тормоза','Underdrive brake inner piston seal','90301-57188'),
('ud-brake-outer-seal','Наружное уплотнение поршня дополнительного тормоза','Underdrive brake outer piston seal','90301-56007'),
('ud-brake-return-retainer','Обойма возвратных пружин дополнительного тормоза','Underdrive brake return spring retainer','34207-12010'),
('ud-brake-return-spring','Отдельная возвратная пружина дополнительного тормоза','Underdrive individual brake return spring','34207-12010'),
('ud-clutch-disc-two','Фрикционный диск дополнительного сцепления №2','Underdrive clutch friction disc No.2','34262-12020'),
('ud-clutch-plate-two','Стальной диск дополнительного сцепления №2','Underdrive clutch steel plate No.2','34264-12010'),
('ud-clutch-flange-two','Упорная пластина дополнительного сцепления №2','Underdrive clutch flange No.2','34266-12010'),
('ud-clutch-thrust','Упорная шайба барабана дополнительного сцепления','Underdrive clutch drum thrust washer','34391-12010'),
('ud-oneway-inner','Внутренняя обойма дополнительной муфты свободного хода','Underdrive one-way clutch inner race','34360-12010'),
('ud-oneway-outer','Зубчатая наружная обойма дополнительной муфты','Underdrive one-way clutch outer race','34360-12010'),
('ud-oneway-sprag','Отдельный заклинивающий элемент дополнительной муфты','Underdrive one-way clutch individual sprag','34360-12010'),
('ud-oneway-cage','Сепаратор дополнительной муфты свободного хода','Underdrive one-way clutch cage','34360-12010'),
('ud-oneway-retainer','Стопор дополнительной муфты свободного хода','Underdrive one-way clutch retainer','35793-10010'),
]
for key,ru,en,oem in [('one','№1','No.1','90365-38002'),('two','№2','No.2','90365-30021')]:
 for name,nr,ne in [('inner','Внутренняя обойма','Inner ring'),('outer','Наружная обойма','Outer ring'),('cage','Сепаратор','Cage'),('roller','Отдельный ролик','Individual roller')]:
  rows.append((f'ud-bearing-{key}-{name}',f'{nr} роликового подшипника дополнительной ступени {ru}',f'{ne} of underdrive bearing {en}',oem))
rows += [
('ud-input-needle-cage','Сепаратор игольчатого подшипника входного вала','Underdrive input shaft needle cage','90374-31002'),
('ud-input-needle','Отдельная игла подшипника входного вала','Underdrive input shaft individual needle','90374-31002'),
('ud-sun-needle-cage','Сепаратор игольчатого подшипника солнечной шестерни','Underdrive sun bearing needle cage','90364-31003'),
('ud-sun-needle','Отдельная игла подшипника солнечной шестерни','Underdrive sun bearing individual needle','90364-31003'),
('ud-bearing-retainer','Стопорная пластина роликового подшипника','Underdrive roller bearing retainer','35193-12010'),
('ud-bearing-retainer-bolt','Болт стопорной пластины роликового подшипника','Underdrive bearing retainer bolt','90119-08208'),
('ud-input-nut','Гайка входного вала дополнительной ступени','Underdrive input shaft retaining nut','90179-26003'),
('ud-case-seal','Разрезное кольцо уплотнения картера дополнительной ступени','Underdrive case seal ring','35617-16010'),
('ud-input-thrust','Упорная дорожка входного вала дополнительной ступени','Underdrive input shaft thrust race','35789-12010'),
('gov-cover','Полая крышка центробежного регулятора','Governor hollow cover','35149-20010'),
('gov-cover-seal','Уплотнительное кольцо крышки регулятора','Governor cover O-ring','90301-68001'),
('gov-adapter','Открытый переходник корпуса регулятора','Governor body adapter','35157-20031'),
('gov-gasket','Прокладка переходника корпуса регулятора','Governor adapter gasket','35146-20010'),
('gov-cover-bracket','Удерживающая скоба крышки регулятора','Governor cover retaining bracket','35188-20010'),
('gov-cover-bolt','Болт скобы крышки регулятора','Governor cover bracket bolt','91611-B0614'),
('gov-adapter-bolt','Болт крепления переходника регулятора','Governor adapter mounting bolt','90105-06053'),
('gov-thrust-washer','Упорная шайба регулятора','Governor thrust washer','35189-32011'),
('gov-body','Полый корпус центробежного регулятора с валиком','Governor hollow body and spindle','35480-46010'),
('gov-weight','Условный центробежный грузик регулятора','Representative governor flyweight','35480-46010'),
('gov-weight-pin','Ось грузика регулятора','Governor flyweight pivot pin','35480-46010'),
('gov-weight-spring','Возвратная пружина грузика регулятора','Governor flyweight return spring','35480-46010'),
('gov-spool','Условный подвижный золотник регулятора','Representative governor sliding spool','35480-46010'),
('gov-spool-spring','Возвратная пружина золотника регулятора','Governor spool return spring','35480-46010'),
('gov-driven-gear','Ведомая шестерня центробежного регулятора','Governor driven gear','35489-16020'),
]
def pid(n):return 'engine.transmission.a244l_'+n.replace('-','_')
note='Оригинальная учебная реконструкция по EPC и техническому обучению Toyota A240. Размеры, зубья, количество пластин, роликов, игл и пружин, посадки и внутренности условные. Не заводская CAD, не гидравлическая схема, не параметры регулировки.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 src=[GV,GP,TR,MAN] if n.startswith('gov-') else [UD,UP,TR,MAN]
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, учебная геометрия'
 if oem in ('34330-12030','34360-12010','35480-46010','90365-38002','90365-30021','90374-31002','90364-31003','34207-12010'):variant+='; OE относится к заводскому узлу в сборе'
 if n=='ud-clutch-drum':variant+='; альтернативы 34204-12H00/-12040'
 if oem=='34330-12030':variant+='; также 34330-20020'
 if oem=='34360-12010':variant+='; также 34360-12030'
 if n=='ud-clutch-flange-one':variant+='; одна условная толщина из шести альтернатив'
 if n in ('ud-brake-inner-seal','ud-brake-outer-seal'):variant+='; точный номер уплотнения и совместимость не подтверждены, отдельная схема формы';oem=None
 asset='public/parts/raum-5efe/a244l-'+n+'.glb'
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; local X along shaft',sources=src,geometryCertainty=note)
 if n.endswith(('needle','roller','sprag','pin')):q['minimumTriangles']=80
 assert (P.parent.parent/asset).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,8) for x in v]
C=(82,14)
def radial(x,r,a,c=C):return (x,c[1]+r*sin(a),-c[0]-r*cos(a))
def ex(x,r=0,a=0):return (x,r*sin(a),-r*cos(a))
def axis(x):return radial(x,0,0)
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  assert pid(n) in ids,n
  group.append(dict(id=id,partId=pid(n),position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[UD,UP,GV,GP,TR,MAN],direction=[1.15,.85,1.45],groups=g)
g,add,i=groups();s=add('shaft','Входной вал дополнительной ступени, гайка и опорные подшипники')
i(s,'shaft','ud-input-shaft',axis(-303),(160,0,0))
i(s,'nut','ud-input-nut',axis(-368),(-100,0,0))
i(s,'seal','ud-case-seal',axis(-373),(-125,40,0));i(s,'seal-two','ud-case-seal',axis(-375),(-145,40,0))
i(s,'thrust','ud-input-thrust',axis(-367),(-95,45,0))
for key,x,R,N,shift in [('one',-382,22.5,16,-165),('two',-250,18.5,14,120)]:
 for n,delta in [('inner',-20),('outer',20),('cage',0)]:i(s,key+'-'+n,'ud-bearing-'+key+'-'+n,axis(x),(shift+delta,0,0))
 for j in range(N):
  a=2*pi*j/N;i(s,f'{key}-roller-{j+1:02d}','ud-bearing-'+key+'-roller',radial(x,R,a),ex(shift,18,a))
i(s,'bearing-retainer','ud-bearing-retainer',axis(-389),(-210,38,0))
for j,a in enumerate([-.65,.65],1):i(s,f'retainer-bolt-{j}','ud-bearing-retainer-bolt',radial(-389,30,a),ex(-235,15,a),(0,0,pi/2))
for key,x in [('input',-347),('sun',-322)]:
 i(s,key+'-needle-cage','ud-'+key+'-needle-cage',axis(x),(-80 if key=='input' else 80,-95,0))
 for j in range(16):
  a=2*pi*j/16;i(s,f'{key}-needle-{j+1:02d}','ud-'+key+'-needle',radial(x,13.4,a),ex(-80 if key=='input' else 80,18,a))
s=add('planet','Дополнительный планетарный ряд, водило, венец и отдельные иглы')
X=-338;i(s,'sun','ud-sun-gear',axis(X),(0,100,0))
i(s,'sun-snap','ud-sun-snap',axis(X+13),(65,90,0))
i(s,'ring','ud-ring-gear',axis(X),(-85,90,0))
i(s,'ring-snap','ud-ring-snap',axis(X-13),(-140,50,0))
i(s,'carrier-front','ud-carrier-front',axis(X+12),(85,0,0));i(s,'carrier-rear','ud-carrier-rear',axis(X-12),(-85,0,0))
for j in range(3):
 a=2*pi*j/3;c=radial(X,29,a)
 i(s,f'pin-{j+1}','ud-planet-pin',c,ex(110,25,a))
 i(s,f'gear-{j+1}','ud-planet-pinion',c,ex(0,32,a),(a,0,0))
 i(s,f'cage-{j+1}','ud-planet-cage',c,ex(-28,45,a))
 for k in range(10):
  b=2*pi*k/10;pos=(X,c[1]+4.45*sin(b),c[2]-4.45*cos(b))
  i(s,f'planet-{j+1}-needle-{k+1:02d}','ud-planet-needle',pos,ex(-30,52,a))
 for k,sgn in enumerate([-1,1],1):i(s,f'planet-{j+1}-washer-{k}','ud-planet-washer',radial(X+sgn*10.9,29,a),ex(sgn*48,45,a))
s=add('clutch','Дополнительное сцепление №1: барабан, поршень, пружины, диски')
for n,x,shift in [('ud-clutch-drum',-282,155),('ud-clutch-piston',-288,98),('ud-clutch-inner-seal',-291,115),('ud-clutch-outer-seal',-291,120),('ud-clutch-return-retainer',-298,65),('ud-clutch-return-snap',-299.5,50),('ud-clutch-thrust',-281,180)]:
 i(s,n,n,axis(x),(shift,25 if n.endswith('seal') else 0,0))
for j in range(12):
 a=2*pi*j/12;i(s,f'clutch-spring-{j+1:02d}','ud-clutch-return-spring',radial(-295,34,a),ex(80,18,a))
for j in range(4):
 x=-301-j*3.7
 i(s,f'clutch-steel-{j+1}','ud-clutch-plate-one',axis(x),(36-j*17,0,0))
 i(s,f'clutch-friction-{j+1}','ud-clutch-disc-one',axis(x-1.85),(26-j*17,0,0))
i(s,'clutch-flange','ud-clutch-flange-one',axis(-316),(-50,0,0))
i(s,'clutch-flange-snap','ud-clutch-flange-snap',axis(-318),(-75,0,0))
s=add('oneway','Муфта свободного хода дополнительной ступени')
for n,shift in [('ud-oneway-inner',-20),('ud-oneway-outer',-60),('ud-oneway-cage',-40),('ud-oneway-retainer',-85)]:i(s,n,n,axis(-322),(shift,-90,0))
for j in range(16):
 a=2*pi*j/16;i(s,f'oneway-sprag-{j+1:02d}','ud-oneway-sprag',radial(-322,29.5,a),ex(-40,20,a),(a,0,0))
s=add('brake','Дополнительный тормоз и фрикционный пакет №2')
for n,x,shift in [('ud-brake-piston',-389,-195),('ud-brake-inner-seal',-385,-185),('ud-brake-outer-seal',-385,-185),('ud-brake-return-retainer',-380,-155)]:
 i(s,n,n,axis(x),(shift,-30 if n.endswith('seal') else 0,0),(0,pi if n=='ud-brake-piston' else 0,0))
for j in range(14):
 a=2*pi*j/14;i(s,f'brake-spring-{j+1:02d}','ud-brake-return-spring',radial(-383,43,a),ex(-170,18,a))
for j in range(4):
 x=-377+j*3.7
 i(s,f'brake-steel-{j+1}','ud-clutch-plate-two',axis(x),(-130+j*15,0,0))
 i(s,f'brake-friction-{j+1}','ud-clutch-disc-two',axis(x+1.85),(-120+j*15,0,0))
i(s,'brake-flange','ud-clutch-flange-two',axis(-362),(-72,0,0))
underdrive=g;newa=[assembly('a244l_underdrive','Дополнительная планетарная ступень АКПП A244L','Входной вал · сателлиты · сцепление · тормоз · ролики',g,'В каталоге раздел Overdrive Gear, компоненты называются Underdrive. По учебной схеме Toyota A240 четвёртая ступень находится на промежуточном валу; точная привязка к корпусу EXZ10 и передаточное отношение не подтверждены.')]
g,add,i=groups();s=add('governor-cover','Крышка, прокладка, переходник и крепёж')
i(s,'cover','gov-cover',(0,0,0),(95,0,0));i(s,'cover-seal','gov-cover-seal',(-6,0,0),(55,30,0))
i(s,'adapter','gov-adapter',(-38,0,0),(-75,0,0));i(s,'gasket','gov-gasket',(-39,0,0),(-115,0,0))
i(s,'cover-bracket','gov-cover-bracket',(-5,0,0),(60,40,0))
for j,a in enumerate([-.45,.45],1):i(s,f'cover-bolt-{j}','gov-cover-bolt',radial(-5,34,a,(0,0)),ex(90,18,a),(0,0,-pi/2))
for j in range(3):
 a=2*pi*j/3;i(s,f'adapter-bolt-{j+1}','gov-adapter-bolt',radial(-34,20,a,(0,0)),ex(-55,25,a),(0,0,-pi/2))
s=add('governor-body','Корпус центробежного регулятора, условные грузики и золотник')
i(s,'body','gov-body',(-20,0,0),(0,0,0));i(s,'thrust','gov-thrust-washer',(-10,0,0),(30,-35,0))
for j in range(2):
 a=pi*j
 i(s,f'weight-{j+1}','gov-weight',radial(-13,14,a,(0,0)),ex(0,40,a),(a,0,0))
 i(s,f'weight-pin-{j+1}','gov-weight-pin',radial(-9,14,a,(0,0)),ex(40,55,a),(a,0,0))
 i(s,f'weight-spring-{j+1}','gov-weight-spring',radial(-19,12,a,(0,0)),ex(-35,45,a),(a,0,0))
i(s,'spool','gov-spool',(-20,0,0),(10,70,0))
i(s,'spool-spring','gov-spool-spring',(-4,0,0),(55,70,0))
i(s,'gear','gov-driven-gear',(-65,0,0),(-145,0,0))
governor=g;newa.append(assembly('a244l_governor','Центробежный регулятор АКПП A244L','Крышка · переходник · шестерня · грузики · золотник',g,'Герметичный корпус 35480-46010 разобран виртуально. Внутреннее устройство показано типовым: число грузиков, пружины и золотник не заводские данные.'))
path=P/'transmission_layouts.json';d=json.loads(path.read_text());d['assemblies']=[x for x in d['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa;path.write_text(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for s in q['groups'] for z in s['instances']];print(q['id'],len(l),len(set(z['partId'] for z in l)))
print('NEW_MODELS',len(new))
