"""Install handed EXZ10 headlamps while reusing original H4 service models."""
import json,copy,math
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/headlamp-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/1ac/1ace6a4df5e8fe186dad1e00f1574414.png','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/','https://www.stanley-electric.com/en/products/search-by-car/toyota/t0622.html','https://www.carjunction.com/car-detail/toyota-raum-2000-25224.html']
cert='Оригинальная учебная реконструкция фары EXZ10 2000 по форме и каталогу. Размеры, оптическая геометрия и крепления оценочные, без расчёта света/заводской CAD; применяемость по номеру кузова.'
def pid(n):return 'electric.headlamp.'+n.replace('-','_')
rows=[]
for side,ru,en,ref in [('lh','Левый','Left','81150-46010 / 81170-46010'),('rh','Правый','Right','81110-46010 / 81130-46010')]:
 for n,r,e,file in [('case','корпус фары','headlamp casing','headlamp-housing-'),('reflectors','блок отражателей фары','reflector carrier','headlamp-reflectors-'),('lens','рассеиватель фары','contoured lens','headlamp-lens-'),('lens-gasket','уплотнитель рассеивателя фары','lens perimeter gasket','body-lamp-lens-gasket-'),('mount','кронштейн крепления фары','headlamp mounting bracket','body-lamp-mount-')]:
  rows.append((n+'-'+side,ru+' '+r,en+' '+e,ref+' (состав)' if n!='mount' else '53271-44010',file+side+'.glb'))
rows+= [
 ('turn-bulb','Лампа указателя поворота передней фары 21 Вт','Front amber signal bulb','90981-15009','body-lamp-turn-bulb.glb'),
 ('turn-socket','Патрон указателя поворота передней фары','Front signal socket','90075-60006','body-lamp-turn-socket.glb'),
 ('position-bulb','Лампа T10 12 В 5 Вт (габарит и подсветка номера)','T10 12V 5W front position and rear license plate bulb','90080-81053 / 99132-12050','body-lamp-position-bulb.glb'),
 ('position-socket','Патрон переднего габарита','Front position bulb socket','90075-60004','body-lamp-position-socket.glb'),
 ('mount-grommet','Втулка винта крепления фары','Headlamp screw grommet','90189-05142','body-lamp-mount-grommet.glb'),
 ('mount-screw','Винт крепления фары','Headlamp mounting screw','90159-50311 / 90159-A0034','body-lamp-mount-screw.glb')]
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[]
for n,ru,en,oem,file in rows:
 asset='public/parts/raum-5efe/'+file;assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='Primary bulb flange glTF +Y towards front; side-specific common datum rotation',category='electrical',sources=src,geometryCertainty=cert,minimumTriangles=48))
ids={p['id'] for p in new};reg['parts']=[p for p in reg['parts'] if p['id'] not in ids]+new
for part in reg['parts']:
 if part['id'].startswith('electric.headlamp.'):part['category']='electrical'
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
for side,ru in [('rh','Правая'),('lh','Левая')]:
 for g,t in [('case','корпус, рассеиватель, уплотнитель и отражатели'),('h4','H4, чехол, колодка, держатель и фиксатор'),('aux','лампы габарита и поворота, патроны'),('hardware','кронштейн, втулки и винты')]:
  groups[side+'-'+g]=dict(id=side+'-'+g,title=ru+' фара: '+t,instances=[])
groups['existing']=dict(id='existing',title='Существующие уплотнители капота над фарами',instances=[])
CX=-103.45
centres={'rh':(CX+600,335,500),'lh':(CX-600,335,500)}
def put(side,g,id,n,off=(0,0,0),ex=(0,0,.12),raw=False):
 sg=1 if side=='rh' else -1;x,y,z=centres[side]
 dx,dy,dz=off
 if not raw:dx*=sg
 groups[side+'-'+g]['instances'].append(dict(id=side+'-'+id,partId=pid(n),position=[round((x+dx)/1000,9),round((y+dy)/1000,9),round((z+dz)/1000,9)],rotation=[round(math.pi/2,9),0,0],explode=list(ex)))
for side,sg in [('rh',1),('lh',-1)]:
 for n,ex in [('case',(0,0,-.1)),('reflectors',(0,0,.10)),('lens',(0,0,.21)),('lens-gasket',(0,.045,.17))]:put(side,'case',n,n+'-'+side,ex=ex)
 for n,off,ex in [('h4',(0,0,0),(0,.08,-.10)),('boot',(0,0,-1.2),(0,-.04,-.15)),('connector',(0,0,-24.5),(0,-.06,-.22)),('holder',(0,0,0),(0,.065,-.07)),('spring',(-29,0,-3),(-.065,0,-.08))]:
  put(side,'h4',n,n,off,ex,raw=True)
 for n,off,ex in [('turn-socket',(138,21,40),(sg*.07,.06,-.12)),('turn-bulb',(138,21,40),(sg*.07,.10,-.055)),('position-socket',(64,-45,24.5),(sg*.035,-.08,-.13)),('position-bulb',(64,-45,24.5),(sg*.035,-.095,-.06))]:put(side,'aux',n,n,off,ex)
 put(side,'hardware','mount','mount-'+side,ex=(0,-.10,-.08))
 for j,(x,y,z) in enumerate([(-132,-82,63),(170,-78,54),(165,108,52)],1):
  if j>1:put(side,'hardware','grommet-'+str(j),'mount-grommet',(x,y,z+1.3),((j-2)*sg*.03,.05,-.08))
  put(side,'hardware','screw-'+str(j),'mount-screw',(x,y,z+(3.4 if j==1 else 5.4)),(sg*.06*(j-2),.065,.09))
 foot=(-132,-104,-23.7) if sg>0 else (-252,-81,-36.5)
 put(side,'hardware','rear-mount-screw','mount-screw',foot,(0,-.07,-.08))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-hood/headlamp-seal-rh','body-hood/headlamp-seal-lh']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q)
def local(id,title,subtitle,pick,direction=[1.25,.85,1.5]):
 gg=[]
 for g in groups.values():
  ii=[copy.deepcopy(i) for i in g['instances'] if pick(i['id'])]
  if ii:gg.append(dict(id=g['id'],title=g['title'],instances=ii))
 return dict(id=id,title=title,subtitle=subtitle,group='electrical',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances']])
a=local('body_front_headlamps','Передние фары Toyota Raum EXZ10','Правая и левая · H4 · поворот · габарит · крепёж',lambda x:True,[0,.75,1.65])
pair=[]
for side,ru in [('rh','Правая'),('lh','Левая')]:
 pair.append(local('body_headlamp_'+side,ru+' передняя фара Toyota Raum EXZ10','Корпус · три лампы · снятие чехла · винты',lambda x,side=side:x.startswith(side+'-') or x=='existing-body-hood-headlamp-seal-'+side,[1.2,.85,1.5]))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,*pair]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,*pair];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-lamp';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[.04,.08,.12]});car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · передние фары' not in car['subtitle']:car['subtitle']+=' · передние фары'
car['description']=car['description'].replace('тяга и трос открытия созданы','тяга, трос открытия и фары созданы')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,*pair,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
