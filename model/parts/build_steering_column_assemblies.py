"""Original EXZ10 RHD column and wheel models. Legacy vehicle source coordinates."""
from pathlib import Path
from math import sin,cos,pi,sqrt,atan2,asin
import json,copy
P=Path(__file__).resolve().parent
E='https://xparts.kbsr.co.jp/chassis/EXZ10/steering-column-shaft-07-1999-9907'
D='https://xparts.kbsr.co.jp/catalog/M/76e/76e1a3cae13447ad931234daa41b1464.png'
W='https://xparts.kbsr.co.jp/chassis/EXZ10/steering-wheel-08-1998-3-spoke-9808'
WD='https://xparts.kbsr.co.jp/catalog/M/79b/79b0ecacf18931ba315fc9cbd35ee72d.png'
M='https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf'
src=[E,D,W,WD,M+'#page=111',M+'#page=112',M+'#page=113']
cert='Оригинальная учебная реконструкция колонки и трёхспицевого рулевого колеса праворульной Toyota Raum EXZ10 (вариант после 07.1999 / 08.1998). Размеры, шлицы, углы карданов, опоры, профили и отделка оценочные. Точный вариант руля и комплектация SRS неизвестны; центральная накладка показана только как инертная наружная форма. Не заводская CAD и не инструкция ремонта или проверки работоспособности.'
rows=[
('main-shaft','Ступенчатый главный рулевой вал со шлицами','Steering column main shaft','45210-44010'),
('column-tube','Полая труба рулевой колонки с опорами','Steering column tube','45205-44060'),
('lower-bush','Нижняя втулка главного рулевого вала','Main shaft lower bush','45273-12020'),
('upper-bush','Верхняя направляющая втулка вала','Upper main shaft bush',None),
('tube-spring','Пружина трубы рулевой колонки','Column tube spring','90949-03027'),
('shaft-ring-upper','Верхнее разрезное стопорное кольцо вала','Upper main shaft snap ring','90520-17042'),
('shaft-ring-lower','Нижнее разрезное стопорное кольцо вала','Lower main shaft snap ring','90520-17269'),
('tilt-support','Штампованная опора наклона рулевой колонки','Tilt steering support','45277-12010'),
('column-upper-bracket','Верхний кронштейн колонки','Column upper bracket','45280-44020'),
('dash-upper-support','Кронштейн подвеса рулевой колонки','Column upper support bracket','45878-12220'),
('energy-plate','Энергопоглощающая планка рулевой колонки','Steering column energy absorbing plate','45257-12070'),
('energy-guide','Направляющая энергопоглощающей планки','Steering energy absorbing plate guide','45246-12110'),
('breakaway-capsule','Срывная крепёжная капсула','Column breakaway capsule','45879-12050'),
('tilt-reinforcement','Усилительная пластина опоры регулировки','Tilt steering support reinforcement','45821-12010'),
('tilt-collar','Дистанционная втулка оси наклона','Tilt support collar','45813-12010'),
('tilt-washer','Шайба оси рулевой колонки','Tilt support washer','94613-10601'),
('tilt-pivot-bolt','Болт фиксатора наклона','Tilt lever lock bolt','45831-12020'),
('tilt-pivot-nut','Регулировочная гайка наклона','Tilt adjusting nut','45833-12010'),
('tilt-lever-bolt','Крепёж оси рычага наклона','Tilt lever bolt','45832-12010'),
('support-bolt','Болт крепления верхней опоры','Steering column support bolt','90119-10478'),
('lock-bolt','Крепёж наружной опоры замка колонки','Steering lock mount bolt','45897-12020'),
('cover-screw','Винт декоративного кожуха','Steering column cover screw','93313-14012'),
('tilt-lever','Рычаг регулировки наклона с рукояткой','Steering tilt lever','45826-44020'),
('tilt-sublever','Внутренний рычаг регулировки наклона','Steering tilt sub lever','45827-12030'),
('column-upper-clamp','Разрезной верхний хомут колонки','Steering column upper clamp','45271-16020'),
('floor-cover-one','Стальная накладка прохода рулевой колонки №1','Steering column hole cover No.1','45025-16130'),
('floor-cover-two','Эластичный чехол прохода колонки №2','Steering column hole cover No.2','45026-16060'),
('lock-mount','Наружная опора корпуса замка колонки (условно)','Inert column lock mount',None),
('upper-cover','Верхняя половина декоративного кожуха','Column upper cover','45286-46010-B0'),
('lower-cover','Нижняя половина декоративного кожуха','Column lower cover','45024-46020-B0'),
('pinion-yoke','Нижняя вилочная муфта на шлицах рейки','Steering lower pinion yoke','45209-16051 (состав)'),
('intermediate-yoke','Карданная вилка промежуточного вала','Intermediate steering shaft yoke','45260-46010 (состав)'),
('sliding-yoke','Верхняя шлицевая вилка рулевой колонки','Steering sliding yoke','45209-16051 (состав)'),
('u-joint-cross','Крестовина рулевого кардана','Steering universal joint cross','45260-46010 (состав)'),
('u-joint-bearing-cap','Стакан подшипника крестовины','Universal joint bearing cap','45260-46010 (состав)'),
('u-joint-cap-ring','Кольцо крепления стакана крестовины','Universal joint cup retaining ring','45260-46010 (состав)'),
('yoke-bolt','Болт стяжки шлицевой вилки','Steering yoke pinch bolt','90119-08560 / 90080-11555'),
('yoke-nut','Гайка вилки рулевого кардана','Yoke pinch bolt nut',None),
('intermediate-shaft','Внутренний шлицевой промежуточный вал','Intermediate telescoping steering shaft','45260-46010 (состав)'),
('intermediate-sleeve','Наружная телескопическая муфта','Intermediate steering shaft sleeve','45260-46010 (состав)'),
('sleeve-dust-seal','Пылезащитное кольцо телескопической муфты','Intermediate shaft dust collar',None),
('wheel-frame','Трёхспицевый руль с ободом, спицами и ступицей','Three-spoke steering wheel assembly','45100-16510-B3 / 45100-16580-B3'),
('wheel-pad','Центральная мягкая накладка / кнопка сигнала (внешняя форма)','Inert steering wheel centre pad','45130-14360-B3 / 45130-14360-C0 / 45130-46020-B1'),
('wheel-nut','Гайка крепления рулевого колеса','Steering wheel set nut','90179-12071'),
('wheel-pad-screw','Винт крепления центральной накладки','Steering wheel pad screw','90148-60007 / 90148-60031'),
('wheel-contact-ring','Кольцевой контактный интерфейс сигнала (условно)','Inert horn contact ring',None),
]
def pid(n):
 return {'shared-support-nut':'engine.charging.mount_nut','shared-floor-bolt':'engine.brakes.lines_tube_support_bolt'}.get(n,'engine.steering.column_'+n.replace('-','_'))
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem in rows:
 asset='public/parts/raum-5efe/steering-column-'+n+'.glb';assert (P.parent.parent/asset).is_file(),asset
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD RHD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, native hardware axis Y',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('engine.steering.column_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,pos=(0,0,0),rot=(0,0,0),exp=(0,80,0),visible=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(pos),rotation=[round(x,9) for x in rot],explode=mm(exp),_visible=visible))
def add(a,b,k=1):return tuple(x+k*y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):
 l=sqrt(dot(a,a));return tuple(x/l for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def R(v,rot):
 x,y,z=rot;a,b,c=v
 a,b=cos(z)*a-sin(z)*b,sin(z)*a+cos(z)*b
 a,c=cos(y)*a+sin(y)*c,-sin(y)*a+cos(y)*c
 b,c=cos(x)*b-sin(x)*c,sin(x)*b+cos(x)*c
 return (a,b,c)
def euler(X,Y,Z):
 # Three.js XYZ convention, matrix columns X,Y,Z.
 y=asin(max(-1,min(1,Z[0])))
 if abs(Z[0])<.9999999:x=atan2(-Z[1],Z[2]);z=atan2(-Y[0],X[0])
 else:x=atan2(Y[2],Y[1]);z=0.
 return (x,y,z)
def axes(axis,xpreferred=(1,0,0)):
 y=norm(axis);x=norm(add(xpreferred,y,-dot(xpreferred,y)));z=norm(cross(x,y))
 return (x,y,z)
def axisrot(axis,xpreferred=(1,0,0)):return euler(*axes(axis,xpreferred))
def mulrot(a,b):
 return euler(R(R((1,0,0),b),a),R(R((0,1,0),b),a),R(R((0,0,1),b),a))
def assembly(id,title,sub,groups,direction=[1.2,.7,1.6]):
 vis=[i['id'] for g in groups for i in g['instances'] if i.pop('_visible')]
 return dict(id=id,title=title,subtitle=sub,group='steering',description=cert,sources=src,direction=direction,groups=groups,initialVisible=vis)
# Local main-column arrangement along +Y; lower end at 0, wheel toward driver.
b=group('shaft','Главный вал, полая труба, втулки и кольца')
for n,y,vis,exp in [('main-shaft',0,False,(0,100,60)),('column-tube',0,True,(0,-90,0)),('lower-bush',9,False,(70,-55,0)),('upper-bush',349,False,(75,80,0)),('tube-spring',30.5,False,(-75,-100,0)),('shaft-ring-lower',-3,False,(-85,-70,0)),('shaft-ring-upper',367.5,False,(-85,105,0))]:put(b,n,n,(0,y,0),exp=exp,visible=vis)
m=group('tilt','Опоры рулевой колонки и механизм наклона')
put(m,'tilt-support','tilt-support',(0,194,0),exp=(0,50,120))
put(m,'upper-bracket','column-upper-bracket',(0,260.5,0),exp=(0,80,145))
put(m,'dash-support','dash-upper-support',(0,272,-50),exp=(0,130,-100))
put(m,'energy-plate','energy-plate',(0,235,-41),exp=(0,120,-65))
put(m,'energy-guide','energy-guide',(0,240,-41),exp=(65,65,-90))
put(m,'tilt-reinforce','tilt-reinforcement',(0,194,-34),exp=(0,70,-80))
for j,x in enumerate((-60,60),1):
 put(m,'capsule-'+str(j),'breakaway-capsule',(x,252,-57),exp=(x*1.3,65,-80))
 put(m,'support-bolt-'+str(j),'support-bolt',(x,252,-62),(-pi/2,0,0),(x*1.6,90,-120))
 put(m,'support-nut-'+str(j),'shared-support-nut',(x,252,-42),(-pi/2,0,0),(x*1.6,100,-140))
for j,x in enumerate((-32,32),1):
 put(m,'upper-bolt-'+str(j),'support-bolt',(x,252.5,-34),(-pi/2,0,0),(x*2,50,-70))
 put(m,'upper-nut-'+str(j),'shared-support-nut',(x,252.5,-22.5),(-pi/2,0,0),(x*2,70,-90))
for j,x in enumerate((-32.5,32.5),1):
 put(m,'collar-'+str(j),'tilt-collar',(x,194,30),(0,0,-pi/2),(x*2,35,0))
 put(m,'washer-'+str(j),'tilt-washer',((56.5 if x>0 else -43.5),194,30),(0,0,-pi/2),(x*2.5,35,0))
put(m,'pivot-bolt','tilt-pivot-bolt',(59.1,194,30),(0,0,-pi/2),(130,25,0))
put(m,'pivot-nut','tilt-pivot-nut',(-48.5,194,30),(0,0,-pi/2),(-130,25,0))
put(m,'tilt-sublever','tilt-sublever',(53,178,30),(0,0,0),(90,-40,30))
put(m,'tilt-lever','tilt-lever',(73,194,30),(0,0,0),(140,-35,0))
put(m,'tilt-lever-bolt','tilt-lever-bolt',(83,194,30),(0,0,-pi/2),(160,-20,20))
put(m,'upper-clamp','column-upper-clamp',(0,289,0),exp=(0,100,-75))
put(m,'upper-clamp-bolt','yoke-bolt',(15,289,-36),(0,0,-pi/2),(100,100,-85))
put(m,'lock-mount','lock-mount',(0,333,0),exp=(90,100,45),visible=False)
for j,y in enumerate((324,342),1):put(m,'lock-bolt-'+str(j),'lock-bolt',(34,y,-21),(-pi/2,0,0),(115,100,-55),False)
c=group('covers','Раздельные половины кожуха рулевой колонки')
put(c,'upper-cover','upper-cover',(0,300,0),exp=(0,90,-115))
put(c,'lower-cover','lower-cover',(0,300,0),exp=(0,-80,115))
for j,(x,y,z) in enumerate([(-36,320,39.5),(36,320,39.5),(-36,380,38.5),(36,380,38.5)],1):put(c,'cover-screw-'+str(j),'cover-screw',(x,y,z),(pi/2,0,0),(x*2,30,85))
w=group('wheel','Рулевое колесо, центральная накладка и крепление')
put(w,'wheel-frame','wheel-frame',(0,416,0),(0,pi,0),exp=(0,90,0))
put(w,'wheel-contact','wheel-contact-ring',(0,397,0),exp=(0,-55,0),visible=False)
put(w,'wheel-nut','wheel-nut',(0,437,0),exp=(0,135,0),visible=False)
put(w,'wheel-pad','wheel-pad',(0,430,0),(0,pi,0),exp=(0,190,0))
for j,x in enumerate((-47,47),1):put(w,'pad-screw-'+str(j),'wheel-pad-screw',(x,432,0),exp=(x*1.4,120,35),visible=False)
# Individual close-up assemblies, same physical part IDs.
upper_groups=copy.deepcopy([b,m,c]);upper=assembly('steering_column_upper','Рулевая колонка Toyota Raum — верхний узел','Главный вал · втулки · опоры наклона · кожухи',upper_groups)
ww=copy.deepcopy(w)
for i in ww['instances']:i['position']=[round(x-y,9) for x,y in zip(i['position'],(0,.416,0))]
wheel=assembly('steering_wheel','Рулевое колесо Toyota Raum — трёхспицевый вариант','Обод · центральная накладка · ступица · крепёж',[ww],direction=[0,.9,1.55])
# Common vehicle datum. First U-joint at pinion, upper one at lower column.
L=(140,116,-418);U=(430,390,-760);WHEEL=(430,730,-1060)
d=norm(add(U,L,-1));a=norm(add(WHEEL,U,-1));dist=sqrt(dot(add(U,L,-1),add(U,L,-1)));mainrot=axisrot(a);mainorigin=add(U,a,50)
transformed=[]
for g0 in (b,m,c,w):
 q=group(g0['id'],g0['title'])
 for i in g0['instances']:
  q['instances'].append({**i,'position':mm(add(mainorigin,R(tuple(x*1000 for x in i['position']),mainrot))),'rotation':[round(x,9) for x in mulrot(mainrot,i['rotation'])],'explode':mm(R(tuple(x*1000 for x in i['explode']),mainrot))})
 transformed.append(q)
joints=group('intermediate','Телескопический промежуточный вал и два кардана')
def make_joint(g,p,n1,n2,ax1,ax2,pref):
 # cross axis X common perpendicular, second trunnion perpendicular to shaft 2.
 x1=norm(cross(ax1,ax2));x2=norm(cross(ax2,x1));z=tuple(-v for v in x2);cy=norm(cross(z,x1));cr=euler(x1,cy,z);r1=axisrot(ax1,x1);r2=axisrot(ax2,x2)
 for j,n,r,outer in [(1,n1,r1,14.8 if n1=='pinion-yoke' else 14.2),(2,n2,r2,15.0 if n2=='sliding-yoke' else 14.2)]:
  put(g,pref+'-fork-'+str(j),n,p,r,(40*j,55,30*j))
  pivot=add(p,R((outer+4.5,-33,-12.5),r))
  put(g,pref+'-pinch-bolt-'+str(j),'yoke-bolt',pivot,mulrot(r,(-pi/2,0,0)),(60*j,80,30))
  put(g,pref+'-pinch-nut-'+str(j),'yoke-nut',add(p,R((outer+4.5,-33,14.5),r)),mulrot(r,(-pi/2,0,0)),(60*j,100,-45))
 put(g,pref+'-cross','u-joint-cross',p,cr,(0,80,80),False)
 for j,v in enumerate([x1,tuple(-x for x in x1),x2,tuple(-x for x in x2)],1):
  put(g,pref+'-cup-'+str(j),'u-joint-bearing-cap',add(p,v,17),axisrot(v),(v[0]*90,70,v[2]*90),True)
  put(g,pref+'-ring-'+str(j),'u-joint-cap-ring',add(p,v,22.8),axisrot(v),(v[0]*120,90,v[2]*120),True)
make_joint(joints,L,'pinion-yoke','intermediate-yoke',(0,1,0),tuple(-x for x in d),'lower')
make_joint(joints,U,'intermediate-yoke','sliding-yoke',d,tuple(-x for x in a),'upper')
rt=axisrot(d)
put(joints,'intermediate-inner','intermediate-shaft',add(L,d,22),rt,(0,80,65))
put(joints,'intermediate-outer','intermediate-sleeve',add(L,d,dist-46-245),rt,(0,115,-70))
put(joints,'intermediate-dust-seal','sleeve-dust-seal',add(L,d,dist-46-245-3.5),rt,(80,80,70))
f=group('floor','Две накладки прохода вала через щит кузова')
floor=add(L,d,dist*.83)
put(f,'floor-cover-one','floor-cover-one',floor,rt,(0,-85,0))
put(f,'floor-cover-two','floor-cover-two',add(floor,d,18),rt,(0,85,0))
for j,(x,z) in enumerate([(26,0),(-26,0),(0,26),(0,-26)],1):put(f,'floor-bolt-'+str(j),'shared-floor-bolt',add(floor,R((x,5,z),rt)),rt,(x*2,90,z*2))
full=assembly('steering_column','Рулевая колонка и рулевое колесо Toyota Raum EXZ10','Карданные шарниры · промежуточный вал · колонка · опоры наклона · руль',[joints,f,*transformed],direction=[1.2,.85,-1.45])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in (full['id'],upper['id'],wheel['id'])]+[full,upper,wheel];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems');prefix='steering-column'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=full['title'],sourceAssembly=full['id'],groupIds=[]);car['sections'].append(sec)
for g in full['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':full['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.15,-.16]})
  if i['id'] in full['initialVisible']:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
warn=' Рулевая колонка, карданные валы и трёхспицевый руль привязаны к визуальной рулевой рейке и праворульным педалям; кузовные опоры условны.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a0 in (full,upper,wheel,car):
 ii=[i for g in a0['groups'] for i in g['instances']];print(a0['id'],len(ii),len({i['partId'] for i in ii}),len(a0['initialVisible']),len(a0.get('sections',[])),len(a0.get('physicalAliases',{})))
