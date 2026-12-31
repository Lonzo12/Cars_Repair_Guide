"""Catalog front steering support and undercovers, matched to existing EXZ10 data."""
from front_support_datum import *
import math
A='https://xparts.kbsr.co.jp/chassis/EXZ10/front-fender-apron-dash-panel-05-1997-9705';AD='https://xparts.kbsr.co.jp/catalog/M/e86/e86db66e5553998b854ed763d9197a38.png'
AE='https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5304/illustration/530516C'
C='https://xparts.kbsr.co.jp/chassis/EXZ10/suspension-crossmember-under-cover-05-1997-9705';CD='https://xparts.kbsr.co.jp/catalog/M/2c2/2c245b43a41dbaec8a80b40a3088940f.png'
src=[A,AD,AE,C,CD]
note='Учебная реконструкция Toyota Raum EXZ10 2WD по EPC, без заводских размеров, прочностных расчётов и подтверждённой геометрии кузова. Детали и крепления приблизительно размещены в существующей компоновке.'
rows=[
('steering-member','Поперечина опоры рулевого механизма EXZ10','Steering gearbox support crossmember','57301-46010','EXZ10 2WD, не 57301-46020 EXZ15'),
('brace','Распорка нижней подвески к опоре рулевого механизма','Lower suspension to steering member brace','53687-10030','один номер для RH/LH по EPC'),
('member-bolt','Болт крепления опоры рулевого механизма','Steering support mounting bolt','90119-12226','два по EPC для EXZ10'),
('undercover-lh','Нижняя защита двигателя №1','Engine under cover No.1','51441-10131','положение щита в учебной компоновке'),
('undercover-rh','Нижняя защита двигателя №2','Engine under cover No.2','51442-10061','положение щита в учебной компоновке'),
('cover-bolt','Болт крепления нижней защиты','Engine undercover mounting bolt','90119-06355','4 по EPC'),
('cover-nut','Гайка крепления нижней защиты','Engine undercover mounting nut','90179-06219','4 по EPC; иной номер 90182-A0005'),
('cover-clip','Пружинная соединительная клипса нижней защиты','Engine undercover joining clip','90468-04156','1 по EPC')]
def pid(n):return 'engine.suspension.front_support_'+n.replace('-','_')
p=P/'parts.json';m=json.loads(p.read_text());new=[]
for n,ru,en,ref,ex in rows:
 asset='public/parts/raum-5efe/front-support-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000; '+ex,oemReference=ref,dimensionsMm=None,origin='glTF metres Y up; common vehicle datum for support and shield panels; local for fasteners and brace',sources=src,geometryCertainty=note+(' Условная задняя консоль и две площадки по две отверстия согласованы с учебной рулевой рейкой; размеры и прочность не проверены.' if n=='steering-member' else '')))
ids={q['id'] for q in new};m['parts']=[q for q in m['parts'] if q['id'] not in ids]+new;p.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
def mm(v):return [round(x/1000,9) for x in v]
def group(id,title):return dict(id=id,title=title,instances=[])
def put(g,id,n,p=(0,0,0),e=(0,0,0),r=(0,0,0)):
 g['instances'].append(dict(id=id,partId=pid(n),position=mm(p),rotation=[round(x,9) for x in r],explode=mm(e)))
def assembly(id,title,sub,groups,extra):
 return dict(id=id,title=title,subtitle=sub,group='suspension',description=note+' '+extra,direction=[1.2,.95,1.5],sources=src,groups=groups,initialVisible=[i['id'] for g in groups for i in g['instances']])
