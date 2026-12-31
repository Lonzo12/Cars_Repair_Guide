"""Register independent cowl/glass parts and same transforms in the full car."""
from pathlib import Path
import json,math,copy
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/cowl-panel-windshield-glass-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/f5f/f5f9b081719de7f7facd26b635e07834.png']
cert='Оригинальная визуальная реконструкция по каталожной схеме EXZ10 и прежнему силуэту машины; размеры оценочные, геометрия и количество крепежа не подтверждены заводскими CAD. Проверять применяемость по номеру кузова.'
rows=[
 ('panel','Штампованная водоотводная панель жабо','Cowl panel sub-assembly','55700-46010','panel'),
 ('panel-side-rh','Правая боковая панель жабо','Cowl top side RH','55713-46010','panel'),
 ('panel-side-lh','Левая боковая панель жабо','Cowl top side LH','55714-46010','panel'),
 ('access-cover','Крышка технологического отверстия жабо','Cowl panel hole cover','55729-46010','panel'),
 ('heater-cover','Крышка воздухозаборника отопителя','Heater air duct cover','55759-46010','panel'),
 ('louver-rh','Правая решётка жабо с отверстиями','Cowl top ventilator RH','55708-46010 / 55708-46020','louvers'),
 ('louver-lh','Левая решётка жабо с отверстиями','Cowl top ventilator LH','55709-46010 / 55709-46020','louvers'),
 ('hood-seal','Уплотнитель между капотом и жабо','Hood-to-cowl seal','53383-46010','louvers'),
 ('water-seal','Уплотнитель водоотводящего канала','Cowl water extract seal','55797-46010','panel'),
 ('windshield','Изогнутое ламинированное лобовое стекло','Windshield glass','56111-46020','glass'),
 ('glass-dam','Контурный уплотнитель лобового стекла','Windshield dam kit','04562-12010','glass'),
 ('glass-stopper-one','Фиксатор лобового стекла № 1','Windshield stopper No.1','56115-22010','glass'),
 ('glass-stopper-two','Фиксатор лобового стекла № 2','Windshield stopper No.2','56116-22050','glass'),
 ('screw','Винт крепления решётки жабо','Cowl louver screw','90167-40050','hardware'),
 ('insert','Вставка под винт решётки жабо','Cowl louver screw insert','90189-04099','hardware'),
 ('rivet','Заклёпка крышек жабо','Cowl cover rivet','90269-05012','hardware'),
 ('clip','Клипса уплотнителя капота','Hood-to-cowl seal clip','90467-10146','hardware'),
 ('plug','Заглушка технологического отверстия панели','Cowl panel hole plug','90333-25003','hardware')]
def pid(n):return 'body.structure.cowl_'+n.replace('-','_')
positions=json.loads((P/'body_cowl_positions.json').read_text());assert set(positions)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-cowl-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD RHD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, natural local centre; shared vehicle assembly datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.cowl_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'panel':'Водоотводная панель, боковые панели и крышки','louvers':'Съёмные решётки и уплотнение капота','glass':'Лобовое стекло, уплотнитель и фиксаторы','hardware':'Винты, клипсы, заклёпки и заглушка'}
groups={n:dict(id=n,title=t,instances=[]) for n,t in titles.items()}
visible=[];whole_visible=[]
def put(g,id,n,p,ex,vis=True,whole=True):
 groups[g]['instances'].append(dict(id=id,partId=pid(n),position=[round(x,9) for x in p],rotation=[0,0,0],explode=list(ex)))
 if vis:visible.append(id)
 if whole and vis:whole_visible.append(id)
for n,_,__,___,g in rows:
 if g=='hardware':continue
 exp=(0,.16,0) if g=='glass' else (0,.12,.10) if g=='louvers' else (0,-.08,.1)
 if n.startswith('panel-side'):exp=((.15 if n.endswith('rh') else -.15),.025,.05)
 if n=='glass-dam':exp=(0,.09,-.12)
 if n.startswith('glass-stopper'):exp=(0,-.08,-.10)
 if n in ('heater-cover','access-cover'):exp=(0,.075,0)
 if n=='water-seal':exp=(0,-.05,-.06)
 put(g,n,n,positions[n],exp,whole=g!='glass')
def wind(u,v):
 t=2*u-1;y=.952+.548*v+.032*(1-t*t);x=-1.134+.704*v+.065*t*t-.033*math.sin(math.pi*v)*(1-t*t);z=t*(.798-.226*(y-.95)+.013*math.sin((y-.95)*5.7))
 return (-1000*z-103.45,1000*y-359.85,-1000*x-1434.6)
def trough(u,v):
 x,y,z=wind(u,0);return x,y-12-49*math.sin(math.pi*v)**2,z+12+153*v
def mm(p):return tuple(x/1000 for x in p)
for j,u in enumerate((.18,.82),1):
 x,y,z=trough(u,.91);gy=wind(u,0)[1]-5+3*math.sin(math.pi*.91)
 put('hardware','screw-'+str(j),'screw',mm((x,gy+.8,z)),(0,.22,0))
 put('hardware','insert-'+str(j),'insert',mm((x,y-1.8,z)),(0,-.09,0),False)
for name,u,v,wx in [('heater',.32,.40,72),('access',.68,.36,52)]:
 x,y,z=trough(u,v)
 for j,dx in enumerate((-wx/2+7,wx/2-7),1):put('hardware',name+'-rivet-'+str(j),'rivet',mm((x+dx,y+8.5,z)),(0,.17,0))
for j,u in enumerate((.24,.76),1):
 x,y,z=trough(u,.99);put('hardware','seal-clip-'+str(j),'clip',mm((x,wind(u,0)[1]-3,z)),(0,-.1,.08),False)
x,y,z=trough(.55,.22)
a=[p-q for p,q in zip(trough(.5501,.22),trough(.5499,.22))];b=[p-q for p,q in zip(trough(.55,.2201),trough(.55,.2199))]
d=[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];m=math.sqrt(sum(k*k for k in d));d=[k/m for k in d]
put('hardware','plug','plug',mm(tuple(p+1.5*q for p,q in zip((x,y,z),d))),(0,.15,0),False)
groups['hardware']['instances'][-1]['rotation']=[math.atan2(d[2],d[1]),0,-math.asin(d[0])]
a=dict(id='body_windshield_cowl',title='Жабо и лобовое стекло Toyota Raum EXZ10',subtitle='Водоотвод · решётки · уплотнения · стекло · крепёж',group='structure',description=cert+' Лобовое стекло в общей сборке скрыто до добавления стоек и крыши; для просмотра выберите узел или покажите все детали.',sources=src,direction=[1.1,.8,1.6],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems')
prefix='body-cowl'
car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
for g in groups.values():
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.22,.06]})
  if i['id'] in whole_visible:car['initialVisible'].append(uid)
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
car['title']='Общая 3D-компоновка Toyota Raum (пол, передний каркас, жабо)'
if ' · жабо' not in car['subtitle']:car['subtitle']+=' · жабо'
warn=' Добавлены лобовое стекло и жабо. Щит передка, стойки и наружные панели ещё не реконструированы.'
if warn not in car['description']:car['description']+=warn
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
