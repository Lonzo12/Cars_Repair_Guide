"""Register original transaxle case, sump and differential component models."""
from pathlib import Path
import json,math,copy
from math import pi,cos,sin,atan2
P=Path(__file__).resolve().parent
CASE='https://xparts.kbsr.co.jp/chassis/EXZ10/transmission-case-oil-pan-atm-05-1997-a244l-9705-exz10'
CPIC='https://xparts.kbsr.co.jp/catalog/M/c29/c29c8914d9eb2fc2780bb50c79049f99.png'
DIFF='https://xparts.kbsr.co.jp/chassis/EXZ10/front-axle-housing-differential-05-1997-a244l-9705-exz10'
DPIC='https://xparts.kbsr.co.jp/catalog/M/169/1692a6cf71f48ff66d59ebe61e27b977.png'
PHOTO='https://ruavto.com/toyota/p1143'
PHOTO2='https://autoparts.beforward.jp/detail/Transmission---Drivetrain/Transmission-Assemblies/PASKU387330/'
MAN='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=80'
rows=[
('bellhousing','Картер гидротрансформатора и передняя опора дифференциала','Transaxle bellhousing and front differential housing','35105-10015'),
('case-body','Основной литой картер АКПП','Main transaxle cast case','35101-16022'),
('case-rear-cover','Задняя литая крышка картера АКПП','Transaxle rear cover','35102-16031'),
('case-joint-bolt','Болт стыка картера и колокола','Transaxle case joint bolt','90105-08066'),
('case-engine-bolt','Болт колокола к двигателю','Transaxle-to-engine bolt','90105-10097'),
('case-engine-bolt-long','Длинный болт колокола к двигателю','Long transaxle-to-engine bolt','90119-12168'),
('case-rear-bolt','Болт задней крышки АКПП','Rear cover fastener','90105-08068'),
('case-dowel','Установочный штифт картера','Case alignment dowel','90250-10021'),
('case-dowel-large','Установочный штифт картера увеличенного размера','Case alignment dowel alternative','90250-11001'),
('case-shield','Штампованная защита картера','Transaxle case protector','33117-12030'),
('case-stiffener','Усиливающая перемычка картера','Case stiffener RH','33118-16030'),
('case-shield-bolt','Болт крепления защиты картера','Case protector bolt','90105-08040'),
('case-oil-pan','Открытый штампованный поддон АКПП','Automatic transmission oil pan','35106-12070'),
('case-pan-gasket','Прокладка по контуру поддона АКПП','Automatic transmission pan gasket','35168-12020'),
('case-pan-bolt','Болт поддона АКПП','Transmission oil pan bolt','90119-06173'),
('case-drain-plug','Сливная пробка поддона ATF','Automatic transmission drain plug','90341-10006'),
('case-drain-gasket','Уплотнение сливной пробки ATF','Transmission drain gasket','35178-30010'),
('case-pan-magnet','Магнит-уловитель частиц в поддоне','Transmission pan oil cleaner magnet','35394-30011'),
('case-filler-tube','Изогнутая заливная трубка ATF с лапкой','ATF filler tube','35013-46010'),
('case-filler-o-ring','Уплотнительное кольцо заливной трубки','ATF filler tube O-ring','90301-09173'),
('case-dipstick','Щуп уровня ATF с рукояткой','Transmission oil level dipstick','35103-46010'),
('case-breather','Открытый сапун картера АКПП','Automatic transmission breather nipple','90930-03101'),
('case-breather-hose','Формованный шланг сапуна АКПП','Transmission breather hose','90447-11037'),
('case-breather-clip','Пружинный хомут шланга сапуна','Breather hose spring clip','96132-51000'),
('case-port-plug','Резьбовая пробка канала картера','Transaxle case threaded plug','90341-08001'),
('case-port-o-ring','Уплотнение пробки канала картера','Transaxle case plug O-ring','90301-06196'),
('case-speedo-cover','Крышка отверстия привода спидометра','Speedometer drive hole cover','33403-35230'),
('case-speedo-o-ring','Уплотнение крышки спидометра','Speedometer hole O-ring','96711-24030'),
('case-axle-seal','Радиальный сальник выхода привода','Axle output radial lip seal',None),
('diff-carrier','Открытый каркас корпуса дифференциала','Differential case with access windows','41301-17021'),
('diff-ring-gear','Ведомая коронная шестерня главной передачи','Front differential ring gear','41221-20230'),
('diff-ring-bolt','Болт ведомой шестерни дифференциала','Ring gear setting bolt','90101-11353'),
('diff-lock-plate','Стопорная пластина пары болтов ведомой шестерни','Ring gear bolt lock plate','41222-12050'),
('diff-side-gear','Полуосевая коническая шестерня','Differential side bevel gear','41331-12011'),
('diff-spider-gear','Сателлит дифференциала','Differential pinion spider gear','41341-12030'),
('diff-side-thrust','Упорная шайба полуосевой шестерни','Side gear thrust washer','41361-17010'),
('diff-spider-thrust','Упорная шайба сателлита','Spider gear thrust washer','41351-12020'),
('diff-cross-shaft','Ось сателлитов дифференциала','Differential pinion cross shaft','41342-12140'),
('diff-cross-retainer','Стопорный прямой штифт оси сателлитов','Cross shaft retainer pin','90250-06058'),
('diff-bearing-cup','Наружная чашка конического подшипника дифференциала','Differential tapered bearing outer cup','90368-38002'),
('diff-bearing-cone','Внутренняя обойма подшипника дифференциала','Differential tapered bearing inner cone','90368-38002'),
('diff-bearing-cage','Сепаратор роликов подшипника дифференциала','Differential tapered bearing cage','90368-38002'),
('diff-bearing-roller','Отдельный конический ролик подшипника дифференциала','Individual differential tapered bearing roller','90368-38002'),
('diff-bearing-shim','Подборочная регулировочная шайба подшипника','Differential selective bearing shim','90201-41010'),
('diff-drive-pinion','Ведущая цилиндрическая шестерня главной передачи с валом','Final drive pinion and shaft','41206-20030'),
('diff-pinion-bearing-cup','Наружная чашка подшипника ведущего вала','Pinion bearing cup','90366-30019'),
('diff-pinion-bearing-cone','Внутренняя обойма подшипника ведущего вала','Pinion bearing cone','90366-30019'),
('diff-pinion-bearing-cage','Сепаратор подшипника ведущего вала','Pinion bearing cage','90366-30019'),
('diff-pinion-bearing-roller','Отдельный конический ролик подшипника ведущего вала','Individual pinion tapered roller','90366-30019'),
('diff-pinion-spacer','Распорная втулка подшипника ведущего вала','Final drive pinion bearing spacer','41231-17010'),
]
def pid(n):return 'engine.transmission.a244l_'+n.replace('-','_')
note='Оригинальная учебная реконструкция по EPC и доступным внешним фотографиям. Размеры, геометрия литья, посадки, зубчатые профили, количество болтов и роликов условные. Не заводской CAD, не расчет зацепления и не ремонтная инструкция.'
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,oem in rows:
 variant='Toyota Raum EXZ10 2WD 2000; A244L-01A, иллюстративная геометрия'
 if n.startswith('diff-bearing-'):variant+='; показано условное общее исполнение 90368-38002/-38010, выбор по VIN/стороне'
 if n.startswith('diff-pinion-bearing-'):variant+='; OE принадлежит подшипнику в сборе; также 90366-30020'
 if n in ('diff-bearing-shim','diff-side-thrust'):variant+='; одна условная толщина из нескольких каталожных альтернатив'
 if n=='case-oil-pan':variant+='; также 35106-12110, точная дата перехода не проверена'
 if n=='case-pan-gasket':variant+='; также 35168-12080'
 if n=='case-drain-plug':variant+='; также 90341-10011'
 src=[DIFF,DPIC,PHOTO,MAN] if n.startswith('diff-') or n=='bellhousing' else [CASE,CPIC,PHOTO,PHOTO2,MAN]
 q=dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/a244l-'+n+'.glb',variant=variant,oemReference=oem,dimensionsMm=None,origin='glTF metres Y up; X across, negative X toward transaxle',sources=src,geometryCertainty=note)
 if n in ('case-shield','case-port-plug','case-stiffener','diff-lock-plate'):q['minimumTriangles']=12
 assert (P.parent.parent/q['asset']).is_file(),n
 new.append(q)
