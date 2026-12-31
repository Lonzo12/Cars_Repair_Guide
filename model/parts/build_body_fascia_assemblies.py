"""Register original EXZ10 facelift front bumper, grille and attachments."""
import json,math,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-bumper-bumper-stay-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/899/8990a4158754d8e4f406097499c9d75f.png','https://xparts.kbsr.co.jp/chassis/EXZ10/radiator-grille-07-1999-9907','https://xparts.kbsr.co.jp/chassis/EXZ10/emblem-name-plate-exterior-interior-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/b4c/b4c0f0fd4e2406e33d46d2974b0c4810.png','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/','https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html']
cert='Оригинальная учебная реконструкция передней части EXZ10 после рестайлинга. Геометрия, крепления и размеры оценочные; не заводская CAD, не расчёт удара, не инструкция по установке. Точную модификацию, окраску и опции проверять по номеру кузова.'
rows=[
 ('upper-cover','Верхняя тёмная накладка переднего бампера','Upper front bumper cover','52119-46050 / семейство 52119','covers'),
 ('lower-cover','Нижняя окрашенная облицовка переднего бампера','Lower front bumper cover','52129-46030 / семейство 52129','covers'),
 ('valance','Окрашенная рамка передней панели и решётки','Front grille center valance','53101-46902','grille'),
 ('grille','Решётка радиатора с открытыми жалюзи','Radiator grille insert','53111-46030 / 53111-46040','grille'),
 ('grille-emblem','Эмблема решётки Toyota Raum (условный визуальный знак)','Front grille emblem','75311-46020 / 75311-46030','grille'),
 ('grille-protector-upper','Верхний защитный профиль решётки','Radiator grille protector','53119-46010','grille'),
 ('grille-protector-lower','Нижний защитный профиль решётки','Radiator grille protector No.2','53149-46010','grille'),
 ('grille-cushion','Резиновая опора рамки решётки','Radiator grille cushion','53119-12110','grille-hardware'),
 ('reinforcement','Усилитель переднего бампера с открытым профилем','Front bumper reinforcement','52021-46010','reinforcement'),
 ('arm-lh','Левый монтажный кронштейн усилителя','Front bumper arm LH','52012-46010','reinforcement'),
 ('arm-rh','Правый монтажный кронштейн усилителя','Front bumper arm RH','52011-46010','reinforcement'),
 ('side-support-lh','Левый боковой фиксатор переднего бампера','Front bumper side support LH','52116-46020','reinforcement'),
 ('side-support-rh','Правый боковой фиксатор переднего бампера','Front bumper side support RH','52115-46020','reinforcement'),
 ('stay-lh','Левый нижний кронштейн переднего бампера','Front bumper lower stay LH','52148E (каталожная позиция)','reinforcement'),
 ('stay-rh','Правый нижний кронштейн переднего бампера','Front bumper lower stay RH','52147-16080','reinforcement'),
 ('licence-bracket','Кронштейн переднего номерного знака без номера','Front licence plate bracket','90179-06127 / условный состав крепления','covers'),
 ('arm-bolt','Болт крепления рычага усилителя к лонжерону','Front bumper arm mounting bolt','90105-08274','bumper-hardware'),
 ('beam-bolt','Болт усилителя переднего бампера','Front reinforcement fastener','90105-08120','bumper-hardware'),
 ('stay-bolt','Болт нижнего кронштейна бампера','Front bumper stay bolt','91635-40618','bumper-hardware'),
 ('licence-screw','Винт крепления рамки переднего номера','Licence bracket screw','90159-60431 (условный аналог)','bumper-hardware'),
 ('grille-screw','Винт крепления решётки радиатора','Radiator grille mounting screw','90159-50188','grille-hardware'),
 ('push-clip','Разжимная клипса облицовки переднего бампера','Front bumper push clip','52161-16010','bumper-hardware'),
 ('grille-clip','Клипса декоративной панели решётки','Radiator grille garnish clip','53145-46010','grille-hardware'),
 ('grille-cap-nut','Колпачковая гайка решётки','Radiator grille cap nut','90176-06023','grille-hardware')]
def pid(n):return 'body.structure.fascia_'+n.replace('-','_')
pos=json.loads((P/'body_fascia_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-fascia-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.fascia_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('covers','Верхняя и нижняя облицовки бампера'),('grille','Решётка, окрашенная панель, защитные профили и эмблема'),('reinforcement','Усилитель, боковые крепления и кронштейны'),('bumper-hardware','Крепёж бампера и рамки номера'),('grille-hardware','Клипсы, опоры и крепёж решётки'),('existing','Существующие монтажные зоны переднего кузова')]}
def put(g,id,n,p,ex,rot=(0,0,0)):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=list(rot),explode=list(ex)))
for n,_,__,___,g in rows:
 if g.endswith('hardware'):continue
 ex={'upper-cover':(0,.09,.18),'lower-cover':(0,-.10,.17),'valance':(0,.12,.13),'grille':(0,0,.17),'grille-emblem':(0,.035,.24),'grille-protector-upper':(0,.09,.06),'grille-protector-lower':(0,-.07,.07),'reinforcement':(0,.03,.055),'arm-lh':(-.08,0,-.08),'arm-rh':(.08,0,-.08),'side-support-lh':(-.09,.05,-.075),'side-support-rh':(.09,.05,-.075),'stay-lh':(-.06,-.08,-.04),'stay-rh':(.06,-.08,-.04),'licence-bracket':(0,-.02,.28)}[n]
 put(g,n,n,pos[n],ex)
