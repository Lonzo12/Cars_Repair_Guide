"""Toyota EXZ10 dash stamping, original illustrative geometry, canonical reuse."""
import json,math,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-fender-apron-dash-panel-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/e86/e86db66e5553998b854ed763d9197a38.png']
cert='Оригинальная учебная реконструкция по каталожной схеме EXZ10 и существующим моделям. Размеры оценочные, не заводская CAD; точную применяемость проверять по номеру кузова.'
rows=[
 ('panel','Щит моторного отсека со штампованным проходом рулевого вала','Dash panel sub-assembly','55101-46030 / 55101-46040','panel'),
 ('insulator','Формованная шумоизоляция щита передка','Dash panel insulator','55210-46020','panel'),
 ('plate-plug','Заглушка отверстия кузовной панели 30 мм (оценочно)','Plate hole plug','90333-30008','hardware'),
 ('instrument-plug','Заглушка отверстия нижнего щита приборов','Instrument lower panel hole plug','90950-01038','hardware'),
 ('service-plug','Заглушка технологического отверстия кузовной панели','Body panel hole plug','90950-01864','hardware'),
 ('insulator-screw','Винт крепления шумоизоляции','Dash insulator screw','93560-15010','hardware')]
def pid(n):return 'body.structure.dash_'+n.replace('-','_')
pos=json.loads((P/'body_dash_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-dash-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD RHD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.dash_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'panel':'Щит передка и изоляция','hardware':'Заглушки и крепёж','mounts':'Существующие накладки, прокладка и крепёж узлов'}
groups={n:dict(id=n,title=t,instances=[]) for n,t in titles.items()};visible=[];whole_visible=[]
def put(g,id,n,p,rot=(0,0,0),ex=(0,0,-.12),vis=True,whole=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=[round(x,9) for x in rot],explode=list(ex)))
 if vis:visible.append(id)
 if vis and whole:whole_visible.append(id)
put('panel','panel','panel',pos['panel'],ex=(0,0,.12))
put('panel','insulator','insulator',pos['insulator'],ex=(0,0,-.16),whole=False)
# Known sheet mounting points match the source generator.
def smoothstep(a):a=max(0,min(1,a));return a*a*(3-2*a)
def base_height(x):
 q=x+103.45;return 174+38*math.exp(-(q/130)**8)+max(0,(abs(q)-625)/85)*25
def top_params(x):
 t=max(-1,min(1,-(x+103.45)/790));return 592.15+32*(1-t*t)-25,-300.6-65*t*t+6
def z_field(x,y):
 h,z=top_params(x);b=base_height(x);z0=-631+10.2*(1-smoothstep((y-b)/65));z0+=(z+631)*smoothstep((y-520)/(h-520))
 for xc,yc,amp,wx,wy in [(-560,345,-12,90,75),(-300,335,-14,65,80),(-65,300,-10,75,70),(115,390,-9,55,55)]:z0+=amp*math.exp(-((x-xc)/wx)**8-((y-yc)/wy)**8)
 return z0
for n,id,x,y in [('plate-plug','plate-plug-1',-445,390),('plate-plug','plate-plug-2',-220,415),('instrument-plug','instrument-plug',-610,310),('service-plug','service-plug',-72,415)]:
 put('hardware',id,n,(x/1000,y/1000,(z_field(x,y)+2.0)/1000),(math.pi/2,0,0),ex=(0,0,.12),vis=True)
for j,(x,y) in enumerate([(-650,445),(85,440)],1):
 put('hardware','insulator-screw-'+str(j),'insulator-screw',(x/1000,y/1000,(z_field(x,y)-13.8)/1000),(-math.pi/2,0,0),ex=(0,0,-.20),whole=False)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=[k for k in old if k.startswith('bay-hydraulics/booster/firewall-') or k.startswith('steering-column/floor-')]
assert len(canonical)==11,len(canonical)
for k in canonical:
 i=old[k];n='existing-'+k.replace('/','-')
 q={j:copy.deepcopy(v) for j,v in i.items() if j in ('partId','position','rotation','explode')};q['id']=n
 groups['mounts']['instances'].append(q);visible.append(n)
a=dict(id='body_dash_panel',title='Щит моторного отсека Toyota Raum EXZ10',subtitle='Перегородка · проход вала · крепления · шумоизоляция · заглушки',group='structure',description=cert+' Существующие накладки и крепёж показаны в локальной сборке и переиспользуют те же экземпляры в общей компоновке. Изоляция скрыта в общем обзоре, чтобы были видны крепления.',sources=src,direction=[1.2,.85,-1.6],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-dash'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in (groups['panel'],groups['hardware']):
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.12,-.12]})
  if i['id'] in whole_visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src))
car['title']='Общая 3D-компоновка Toyota Raum (пол, передний каркас, щит и жабо)'
if ' · щит передка' not in car['subtitle']:car['subtitle']+=' · щит передка'
car['description']=car['description'].replace('Щит передка, стойки и наружные панели ещё не реконструированы.','Щит передка с проходом рулевого вала реконструирован; стойки и наружные панели ещё не созданы.').replace('щит передка и внешний кузов ещё не реконструированы','внешний кузов ещё не реконструирован')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
