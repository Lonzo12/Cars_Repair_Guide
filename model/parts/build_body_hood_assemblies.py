"""EXZ10 front exterior skin and hardware, canonical previous supports."""
import json,math,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/hood-front-fender-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/fd0/fd034e65966a6183545bd3c47606669c.png','https://toyotaepc.com/toyota/raum/JP/side-member?model_dir=146110']
cert='Оригинальная визуальная реконструкция по каталожной схеме EXZ10 и ранее созданному кузову. Размеры и крепёж оценочные, не заводская CAD. Проверять точный вариант по номеру кузова.'
rows=[('panel','Капот с внутренними штампованными усилителями','Hood sub-assembly','53301-46010','hood')]
for i,side in enumerate(('rh','lh')):
 ru=['Правое','Левое'][i];rf=['Правая','Левая'][i];en=side.upper()
 rows += [
  ('fender-'+side,ru+' переднее наружное крыло','Front outer fender '+en,['53811-46010','53812-46010'][i],'fenders'),
  ('liner-'+side,ru+' переднее подкрылье','Front fender liner '+en,['53875-46020','53876-46020'][i],'liners'),
  ('protector-'+side,rf+' накладка боковой панели крыла','Front fender side panel protector '+en,['53827-46010','53828-46010'][i],'liners'),
  ('headlamp-seal-'+side,ru+' уплотнение капота над фарой','Hood-to-radiator support seal '+en,['53381-46010','53382-46010'][i],'hood')]
rows += [
 ('rear-bracket','Задний кронштейн переднего крыла','Front fender rear bracket','53821-16010','hardware'),
 ('upper-side-plate','Верхняя правая пластина боковой панели крыла','Front fender side upper RH','53831-46010','hardware'),
 ('liner-bracket','Кронштейн подкрылка','Front fender splash shield bracket','53877-16010','hardware'),
 ('liner-retainer','Фиксатор подкрылка','Front fender liner retainer','53879-16010','hardware'),
 ('liner-clip','Пластиковая клипса подкрылка','Front fender liner clip','90467-07164','hardware'),
 ('hood-bumper','Регулируемый резиновый упор капота','Hood bumper cushion','90541-15021','hardware'),
 ('hood-plug','Заглушка отверстия капота','Hood hole plug','90950-01392','hardware')]
def pid(n):return 'body.structure.hood_'+n.replace('-','_')
pos=json.loads((P/'body_hood_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-hood-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.hood_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={i:dict(id=i,title=t,instances=[]) for i,t in [('hood','Капот и уплотнения над фарами'),('fenders','Передние наружные крылья'),('liners','Подкрылки и боковые защитные накладки'),('hardware','Кронштейны, фиксаторы, резиновые упоры и заглушки'),('existing','Существующие шины, брызговики и опоры')]}
visible=[];whole_visible=[]
def put(g,id,n,p,rot=(0,0,0),ex=(0,.12,0),whole=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=[round(x,9) for x in rot],explode=list(ex)));visible.append(id)
 if whole:whole_visible.append(id)
for n,_,__,___,g in rows:
 if g=='hardware':continue
 sg=1 if n.endswith('rh') else -1
 exp=(0,.24,.04) if n=='panel' else (sg*.2,.06,.0) if g=='fenders' else (sg*.15,-.12,.0) if g=='liners' else (0,.09,.08)
 put(g,n,n,pos[n],ex=exp)
CX=-103.45
def mix(a,b,t):return a+(b-a)*t
def clamp(t):return max(0,min(1,t))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def hoodpt(t,v):
 x=CX+t*(500+188*v+36*math.sin(math.pi*v));z=mix(568-38*t*t,-120-65*t*t,v);y=mix(421,608,smooth(v))+16*(1-t*t)+5*math.sin(math.pi*v)*(1-t*t)
 return x,y,z
def side_width(y,z):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 return 842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*math.exp(-((oldy-.547)/.032)**2)-12*math.exp(-((oldy-.264)/.036)**2)
def top_y(z):return hoodpt(1,clamp((568-z)/688))[1]-3
def shoulder(u,v,sg):
 z=mix(-160,487,u);y=top_y(z);xo=side_width(y,z);xx,yy,zz=hoodpt(sg,clamp((568-z)/688));xin=abs(xx-CX)+8
 return CX+sg*mix(xo,xin,v),y+7*math.sin(math.pi*v)-3*v,z
def mm(p):return tuple(x/1000 for x in p)
for side,sg,cz in [('rh',1,-196.88),('lh',-1,-200.06)]:
 # Fit removable brackets to underside of mounting land and along wheel
 # liner. Quantities and offsets are illustrative rather than factory fit.
 x,y,z=shoulder(.12,.85,sg);put('hardware','rear-bracket-'+side,'rear-bracket',mm((x,y-10,z)),ex=(sg*.06,-.14,0))
 for j,u in enumerate((.14,.36,.64,.86),1):
  a=math.pi*(.07+.86*u);r=mix(325,315,.08);x=CX+sg*mix(805,696,.08);y=-68.4+r*math.sin(a);z=cz+r*math.cos(a);d=(0,math.sin(a),math.cos(a))
  n='liner-retainer' if j==1 else 'liner-clip';p=(x,y+d[1]*1.1,z+d[2]*1.1)
  put('hardware',f'liner-{side}-{j}',n,mm(p),(math.atan2(d[2],d[1]),0,0),(sg*.06,.09,0))
 # Representative bracket above liner, away from rotating tyre.
 a=math.pi*.42;r=328;x=CX+sg*790;y=-68.4+r*math.sin(a);z=cz+r*math.cos(a)
 put('hardware','liner-bracket-'+side,'liner-bracket',mm((x,y+6,z)),(math.atan2(math.cos(a),math.sin(a)),0,0),(sg*.08,.12,0))
x,y,z=shoulder(.43,.45,1);put('hardware','upper-side-plate','upper-side-plate',mm((x,y-13,z)),ex=(.1,-.13,0))
for j,t in enumerate((-.54,.54),1):
 x,y,z=hoodpt(t,.07);put('hardware','hood-bumper-'+str(j),'hood-bumper',mm((x,y-12.5,z)),(math.pi,0,0),(0,-.1,.05))
 x,y,z=hoodpt(t,.925);put('hardware','hood-plug-'+str(j),'hood-plug',mm((x,y-13.5,z)),(math.pi,0,0),(0,-.1,-.05))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['road-wheels/front/lh/tyre','road-wheels/front/rh/tyre','body-cowl/hood-seal','body-front/radiator-upper-support','body-front/apron-main-lh','body-front/apron-main-rh']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q);visible.append(q['id'])
a=dict(id='body_hood_fenders',title='Капот, передние крылья и подкрылки Toyota Raum EXZ10',subtitle='Капот · передние крылья · подкрылки · упоры и крепёж',group='structure',description=cert+' Петли и замок капота, фары и бампер добавляются отдельно. Уже созданные шины, внутренние брызговики и верхняя опора радиатора переиспользуются.',sources=src,direction=[1.25,1.0,1.5],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-hood';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.24,.15]})
  if i['id'] in whole_visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src));car['title']='Общая 3D-компоновка Toyota Raum (кузов, крыша и передние панели)'
if ' · капот и крылья' not in car['subtitle']:car['subtitle']+=' · капот и крылья'
car['description']=car['description'].replace('внутренние арки и наружные панели ещё не завершены','капот и передние крылья созданы; внутренние арки, двери, бамперы и салон ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
