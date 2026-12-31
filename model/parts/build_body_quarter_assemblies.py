"""Register rear quarter outer skins, arch shells, glazing and fuel lid."""
import json,math,copy
from pathlib import Path
P=Path(__file__).resolve().parent
body_src=['https://xparts.kbsr.co.jp/chassis/EXZ10/side-member-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/f9b/f9b3bfc7a7d254b03f01baa9e854e482.png','https://toyotaepc.com/toyota/raum/JP/side-member?model_dir=146110']
glass_src=['https://toyotaepc.com/toyota/raum/JP/quarter-window?model_dir=146110']
fuel_src=['https://xparts.kbsr.co.jp/chassis/EXZ10/fuel-tank-tube-05-1997-9705-exz10']
src=body_src+glass_src+fuel_src
cert='Оригинальная визуальная реконструкция по каталожному рисунку, геометрии существующего кузова и колёс. Размеры оценочные; не заводская CAD, точную применяемость проверять по номеру кузова. Вариант зелёного стекла 2,8 мм указан в каталоге.'
rows=[]
for i,side in enumerate(('rh','lh')):
 ru=['Правая','Левая'][i];en=side.upper()
 rows.extend([
 ('panel-'+side,ru+' задняя наружная боковина кузова с аркой и оконным проёмом','Rear quarter outer panel '+en,['61601-46020','61602-46020'][i],'panel',body_src),
 ('wheelhouse-outer-'+side,ru+' наружная штампованная часть задней колёсной арки','Rear outer wheelhouse '+en,None,'arch',body_src),
 ('glass-'+side,ru+' неподвижная задняя боковая форточка','Quarter window glass '+en,['62710-46030','62720-46030'][i],'glass',glass_src),
 ('glass-dam-'+side,ru+' прокладка клеевого шва боковой форточки','Quarter window glass adhesive dam '+en,['62715-46010','62716-46010'][i],'glass',glass_src)])
rows += [
 ('glass-spacer','Проставка задней боковой форточки','Quarter window glass spacer','62785-46010','glass',glass_src),
 ('fuel-lid','Лючок топливной горловины с петлёй','Fuel filler opening lid assembly','77350-46010','fuel',fuel_src),
 ('fuel-lid-stopper','Резиновый упор лючка бензобака','Fuel filler opening lid stopper','77358-46010','fuel',fuel_src)]
def pid(n):return 'body.structure.quarter_'+n.replace('-','_')
pos=json.loads((P/'body_quarter_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g,sources in rows:
 asset='public/parts/raum-5efe/body-quarter-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 c=cert+(' Номер детали колесной арки не подтверждён.' if oem is None else '')
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=sources,geometryCertainty=c,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.quarter_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={i:dict(id=i,title=t,instances=[]) for i,t in [('panel','Наружные задние боковины кузова'),('arch','Наружные штампованные арки'),('glass','Боковые форточки, уплотнители и проставки'),('fuel','Лючок и упор горловины'),('existing','Существующие шины, горловина и крышка бака')]}
visible=[];whole_visible=[]
def put(g,id,n,p,rot=(0,0,0),ex=(0,.12,0),whole=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=list(rot),explode=list(ex)));visible.append(id)
 if whole:whole_visible.append(id)
for n,_,__,___,g,sources in rows:
 if n in ('glass-spacer','fuel-lid-stopper'):continue
 sg=1 if n.endswith('rh') else -1
 exp=(sg*.26,.02,0) if g=='panel' else (sg*.13,-.1,.04) if g=='arch' else (sg*.18,.14,0) if g=='glass' else (-.14,0,0)
 if n.startswith('glass-dam'):exp=(sg*.10,.04,0)
 put(g,n,n,pos[n],ex=exp)
# Glass lower contour: four/catalog spacers, clear of the aperture itself.
def belt(z):return 614.15+.018*(-z-1434.6)
def mix(a,b,t):return a+(b-a)*t
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def lower_width(y,z,sg):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*math.exp(-((oldy-.547)/.032)**2)-12*math.exp(-((oldy-.264)/.036)**2)
 if sg<0:w+=21*math.exp(-((y-485)/120)**4-((z+2580)/120)**4)
 return w
def upper_width(y,z,sg):
 oldy=(y+359.85)/1000;w=1000*(.798-.226*(oldy-.95)+.013*math.sin((oldy-.95)*5.7))+14
 return mix(lower_width(belt(z),z,sg),w,smooth((y-belt(z))/115))
for side,sg in [('rh',1),('lh',-1)]:
 for j,z in enumerate((-2788,-3190),1):
  y=655;x=-103.45+sg*(upper_width(y,z,sg)-8)
  put('glass',f'spacer-{side}-{j}','glass-spacer',(x/1000,y/1000,z/1000),ex=(sg*.11,-.1,0))
# Stopper mounted behind the closure near opposite edge, not into fuel cap.
put('fuel','fuel-lid-stopper','fuel-lid-stopper',(-.930,.484,-2.632),(0,0,math.pi/2),(-.09,0,-.05))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['road-wheels/rear/lh/tyre','road-wheels/rear/rh/tyre','fuel_tank/cap','fuel_tank/cap-thread','fuel_tank/cap-gasket','fuel_tank/ring-one','fuel_tank/ring-two']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q);visible.append(q['id'])
a=dict(id='body_rear_quarter',title='Задние боковины и боковые стёкла Toyota Raum EXZ10',subtitle='Задние крылья · наружные арки · боковые форточки · лючок топлива',group='structure',description=cert+' Шины и элементы горловины переиспользуются из существующих сборок. Внутренние арки и крепления задней части крыши добавляются отдельно.',sources=src,direction=[1.2,.85,-1.5],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-quarter';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.1,-.12]})
  if i['id'] in whole_visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src));car['title']='Общая 3D-компоновка Toyota Raum (передний, боковой и задний каркас)'
if ' · задние боковины' not in car['subtitle']:car['subtitle']+=' · задние боковины'
car['description']=car['description'].replace('крыша, задняя четверть и наружные панели ещё не завершены','задние наружные боковины и боковые стёкла созданы; крыша, внутренние арки и наружные панели ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
