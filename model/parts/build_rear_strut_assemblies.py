"""EXZ10 rear coil-over damper parts and two placements on actual beam datum."""
from rear_beam_datum import *
from math import pi
A='https://xparts.kbsr.co.jp/chassis/EXZ10/rear-spring-shock-absorber-05-1997-9705-exz10'
AD='https://xparts.kbsr.co.jp/catalog/M/94b/94b52a914d169b517e73cee3663b0507.png'
AE='https://toyotaepc.com/toyota/raum/JP/rear-spring-shock-absorber?model_dir=146110'
KYB='https://www.kyb.co.jp/kybclub/repair/news/repair_14-11_EXZ10raum.pdf#page=1'
KYB2='https://www.autopartsprime.com/kyb/mp-341191'
src=[A,AD,AE,KYB,KYB2]
note='Оригинальная учебная реконструкция EXZ10 2WD по EPC и каталогу KYB. Задний амортизатор с нижней проушиной, встроенной чашкой пружины и верхним штоком. Типовое двухтрубное внутреннее устройство, форма и размеры деталей, число витков и шайб, положение кузова и посадки оценочные, не измерены. Не заводская CAD, не гидравлическая спецификация и не инструкция по снятию или сжатию пружин.'
D='48530-49085 (состав амортизатора, внутреннее устройство типовое)'
S='48750-10090 (состав верхней опоры)'
rows=[
('shell','Полый корпус заднего амортизатора с нижней проушиной и чашкой','Rear shock shell with integral lower eye and spring seat',D),
('lower-eye-bushing','Резинометаллическая втулка нижнего уха заднего амортизатора','Rear damper bonded lower eye bushing',D),
('working-tube','Полый рабочий цилиндр заднего амортизатора','Rear shock working cylinder',D),
('rod','Хромированный шток поршня заднего амортизатора','Rear shock piston rod',D),
('piston','Поршень с условными открытыми каналами','Rear shock piston',D),
('piston-band','Уплотнительная лента поршня','Rear shock piston seal band',D),
('piston-shim','Шайба клапана поршня','Rear shock piston valve shim',D),
('piston-nut','Гайка удержания поршня','Rear shock piston nut',D),
('base-valve','Корпус донного клапана','Rear shock base valve',D),
('base-shim','Клапанная шайба донного клапана','Rear shock base valve shim',D),
('base-retainer','Удерживающее кольцо донного клапана','Rear shock base valve retainer',D),
('rod-guide','Направляющая штока','Rear shock rod guide',D),
('rod-seal','Радиальное уплотнение штока','Rear shock rod oil seal',D),
('rod-retainer','Удерживающее кольцо направляющей штока','Rear shock rod guide retaining ring',D),
('coil-spring','Винтовая пружина задней подвески','Rear suspension coil spring','48231-46010'),
('lower-insulator','Нижняя резиновая прокладка пружины','Rear lower spring seat insulator',D),
('bumper-boot','Отбойник и пылезащитный чехол заднего амортизатора','Rear spring bumper and dust boot','48341-46010'),
('support-shell','Штампованная верхняя опора с чашкой пружины','Rear upper support stamped shell and spring seat',S),
('support-rubber','Резиновый упругий элемент верхней опоры','Rear upper support bonded isolator',S),
('upper-insulator','Верхняя резиновая прокладка пружины','Rear upper spring seat insulator',S),
('cushion-retainer','Чашечная шайба заднего амортизатора','Rear shock upper cushion retainer','90948-02082'),
('lower-bolt','Болт нижнего уха заднего амортизатора','Rear lower shock mounting bolt','90119-10849'),
('lower-nut','Гайка нижнего болта заднего амортизатора','Rear lower shock mounting nut','90179-10076'),
('mount-stud','Шпилька верхней опоры заднего амортизатора','Rear upper support mounting stud',S),
('mount-nut','Гайка верхней опоры заднего амортизатора','Rear upper support nut','90179-08122'),
('stem-nut','Гайка верхнего штока заднего амортизатора','Rear shock upper stem nut','94184-01000')]
def pid(n):return 'engine.suspension.rear_strut_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref in rows:
 asset='public/parts/raum-5efe/rear-strut-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; верхняя опора 07.1999+',oemReference=ref,dimensionsMm=None,origin='glTF metres Y up, local origin at lower shock eye; internal small parts local',sources=src,geometryCertainty=note))
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
visible=[]
def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0),vis=True):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
 if vis:visible.append(id)