ids={x['id'] for x in new};m['parts']=[x for x in m['parts'] if x['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
known={x['id'] for x in m['parts']}
def mm(v):return [round(x/1000,8) for x in v]
def xyz(x,y,z):return (x,z,-y) # Blender -> glTF
D=(155,-46);PIN=(82,14)
def radial(x,r,a,c=(0,0)):return xyz(x,c[0]+r*cos(a),c[1]+r*sin(a))
def groups():
 g=[]
 def add(id,title):
  q=dict(id=id,title=title,instances=[]);g.append(q);return q['instances']
 def item(group,id,n,pos=(0,0,0),exp=(0,0,0),rot=(0,0,0)):
  assert pid(n) in known,n
  group.append(dict(id=id,partId=pid(n),position=mm(pos),rotation=list(rot),explode=mm(exp)))
 return g,add,item
def assembly(id,title,subtitle,g,extra=''):
 return dict(id=id,title=title,subtitle=subtitle,group='transmission',description=note+' '+extra,sources=[CASE,CPIC,DIFF,DPIC,PHOTO,PHOTO2,MAN],direction=[1.15,.85,1.45],groups=g)
BELL_BOLTS=[(-134,56),(-65,142),(48,148),(117,105),(151,59),(218,14),(237,-64),(182,-122),(89,-142),(-30,-150),(-122,-91)]
CASE_BOLTS=[(-119,52),(-57,117),(37,122),(112,82),(174,31),(232,-58),(175,-125),(86,-119),(-19,-128),(-107,-74)]
PAN=[(-392,-83),(-202,-88),(-155,-55),(-151,68),(-183,114),(-358,114),(-393,78)]
cx=sum(v[0] for v in PAN)/len(PAN);cy=sum(v[1] for v in PAN)/len(PAN)
pp=[(cx+(x-cx)*.93,cy+(y-cy)*.93) for x,y in PAN]
PAN_BOLTS=[]
for j,c in enumerate([4,2,3,2,3,2,2]):
 a=pp[j];b=pp[(j+1)%len(pp)]
 for k in range(c):PAN_BOLTS.append((a[0]+(b[0]-a[0])*k/c,a[1]+(b[1]-a[1])*k/c))
g,add,i=groups()
s=add('castings','Литой колокол, основной картер и задняя крышка')
for n,ex in [('bellhousing',(180,0,0)),('case-body',(0,0,0)),('case-rear-cover',(-220,0,0))]:i(s,n,n,exp=ex)
s=add('case-fasteners','Крепёж и установочные штифты корпуса')
for j,(y,z) in enumerate(BELL_BOLTS):i(s,f'engine-bolt-{j+1}','case-engine-bolt-long' if j in (0,4,8) else 'case-engine-bolt',xyz(-9,y,z),xyz(205,y*.16,z*.16),(0,0,pi/2))
for j,(y,z) in enumerate(CASE_BOLTS):i(s,f'joint-bolt-{j+1}','case-joint-bolt',xyz(-139,y,z),xyz(70,y*.34,z*.34),(0,0,-pi/2))
for j in range(9):
 a=pi/18+2*pi*j/9
 i(s,f'rear-bolt-{j+1}','case-rear-bolt',radial(-409,110,a),radial(-250,40,a),(0,0,pi/2))
i(s,'dowel-one','case-dowel',xyz(-145,-91,81),(60,55,30))
i(s,'dowel-two','case-dowel-large',xyz(-145,183,-110),(60,-60,-45))
s=add('case-external','Защита, перемычка, сапун, пробки и сальники')
i(s,'case-shield','case-shield',exp=(0,60,115))
i(s,'stiffener','case-stiffener',xyz(-37,-141,-67),(85,-50,105),(0,0,pi/2))
for j,y in enumerate([-105,-86]):i(s,f'shield-bolt-{j+1}','case-shield-bolt',xyz(-170,y,-26),(85,115,110))
i(s,'breather','case-breather',xyz(-270,22,125),(0,100,0))
i(s,'breather-hose','case-breather-hose',exp=(0,150,0))
i(s,'breather-clip','case-breather-clip',xyz(-270,22,145),(65,110,0))
i(s,'port-plug','case-port-plug',xyz(-300,18,117),(-80,90,0))
i(s,'port-seal','case-port-o-ring',xyz(-300,18,116),(-47,80,0))
i(s,'speedo-cover','case-speedo-cover',xyz(-207,150,31),(55,110,-60))
i(s,'speedo-seal','case-speedo-o-ring',xyz(-207,150,30),(65,90,-85))
for j,x in enumerate([-5,-296],1):i(s,f'axle-seal-{j}','case-axle-seal',xyz(x,*D),(110 if j==1 else -130,0,-70))
s=add('pan','Поддон ATF, прокладка, магнит и слив')
i(s,'pan','case-oil-pan',exp=(0,-160,0));i(s,'pan-gasket','case-pan-gasket',exp=(0,-80,0))
for j,(x,y) in enumerate(PAN_BOLTS):i(s,f'pan-bolt-{j+1:02d}','case-pan-bolt',xyz(x,y,-130),xyz(0,y*.22,-190),(0,0,pi))
i(s,'pan-magnet','case-pan-magnet',xyz(-275,35,-154),(40,-105,-60))
i(s,'drain-plug','case-drain-plug',xyz(-337,61,-161.6),(0,-205,-30),(0,0,pi))
i(s,'drain-gasket','case-drain-gasket',xyz(-337,61,-161),(45,-172,-35))
s=add('filler','Трубка заливки ATF, щуп и уплотнение')
i(s,'filler','case-filler-tube',exp=(60,0,115));i(s,'filler-seal','case-filler-o-ring',xyz(-185,-78,-63),(70,55,115));i(s,'dipstick','case-dipstick',exp=(60,155,115))
case=g
newa=[assembly('a244l_case','Картер и поддон АКПП A244L','Колокол · картер · крышка · поддон · щуп · крепёж',g,'Две полые литые части и задняя крышка. Посадки стартера, опор, трубок и болтов пока оценочные; фильтр и гидроблок будут отдельными узлами.')]
g,add,i=groups();s=add('carrier','Корпус дифференциала, ведомая шестерня и крепёж')
CENTER=-151
i(s,'carrier','diff-carrier',xyz(CENTER,*D),(120,0,0))
i(s,'ring-gear','diff-ring-gear',xyz(CENTER-36,*D),(-90,0,0))
for j in range(8):
 a=pi/8+2*pi*j/8
 i(s,f'gear-bolt-{j+1}','diff-ring-bolt',radial(CENTER-48,52,a,D),radial(-150,28,a),(0,0,pi/2))
for j in range(4):
 a=pi/8+pi/8+2*pi*j/4
 i(s,f'bolt-lock-{j+1}','diff-lock-plate',radial(CENTER-48,48,a,D),radial(-120,44,a),(a+pi/2,0,0))
s=add('bevel-gears','Полуосевые шестерни, сателлиты, ось и шайбы')
for j,side in enumerate([-1,1],1):
 i(s,f'side-gear-{j}','diff-side-gear',xyz(CENTER+side*17,*D),(side*65,32,0),(0,pi if side==1 else 0,0))
 i(s,f'side-thrust-{j}','diff-side-thrust',xyz(CENTER+side*25,*D),(side*90,32,0))
 i(s,f'spider-gear-{j}','diff-spider-gear',xyz(CENTER,D[0],D[1]+side*18),(0,side*65,0),(0,0,-side*pi/2))
 i(s,f'spider-thrust-{j}','diff-spider-thrust',xyz(CENTER,D[0],D[1]+side*27),(0,side*100,0),(0,0,pi/2))
i(s,'cross-shaft','diff-cross-shaft',xyz(CENTER,*D),(0,125,0),(0,0,pi/2))
i(s,'cross-retainer','diff-cross-retainer',xyz(CENTER+13,D[0],D[1]+30),(70,125,0))
def bearing(s,prefix,cx,c,side,n,base,r):
 rot=(0,pi if side==1 else 0,0)
 for key,dist in [('cup',70),('cone',40),('cage',56)]:
  i(s,prefix+'-'+key,base+'-'+key,xyz(cx,*c),(side*dist,0,0),rot)
 for j in range(n):
  a=2*pi*j/n;rpos=radial(cx,r,a,c)
  # Roller axis X, slight taper angle toward its bearing axis.
  i(s,prefix+f'-roller-{j+1:02d}',base+'-roller',rpos,radial(side*55,20,a),(a,0,side*.10))
s=add('diff-bearings','Два конических подшипника и подборочные шайбы')
for j,side in enumerate([-1,1],1):
 x=CENTER+side*55;bearing(s,f'diff-bearing-{j}',x,D,side,18,'diff-bearing',28)
 i(s,f'shim-{j}','diff-bearing-shim',xyz(x+side*12,*D),(side*95,0,0))
s=add('pinion','Ведущая шестерня главной передачи и подшипники')
X=CENTER-36;i(s,'pinion','diff-drive-pinion',xyz(X,*PIN),(0,75,100))
for j,side in enumerate([-1,1],1):
 x=X+side*39;bearing(s,f'pinion-bearing-{j}',x,PIN,side,15,'diff-pinion-bearing',22)
i(s,'pinion-spacer','diff-pinion-spacer',xyz(X-23,*PIN),(-95,70,105))
diff=g;newa.append(assembly('a244l_differential','Передний дифференциал и главная передача A244L','Раздельные шестерни · ось · ролики · обоймы',g,'В EPC для переднеприводной коробки часть наименований исторически содержит rear. Профиль зубьев, числа роликов и предварительный натяг условны.'))
a=P/'transmission_layouts.json';data=json.loads(a.read_text())
converter=next(x for x in data['assemblies'] if x['id']=='a244l_converter_interface')
# All three physical groups use their common interface coordinate system.
g=[]
for prefix,gs,shift in [('case',case,0),('converter',converter['groups'],300),('differential',diff,-300)]:
 for group in gs:
  q=copy.deepcopy(group);q['id']=prefix+'-'+q['id']
  for z in q['instances']:
   z['id']=prefix+'/'+z['id'];z['explode'][0]=round(z['explode'][0]+shift/1000,8)
  g.append(q)
newa.append(assembly('a244l_transaxle_partial','АКПП A244L: картер, гидротрансформатор и дифференциал','Общая разборная компоновка, без внутренних пакетов сцеплений',g,'Объединённая предварительная сборка. Планетарные ряды, пакет фрикционов, гидравлический блок и остальные механизмы ещё не включены. Не заводская CAD-модель.'))
data['assemblies']=[x for x in data['assemblies'] if x['id'] not in {q['id'] for q in newa}]+newa
a.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
for q in newa:
 l=[z for a in q['groups'] for z in a['instances']];print(q['id'],len(l),len({x['partId'] for x in l}))
print('NEW_MODELS',len(new))