CX=-103.45
def frontz(x):return 622-34*(abs(x)/740)**4
def gz(x,y):return frontz(x)-.23*(y-219.7)
def bz(x):return 582-20*(abs(x-CX)/710)**3
def mm(p):return [x/1000 for x in p]
for side,x,sg in [('lh',-490,-1),('rh',443,1)]:
 for j,(dx,yy) in enumerate([(dx,y) for dx in (-27,27) for y in (-40,13)],1):
  put('bumper-hardware','arm-bolt-'+side+'-'+str(j),'arm-bolt',mm((x+dx,yy,559.0)),(sg*.06,.05,.10))
 for j,yy in enumerate((-25,9),1):
  put('bumper-hardware','beam-bolt-'+side+'-'+str(j),'beam-bolt',mm((x,yy,bz(x)+11.2)),(sg*.04,.03,.12))
 put('bumper-hardware','stay-bolt-'+side,'stay-bolt',mm((CX+sg*510,-153.2,frontz(510)-47)),(sg*.04,-.09,.07))
 bx=430 if sg>0 else -470
 put('bumper-hardware','rear-stay-bolt-'+side,'stay-bolt',mm((bx,-150.8,493)),(sg*.05,-.09,-.04),(math.pi,0,0))
for j,x in enumerate((-113,113),1):put('bumper-hardware','licence-screw-'+str(j),'licence-screw',mm((CX+x,28,628)),(.03*(2*j-3),.06,.18))
for j,x in enumerate((-460,0,460),1):put('bumper-hardware','push-clip-'+str(j),'push-clip',mm((CX+x,218.2,frontz(x)-17)),(.05*(j-2),.12,.09))
for j,x in enumerate((-370,370),1):put('grille-hardware','grille-screw-'+str(j),'grille-screw',mm((CX+x,417.5,gz(x,416)-15)),(.04*(2*j-3),.07,.10))
for j,x in enumerate((-250,250),1):put('grille-hardware','grille-cushion-'+str(j),'grille-cushion',mm((CX+x,286.1,gz(x,284.5)-12)),(.04*(2*j-3),-.055,.09))
for j,x in enumerate((-560,560),1):put('grille-hardware','grille-clip-'+str(j),'grille-clip',mm((CX+x,237,gz(x,237)-6.5)),(.05*(2*j-3),.045,-.09),(0,math.pi,0))
for j,x in enumerate((-320,320),1):put('grille-hardware','grille-cap-nut-'+str(j),'grille-cap-nut',mm((CX+x,277,gz(x,277)-7)),(.04*(2*j-3),-.025,-.07))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-front/bumper-mount-lh','body-front/bumper-mount-rh','body-front/front-cross-member','body-front/front-cross-reinf-lh','body-front/front-cross-reinf-rh','body-hood/fender-lh','body-hood/fender-rh']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q)
def local(id,title,subtitle,pick,hidden=[],direction=[1.25,.85,1.5]):
 gg=[]
 for g in groups.values():
  ii=[copy.deepcopy(i) for i in g['instances'] if pick(i['id'],g['id'])]
  if ii:gg.append(dict(id=g['id'],title=g['title'],instances=ii))
 return dict(id=id,title=title,subtitle=subtitle,group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if i['id'] not in hidden])
hide=[i['id'] for i in groups['existing']['instances']]
a=local('body_front_fascia','Передний бампер и решётка Toyota Raum EXZ10','Облицовки · решётка · усилитель · кронштейны и крепёж',lambda i,g:True,hide,[0,.55,1.65])
grille=local('body_front_grille','Решётка радиатора Toyota Raum EXZ10','Открытые жалюзи · рамка · эмблема · уплотнители',lambda i,g:g in ('grille','grille-hardware'),[],[0,.5,1.6])
bumper=local('body_front_bumper','Передний бампер Toyota Raum EXZ10','Верхняя и нижняя облицовки · усилитель · крепления',lambda i,g:g in ('covers','reinforcement','bumper-hardware','existing'),hide,[1.25,.65,1.5])
reinforcement=local('body_front_bumper_reinforcement','Усилитель переднего бампера Toyota Raum EXZ10','Открытый профиль · рычаги · монтажные болты',lambda i,g:g=='reinforcement' or i.startswith(('arm-bolt','beam-bolt','existing-body-front-bumper-mount','existing-body-front-front-cross-member','existing-body-front-front-cross-reinf')),[],[1.15,.85,1.4])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,grille,bumper,reinforcement]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,grille,bumper,reinforcement];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-fascia';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.08,.18]});car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · бампер и решётка' not in car['subtitle']:car['subtitle']+=' · бампер и решётка'
car['description']=car['description'].replace('трос открытия и фары созданы','трос открытия, фары, бампер и решётка созданы').replace('внешний кузов, двери и точные кузовные точки ещё не реконструированы','точные заводские кузовные точки не измерены; внешний кузов дополняется отдельными узлами').replace('внешний кузов ещё не реконструирован','внешние панели добавляются отдельными узлами').replace('внутренние арки, двери, бамперы и салон ещё не завершены','задний бампер, двери, внутренние панели и салон ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,grille,bumper,reinforcement,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
