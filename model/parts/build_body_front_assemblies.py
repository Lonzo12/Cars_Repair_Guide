"""Register EXZ10 front structure, canonical reused front steering support."""
from pathlib import Path
import json,math,copy
P=Path(__file__).resolve().parent
A='https://xparts.kbsr.co.jp/chassis/EXZ10/front-fender-apron-dash-panel-05-1997-9705'
AD='https://xparts.kbsr.co.jp/catalog/M/e86/e86db66e5553998b854ed763d9197a38.png'
F='https://xparts.kbsr.co.jp/chassis/EXZ10/floor-side-member-05-1997-9705-exz10'
FD='https://xparts.kbsr.co.jp/catalog/M/b1c/b1c0612bb98c83eb5cdfb545fb0c4ab1.png'
T='https://www.toyota-global.com/company/history_of_toyota/75years/vehicle_lineage/car/id60012598/index.html'
src=[A,AD,F,FD,T]
cert='Оригинальная учебная реконструкция передней несущей части кузова GF-EXZ10 2000 2WD по EPC и существующей визуальной компоновке. Сечения и изгибы штамповок, посадки, толщины, сварные соединения и зазоры оценочные; точный кузовной обмер и VIN неизвестны. Стаканы согласованы с текущими визуальными верхними опорами стоек, радиаторная рамка с текущим радиатором. Щит моторного отсека и жабо будут отдельно. Не заводская CAD, не данные о прочности или инструкции ремонта.'
rows=[]
def row(n,ru,en,oem,g):rows.append((n,ru,en,oem,g))
for side,ru,en,k in [('lh','левая','LH',0),('rh','правая','RH',1)]:
 caps=ru.capitalize()
 row('rail-'+side,caps+' основная открытая штампованная часть переднего лонжерона','Front side member main channel '+en,['57112-16151','57111-16131'][k],'rails')
 row('rail-outer-'+side,caps+' наружная замыкающая пластина переднего лонжерона','Front side member outer plate '+en,['57116-16080','57115-16080'][k],'rails')
 row('rail-extension-'+side,caps+' передняя удлинительная секция лонжерона','Front side member extension '+en,['57114-16060','57113-16060'][k],'rails')
 row('bumper-mount-'+side,caps+' усилительная концевая панель крепления переднего бампера','Front bumper mounting reinforcement '+en,['57118-16060','57117-16060'][k],'rails')
 row('front-member-gusset-'+side,caps+' косынка переднего лонжерона','Front side member gusset '+en,['57219-16031','57218-16031'][k],'rails')
 row('rail-support-bracket-'+side,caps+' задняя опорная площадка лонжерона','Front side member support bracket '+en,[None,'57249-10040'][k],'rails')
 row('radiator-lower-bracket-'+side,caps+' нижняя опора радиатора на кузове','Radiator lower mounting bracket '+en,'53229-16040 (профиль условный)','radiator')
 row('front-cross-reinf-'+side,caps+' нижняя усиливающая деталь передней поперечины','Front crossmember lower reinforcement '+en,['57166-16010','57165-16020'][k],'radiator')
 row('radiator-side-'+side,caps+' боковая штампованная стойка радиаторной рамки','Radiator support side '+en,['53203-46010','53202-46010'][k],'radiator')
 row('radiator-side-extension-'+side,caps+' передняя надставка брызговика у радиаторной рамки','Front fender apron extension '+en,['53714-46010','53713-46010'][k],'radiator')
 row('apron-main-'+side,caps+' внутренняя панель моторного отсека со стаканом передней стойки','Front fender apron with integral strut tower '+en,['53702-46010','53701-46010'][k],'aprons')
 row('apron-front-'+side,caps+' передняя штампованная часть брызговика','Front fender apron front '+en,['53708-46010','53707-46010'][k],'aprons')