g=group('damper','Полый корпус, проушина, рабочий цилиндр и шток')
put(g,'shell','shell',e=(0,-115,0));put(g,'eye-bushing','lower-eye-bushing',e=(90,-80,0),r=(0,0,-pi/2))
put(g,'working-tube','working-tube',e=(130,-20,0),vis=False);put(g,'rod','rod',e=(-75,65,0),vis=False)
v=group('internal','Типовой поршневой и донный клапаны, направляющая и уплотнения')
for n,y,ey,ex in [('piston',139,65,105),('piston-band',139,75,140),('piston-nut',127,30,105),('base-valve',41,-37,120),('base-retainer',34,-65,95),('rod-guide',229,135,105),('rod-seal',235,160,130),('rod-retainer',237,185,150)]:put(v,n,n,(0,y,0),(ex,ey,0),vis=False)
for j,y in enumerate((131,146,148),1):put(v,'piston-shim-'+str(j),'piston-shim',(0,y,0),(160,65+j*17,0),vis=False)
for j,y in enumerate((34.5,48),1):put(v,'base-shim-'+str(j),'base-shim',(0,y,0),(170,-45+j*17,0),vis=False)
sp=group('spring','Винтовая пружина, прокладки и отбойник с чехлом')
put(sp,'lower-insulator','lower-insulator',(0,130,0),(-100,-30,0))
put(sp,'spring','coil-spring',(0,135,0),(-140,40,0))
put(sp,'bumper-boot','bumper-boot',(0,249,0),(95,145,0))
put(sp,'upper-insulator','upper-insulator',(0,383,0),(-90,240,0))
top=group('support','Верхняя чашка, резиновая опора, шпильки, шайба и гайки')
put(top,'support-shell','support-shell',(0,388,0),(0,270,0))
put(top,'support-rubber','support-rubber',(0,393,0),(85,290,0),vis=False)
put(top,'cushion-retainer','cushion-retainer',(0,402,0),(0,318,0))
put(top,'stem-nut','stem-nut',(0,409,0),(0,355,0))
for j,x in enumerate((-42,42),1):
 put(top,'mount-stud-'+str(j),'mount-stud',(x,398,0),(x*.8,300,0))
 put(top,'mount-nut-'+str(j),'mount-nut',(x,410,0),(x,340,0))
lo=group('lower-fasteners','Болт и гайка нижней проушины')
put(lo,'lower-bolt','lower-bolt',(25,0,0),(135,-55,0),(0,0,-pi/2))
put(lo,'lower-nut','lower-nut',(-29,0,0),(-100,-55,0),(0,0,pi/2))
one=dict(id='rear_strut',title='Задний амортизатор и пружина Toyota Raum EXZ10',subtitle='Корпус · рабочий цилиндр · пружина · верхняя опора',group='suspension',description=note,direction=[1.2,.9,1.4],sources=src,groups=[g,v,sp,top,lo],initialVisible=visible)
gs=[];vis=[];sections=[]
for side,sg in [('lh',-1),('rh',1)]:
 off=SHOCK_BASE[side];sec=dict(id=side,title=('Левая' if side=='lh' else 'Правая')+' задняя стойка',sourceAssembly=one['id'],groupIds=[])
 for orig in one['groups']:
  q=dict(id=side+'__'+orig['id'],title=orig['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in orig['instances']:
   uid=side+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(a+b/1000,9) for a,b in zip(i['position'],off)],'sourceAssembly':one['id'],'sourceInstanceId':i['id'],'sectionExplode':[sg*.20,.1,0]})
   if i['id'] in visible:vis.append(uid)
  gs.append(q)
 sections.append(sec)
# Shared whole rear beam for mount-context; same physical axle in common car.
beam=dict(id='beam-context',title='Существующая задняя балка',instances=[dict(id='axle',partId='engine.suspension.rear_beam_axle',position=[0,0,0],rotation=[0,0,0],explode=[0,-.15,0],sectionExplode=[0,-.15,0],sourceAssembly='rear_axle_beam',sourceInstanceId='axle')])
gs.append(beam);vis.append('axle');sections.append(dict(id='beam',title='Задняя балка',sourceAssembly='rear_axle_beam',groupIds=[beam['id']]))
pair=dict(id='rear_struts',title='Обе задние стойки и балка Toyota Raum EXZ10',subtitle='Две стойки · общая задняя балка',group='suspension',description=note+' Нижние проушины совмещены с существующей балкой в учебном датуме. Фактические верхние точки кузова ещё не измерены.',direction=[1.15,.8,1.5],sources=src,groups=gs,initialVisible=vis,sections=sections)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='rearstruts';v['groups']=[g for g in v['groups'] if not g['id'].startswith(prefix+'-')];v['sections']=[s for s in v['sections'] if not s['id'].startswith(prefix+'-')];v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith(prefix+'/')];v['physicalAliases']={k:q for k,q in v['physicalAliases'].items() if not k.startswith(prefix+'/')}
for s in sections[:2]:v['sections'].append({**s,'id':prefix+'-'+s['id'],'groupIds':[prefix+'-'+q for q in s['groupIds']],'sharedInstanceIds':['rear_axle_beam/axle']})
for g in gs:
 if g is beam:continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'position':[round(a+b/1000,9) for a,b in zip(i['position'],REAR_ORIGIN)],'sectionExplode':[(-.28 if i['id'].startswith('lh/') else .28),.18,0]})
  if i['id'] in vis:v['initialVisible'].append(uid)
 v['groups'].append(q)
v['physicalAliases'][prefix+'/axle']='rear_axle_beam/axle'
v['sources']=list(dict.fromkeys(v['sources']+src));v['description']=v['description'].replace('задние амортизаторы, ступицы и тормоза','задние ступицы и тормоза')
warn='Добавлены обе задние стойки с пружинами и верхними опорами; точки кузова оценочные.'
if warn not in v['description']:v['description']+=' '+warn
vd['assemblies']=[a for a in vd['assemblies'] if a['id'] not in (one['id'],pair['id'])]+[one,pair];vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (one,pair,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len(set(i['partId'] for i in ii)),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