g=group('member','Поперечина и два крепёжных болта')
put(g,'member','steering-member',e=(0,85,-120))
for j,p in enumerate(MEMBER_BOLTS,1):put(g,f'member-bolt-{j}','member-bolt',p,(0,-65,-95),(math.pi,0,0))
b=group('braces','Две одинаковые каталожные распорки')
for s,(p,q) in BRACE_POINTS.items():
 mid=tuple((x+y)/2 for x,y in zip(p,q));delta=[y-x for x,y in zip(p,q)];r=(0,math.atan2(delta[0],delta[2]),0)
 put(b,s+'-brace','brace',mid,((-1 if s=='lh' else 1)*120,0,35),r)
support=assembly('front_steering_support','Опора рулевого механизма и распорки EXZ10','Поперечина · две распорки · крепёж',[g,b],'Физическая опора 57301-46010 и две распорки 53687-10030. Точки крепления рулевой рейки и кузова предварительные; крепёж распорок ещё не идентифицирован отдельно.')
gs=[]
for side in ('lh','rh'):
 g=group(side,'Защита двигателя №'+('1' if side=='lh' else '2'))
 put(g,'panel-'+side,'undercover-'+side,e=((-1 if side=='lh' else 1)*90,-90,30))
 for j,p in enumerate(COVER_HOLES[side],1):
  n='cover-bolt' if j<=2 else 'cover-nut';put(g,side+'-mount-'+str(j),n,p,((-1 if side=='lh' else 1)*70,-145,30),(math.pi,0,0) if j<=2 else (0,0,0))
 gs.append(g)
g=group('clip','Соединительная клипса двух защит');put(g,'clip','cover-clip',COVER_CLIP,(0,-120,100));gs.append(g)
covers=assembly('front_engine_undercovers','Нижние защитные кожухи двигателя EXZ10','Два кожуха · клипса · 4 болта · 4 гайки',gs,'Крепежи по количеству EPC; конкретные места крепления в учебной компоновке условны. Прорезь около выпускной трубы рассчитана только по реконструированной компоновке. Кузовные закладные ещё не созданы.')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
for a in (support,covers):
 prefix=a['id'];v['groups']=[g for g in v['groups'] if not g['id'].startswith(prefix+'-')];v['sections']=[s for s in v['sections'] if s['id']!=prefix];v['initialVisible']=[x for x in v['initialVisible'] if not x.startswith(prefix+'/')]
 sec=dict(id=prefix,title=a['title'],sourceAssembly=prefix,groupIds=[])
 for g in a['groups']:
  ng=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(ng['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];ng['instances'].append({**i,'id':uid,'sourceAssembly':prefix,'sourceInstanceId':i['id'],'sectionExplode':[0,-.20,-.1]})
   # Shields are intentionally hidden initially to expose the powertrain.
   if a is support:v['initialVisible'].append(uid)
  v['groups'].append(ng)
 v['sections'].append(sec)
# Keep the overview description idempotent and state exactly what is still absent.
d=v['description']
repeated='Добавлены нижние рычаги, шаровые, сайлентблоки и стабилизатор с резиновыми стойками; точки крепления подрамника оценочные.'
d=d.replace(repeated+' '+repeated,repeated)
old='Остов кузова, задние тормоза, гидравлические магистрали тормозной системы, подрамник и задняя подвеска, рулевой механизм, тормоза, электрика и интерьер пока не входят в эту сборку.'
new='Добавлены поперечина опоры рулевой рейки, две распорки и обе нижние защиты двигателя (защиты скрыты в начальном обзоре). Остов кузова, задняя подвеска и тормоза, гидравлические магистрали тормозов, рулевой механизм, электрика кузова и интерьер пока не входят в эту сборку.'
v['description']=d.replace(old,new)
v['subtitle']='Двигатель · АКПП · передняя подвеска и тормоза · опора рулевой рейки · выпуск · топливо'
v['sources']=list(dict.fromkeys(v['sources']+src));vd['assemblies']=[a for a in vd['assemblies'] if a['id'] not in (support['id'],covers['id'])]+[support,covers];vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in (support,covers,v):
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len(set(i['partId'] for i in ii)),len(a['initialVisible']),len(a.get('sections',[])))