row('front-cross-member','Передняя нижняя кузовная поперечина с открытым профилем','Front cross member sub-assembly','57104-16071','radiator')
row('radiator-upper-support','Верхняя кузовная поперечина радиаторной рамки','Radiator upper support','53205-46010','radiator')
row('hood-lock-support','Вертикальная штампованная опора замка капота','Hood lock support','53208-46011','radiator')
row('hood-lock-mount','Верхняя монтажная пластина опоры замка капота','Hood lock mounting plate (illustrative subcomponent)',None,'radiator')
row('battery-body-support','Кузовная штампованная опора площадки аккумулятора','Battery LH body support','53704-16020','brackets')
row('engine-body-mount-rh','Кузовной кронштейн правой опоры двигателя','RH body engine mounting bracket','57265-16030','brackets')
row('small-bolt-washer','Болт с шайбой крепления панели (условный профиль)','Body panel bolt with washer','91651-B0814','hardware')
row('small-plug-26','Заглушка технологического отверстия брызговика','Front apron service hole plug (estimated size)',None,'hardware')
row('hood-lock-plug-20','Заглушка отверстия радиаторной опоры','Radiator support hole plug','90333-20001','hardware')
def pid(n):return 'body.structure.front_'+n.replace('-','_')
positions=json.loads((P/'body_front_positions.json').read_text());assert set(positions)=={n for n,*_ in rows},(set(positions)-{n for n,*_ in rows},{n for n,*_ in rows}-set(positions))
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-front-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, natural local centre; shared vehicle assembly datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[x for x in reg['parts'] if not x['id'].startswith('body.structure.front_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'rails':'Передние лонжероны и их усилители','radiator':'Радиаторная рамка и передняя поперечина','aprons':'Внутренние брызговики и стаканы стоек','brackets':'Кузовные опоры аккумулятора и двигателя','hardware':'Крепёж и заглушки панелей'}
groups={n:dict(id=n,title=t,instances=[]) for n,t in titles.items()};visible=[]
def put(g,id,part,pos,rot=(0,0,0),ex=(0,.15,0),vis=True):
 groups[g]['instances'].append(dict(id=id,partId=part,position=[round(x,8) for x in pos],rotation=list(rot),explode=list(ex)))
 if vis:visible.append(id)
def putpart(g,n):
 p=positions[n];sg=-1 if p[0]<-.10345 else 1
 if g=='rails':ex=(sg*.20,-.15,.12 if 'extension' in n or 'bumper' in n else -.04 if 'outer' in n else 0)
 elif g=='radiator':ex=(sg*.10,.19,.25 if 'side' in n else .20)
 elif g=='aprons':ex=(sg*.34,.23,.18 if 'front' in n else -.08)
 elif g=='brackets':ex=(sg*.14,.32,0)
 else:ex=(0,.22,.14)
 put(g,n,pid(n),p,ex=ex)
for n,ru,en,oem,g in rows:
 if g!='hardware':putpart(g,n)
# Header hardware, approximate quantities only; use actual modeled bores.
for side,sg,x in [('lh',-1,-451),('rh',1,437)]:
 for j,y in enumerate((230,320),1):
  z=(454+8*(y-190)/165)+5
  put('hardware','extension-bolt-'+side+'-'+str(j),pid('small-bolt-washer'),(x/1000,y/1000,z/1000),(math.pi/2,0,0),ex=(0,0,.18))
 # one optional plug at the apron rear opening (not used to cover every hole).
 z=-520;d=abs(z+190);lo=250-105*min(1,d/420)**2;hi=420+10*math.cos((z+190)/430*math.pi/2)
 def xx_at(zz):
  xx=-690-120*math.exp(-((zz+190)/215)**4) if sg<0 else 620+88*math.exp(-((zz+190)/330)**4)
  return xx+sg*16*.55+sg*5*math.sin(math.pi*.55)*sum(math.exp(-((zz-k)/22)**4) for k in (-515,-365,-75,95))
 xx=xx_at(z);theta=math.atan((xx_at(z+1)-xx_at(z-1))/2)
 put('hardware','apron-plug-'+side,pid('small-plug-26'),((xx+sg*5.5)/1000,(lo+(hi-lo)*.55)/1000,z/1000),(0,theta,-sg*math.pi/2),ex=(sg*.16,0,0),vis=False)
put('hardware','radiator-support-plug',pid('hood-lock-plug-20'),(0,.090,.4887),(math.pi/2,0,0),ex=(0,0,.18),vis=False)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(q for q in vd['assemblies'] if q['id']=='vehicle_systems')
old={i['id']:i for g in car['groups'] for i in g['instances']}
# Existing steering support and braces reused, with canonical aliases in combined car.
ctx=dict(id='existing-support',title='Существующая нижняя опора рулевой рейки и распорки',instances=[])
for k,i in old.items():
 if not k.startswith('front_steering_support/'):continue
 q={j:copy.deepcopy(v) for j,v in i.items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.split('/',1)[1];ctx['instances'].append(q)
ctx_ids=[i['id'] for i in ctx['instances']]
a=dict(id='body_front_structure',title='Передний каркас моторного отсека Toyota Raum EXZ10',subtitle='Лонжероны · радиаторная рамка · брызговики · стаканы · крепёж',group='structure',description=cert,sources=src,direction=[1.2,.95,1.65],groups=[*groups.values(),ctx],initialVisible=[*visible,*ctx_ids])
# Radiator-frame standalone closer view, same part IDs and transforms.
rgs=[copy.deepcopy(groups['radiator'])];rgs.append(dict(id='fasteners',title='Крепёж и заглушка рамки',instances=copy.deepcopy([i for i in groups['hardware']['instances'] if i['id'].startswith('extension-bolt') or i['id']=='radiator-support-plug'])))
r=dict(id='body_front_radiator_frame',title='Рамка радиатора и опора замка капота Toyota Raum',subtitle='Передняя поперечина · боковые стойки · нижние и верхняя опоры',group='structure',description=cert,sources=src,direction=[1.2,.8,1.6],groups=rgs,initialVisible=[i['id'] for g in rgs for i in g['instances'] if i['id'] in visible])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in (a['id'],r['id'])]+[a,r];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-front'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=['front_steering_support/'+x.removeprefix('existing-') for x in ctx_ids]);car['sections'].append(sec)
for g in groups.values():
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.18,.24]})
  if i['id'] in visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for x in ctx_ids:car['physicalAliases'][prefix+'/'+x]='front_steering_support/'+x.removeprefix('existing-')
car['sources']=list(dict.fromkeys(car['sources']+src))
warn=' Передний каркас включает ориентировочные лонжероны, радиаторную рамку и внутренние брызговики со стаканами; щит передка и внешний кузов ещё не реконструированы.'
if warn not in car['description']:car['description']+=warn
car['title']='Общая 3D-компоновка Toyota Raum (пол и передний каркас)'
if 'передний каркас' not in car['subtitle']:car['subtitle']+=' · передний каркас'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a0 in (a,r,car):
 ii=[i for g in a0['groups'] for i in g['instances']];print(a0['id'],len(ii),len({i['partId'] for i in ii}),len(a0['initialVisible']),len(a0.get('sections',[])),len(a0.get('physicalAliases',{})))
