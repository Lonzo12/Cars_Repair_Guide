"""Register standard EXZ10 roof and reuse existing frame/glazing."""
import math,json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/roof-panel-back-window-glass-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/9fd/9fd31708e3dc72e2818db3a7d485c75f.png','https://toyotaepc.com/toyota/raum/JP/roof-panel-back-window-glass?model_dir=146110']
cert='Оригинальная учебная реконструкция стандартной крыши без люка по каталожному рисунку и имеющейся геометрии кузова. Размеры оценочные, не заводская CAD. Проверять точную комплектацию по номеру кузова.'
rows=[
 ('panel','Наружная цельная панель крыши без люка','Standard roof panel','63111-46010','skin'),
 ('windshield-header','Верхняя поперечная рамка лобового стекла','Windshield header panel sub-assembly','63102-46010','frame'),
 ('brace-one','Поперечный усилитель крыши центральный','Roof panel center reinforcement','63141-46010','frame'),
 ('brace-two','Поперечный усилитель крыши №2','Roof reinforcement No.2','63142-46010','frame'),
 ('brace-three','Поперечный усилитель крыши №3','Roof reinforcement No.3','63143-46010','frame'),
 ('brace-four','Поперечный усилитель крыши №4','Roof reinforcement No.4','63144-46010','frame'),
 ('back-opening-header','Верхняя рамка проёма задней двери','Back door opening frame sub-assembly','63105-46010','frame'),
 ('center-silencer','Центральная шумопоглощающая прокладка крыши','Roof silencer pad center','63345-46010','padding'),
 ('small-silencer','Малая шумопоглощающая прокладка крыши','Roof silencer pad No.7','63347-46010','padding'),
 ('noise-control-plate','Пластина шумоподавления №4','Noise control plate No.4','61827-46010','padding'),
 ('bolt','Болт крепления поперечных усилителей крыши','Roof reinforcement bolt','90119-06187','hardware')]
def pid(n):return 'body.structure.roof_'+n.replace('-','_')
pos=json.loads((P/'body_roof_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-roof-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; обычная крыша, учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.roof_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={i:dict(id=i,title=t,instances=[]) for i,t in [('skin','Цельная панель крыши'),('frame','Передняя и задняя рамки, четыре поперечных усилителя'),('padding','Шумопоглощающие прокладки и пластины'),('hardware','Крепления поперечин'),('existing','Существующие боковые балки и лобовое стекло')]}
visible=[];whole_visible=[]
def put(g,id,n,p,rot=(0,0,0),ex=(0,.12,0),whole=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=list(rot),explode=list(ex)));visible.append(id)
 if whole:whole_visible.append(id)
for n,_,__,___,g in rows:
 if n in ('small-silencer','noise-control-plate','bolt'):continue
 exp=(0,.28,0) if g=='skin' else (0,-.12,0) if g=='frame' else (0,-.20,0)
 put(g,n,n,pos[n],ex=exp)
CX=-103.45
def z_front(t):return -1011-65*t*t
def z_rear(t):return -3129+23*t*t
def top(x,z):
 t=max(-1,min(1,(x-CX)/668));v=max(0,min(1,(z-z_front(t))/(z_rear(t)-z_front(t))))
 return 1143+35*(1-t*t)+3*math.sin(math.pi*v)*(1-t*t)
for j,(dx,z) in enumerate([(-440,-1190),(440,-1190),(-440,-2910),(440,-2910)],1):
 x=CX+dx;put('padding','small-pad-'+str(j),'small-silencer',(x/1000,(top(x,z)-7)/1000,z/1000),ex=(0,-.18,0))
for side,dx in [('lh',-620),('rh',620)]:
 x=CX+dx;z=-2960;put('padding','noise-plate-'+side,'noise-control-plate',(x/1000,(top(x,z)-8)/1000,z/1000),ex=(0,-.18,0))
for n,z,H,depth,dxs in [('brace-one',-1510,17,6,(-610,610)),('brace-two',-1940,19,6,(-610,610)),('back',None,28,7,(-602,602))]:
 for j,dx in enumerate(dxs,1):
  x=CX+dx;zz=z if z is not None else z_rear((x-CX)/668)+52;yy=top(x,zz)-depth-H-2
  put('hardware',n+'-bolt-'+str(j),'bolt',(x/1000,yy/1000,zz/1000),(math.pi,0,0),ex=(0,-.20,0))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-side/roof-rail-rh','body-side/roof-rail-lh','body-cowl/windshield','body-cowl/glass-dam','body-cowl/glass-stopper-one','body-cowl/glass-stopper-two']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q);visible.append(q['id'])
a=dict(id='body_roof_frame',title='Крыша и поперечные усилители Toyota Raum EXZ10',subtitle='Цельная крыша · рамка стекла · четыре усилителя · задняя поперечина · изоляция',group='structure',description=cert+' Ранее созданные лобовое стекло, опоры и боковые балки переиспользованы. Внутренние стойки, двери и наружные панели ещё добавляются.',sources=src,direction=[1.2,1.25,1.6],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text())
for prior in ad['assemblies']:
 if prior['id']=='body_windshield_cowl':prior['description']=prior['description'].replace('Лобовое стекло в общей сборке скрыто до добавления стоек и крыши; для просмотра выберите узел или покажите все детали.','Лобовое стекло теперь видно в общей сборке с крышей; отдельно его можно открыть в этом узле.')
ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-roof';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.30,0]});
  if i['id'] in whole_visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
# Activate pre-existing windshield only now, to make roof/body reading coherent.
for k in canonical[2:]:
 if k not in car['initialVisible']:car['initialVisible'].append(k)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src));car['title']='Общая 3D-компоновка Toyota Raum (кузовной каркас с крышей)'
if ' · крыша' not in car['subtitle']:car['subtitle']+=' · крыша'
car['description']=car['description'].replace('крыша, внутренние арки и наружные панели ещё не завершены','крыша и поперечины созданы; внутренние арки и наружные панели ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
