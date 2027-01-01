"""Register original rear inside handles with canonical door context aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-lock-handle-05-1997-9705','https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/rear-door-lock-handle-17761801','https://baza.drom.ru/g18375769107.html','https://baza.drom.ru/irkutsk/sell_spare_parts/ruchka-dveri-vnutrennjaja-toyota-raum-1999-07-6907046011b1-exz10-5e-fe-138251323.html','https://baza.drom.ru/g18551550331.html']
cert='Оригинальная учебная реконструкция внутренних ручек сдвижных дверей EXZ10. Каталог подтверждает отдельные 69070/69080 правый и левый узлы; фотографии снятой детали показывают изогнутую рукоять с круглым основанием, полостями и рёбрами на обороте, отдельное круглое декоративное кольцо. Фотографии карт EXZ15 того же поколения подтверждают расположение у верхнего переднего угла. Контуры, диаметры, положение верхнего монтажного отверстия и опоры оценочные. Ход, нагрузка, точные шлицы и функциональная геометрия замка/тяги не воспроизведены. Тёмно-серое исполнение, не заводская CAD и не руководство по ремонту. Применимость уточнять по номеру кузова.'
data=json.loads((P/'body_slide_inside_positions.json').read_text())
def pid(n):return 'body.structure.slide_inside_'+n.replace('-','_')
names={
 'lever':('Изогнутая внутренняя рукоять с рёбрами','Curved ribbed interior lever'),
 'mount':('Кольцевая опора крепления внутренней рукояти','Annular interior handle support'),
 'escutcheon':('Круглая декоративная накладка основания рукояти','Round handle escutcheon'),
 'anti-rattle':('Мягкая противодребезговая прокладка','Anti-rattle ring'),
 'trim-spacer':('Дистанционная втулка под дверной картой','Trim spacer sleeve'),
 'bushing':('Опорная гладкая втулка','Plain flanged bushing'),
 'spindle':('Условная гладкая ось рукояти','Illustrative plain handle axis'),
 'back-washer':('Опорная шайба основания','Backing washer'),
 'end-cap':('Непрозрачная торцевая заглушка опоры','Opaque support end cap'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else '';key=n[:-3] if side else n
 ru,en=names[key]
 ref=('69070-46011-B1' if side=='rh' else '69080-46011-B1' if side=='lh' else '69070 / 69080')+' (состав узла; реконструкция)'
 if side:ru+=' '+('правой' if side=='rh' else 'левой')+' сдвижной двери';en+=' '+side.upper()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-inside-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_inside_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'trim':'Рукоять, накладка и прокладка','mount':'Опорное кольцо, втулки и условная ось','context':'Существующая внутренняя панель'}[g]+' '+('правой' if side=='rh' else 'левой')+' сдвижной двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 source='body-rear-slide-doors/inner-'+side;i=existing[source];name='existing-inner-'+side;canonical[name]=source
 group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Изогнутая внутренняя рукоять · круглая накладка · опора и втулки',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_slide_inside_handles','Внутренние ручки задних сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.45,.65])
r=local('body_slide_inside_rh','Внутренняя ручка правой сдвижной двери',lambda g:g.startswith('rh-'),[-1.5,.35,.65])
l=local('body_slide_inside_lh','Внутренняя ручка левой сдвижной двери',lambda g:g.startswith('lh-'),[1.5,.35,.65])
# Handed assemblies use a separate inspection arrangement on explode.
# The lever and eight smaller components remain distinct, unobscured.
import math
for sub,side,sg in [(r,'rh',1),(l,'lh',-1)]:
 physical=[i for g in sub['groups'] if not g['id'].endswith('-context') for i in g['instances']]
 center=[sum(i['position'][k] for i in physical)/len(physical) for k in range(3)]
 right=[.65/math.hypot(.65,1.5),0,sg*1.5/math.hypot(.65,1.5)]
 layout={'lever':(0,.051),'escutcheon':(-.067,.004),'anti-rattle':(-.023,.004),'trim-spacer':(.023,.004),'mount':(.067,.004),
         'bushing':(-.067,-.044),'spindle':(-.023,-.044),'back-washer':(.023,-.044),'end-cap':(.067,-.044)}
 for i in physical:
  key=i['id'][:-3];dx,dy=layout[key]
  goal=[center[k]+right[k]*dx+(dy if k==1 else 0) for k in range(3)]
  i['explode']=[round(goal[k]-i['position'][k],7) for k in range(3)]
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-inside'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.12,.06,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · внутренние ручки сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · внутренние ручки сдвижных дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
