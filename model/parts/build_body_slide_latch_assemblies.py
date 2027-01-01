"""Register original rear closure service housings with canonical door context aliases."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-lock-handle-05-1997-9705','https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/rear-door-lock-handle-17761801','https://toyotaepc.com/part/69470-46010']
cert='Оригинальная учебная реконструкция наружных корпусов передних и задних защёлок и ответных опор сдвижных дверей EXZ10. Каталог подтверждает отдельные передние/задние и правые/левые узлы. Все формы, размеры, крепления, положения и сопряжения оценочные; корпуса непрозрачные, никакие функциональные внутренние механизмы замков не реконструированы. Статическая иллюстрация, не заводская CAD и не руководство по ремонту или регулировке. Уточнять применение по номеру кузова.'
data=json.loads((P/'body_slide_latch_positions.json').read_text())
def pid(n):return 'body.structure.slide_latch_'+n.replace('-','_')
names={
 'return':('Монтажная отбортовка двери','Door edge mounting return'),
 'gasket':('Прокладка крепления корпуса','Closure housing gasket'),
 'face':('Наружная монтажная пластина защёлки','Closure exterior face plate'),
 'housing':('Непрозрачный корпус защёлки','Opaque closure service housing'),
 'striker-support':('Опорная пластина ответной скобы','Striker support plate'),
 'striker-shim':('Прокладка ответной пластины','Striker shim'),
 'striker-plate':('Наружная ответная пластина','Exterior striker plate'),
 'face-screw':('Винт крепления корпуса','Case mounting screw'),
 'face-washer':('Шайба крепления корпуса','Case mounting washer'),
 'striker-screw':('Винт крепления ответной пластины','Striker mounting screw'),
 'striker-washer':('Шайба крепления ответной пластины','Striker mounting washer'),
 'front-loop':('Условная наружная скоба передней опоры','Illustrative front striker loop'),
 'rear-loop':('Условная наружная скоба задней опоры','Illustrative rear striker loop'),
}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n in data['assets']:
 side=n[-2:] if n.endswith(('-rh','-lh')) else ''
 if side:
  key,end=n[:-3].rsplit('-',1)
  ru,en=names[key];ref=('69440-46010' if end=='front' else '69470-46010') if key.startswith('striker-') else (('69370-46010' if side=='rh' else '69380-46010') if end=='front' else ('69330-46010' if side=='rh' else '69340-46010'))
  ru+=' ('+('передний узел' if end=='front' else 'задний узел')+') '+('правой' if side=='rh' else 'левой')+' сдвижной двери';en+=' '+end+' '+side.upper()
 else:
  ru,en=names[n];ref=('69440-46010' if n=='front-loop' else '69470-46010' if n=='rear-loop' else 'Крепёж узлов по каталогу')
 ref+=' (состав узла, учебная форма)'
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/body-slide-latch-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_latch_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'front':'Передний корпус, монтажная пластина и крепёж','rear':'Задний корпус, монтажная пластина и крепёж','striker-front':'Передняя ответная пластина, скоба и крепёж','striker-rear':'Задняя ответная пластина, скоба и крепёж','context':'Существующие дверные панели, стойка и задняя четверть'}[g]+' '+('правой' if side=='rh' else 'левой')+' сдвижной двери'),instances=[]))
for x in data['instances']:
 group(x['side'],x['g'])['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for path,key in [('body-rear-slide-doors/outer-'+side,'outer'),('body-rear-slide-doors/inner-'+side,'inner'),('body-side/b-pillar-'+side,'pillar'),('body-quarter/panel-'+side,'quarter')]:
  i=existing[path];name='existing-'+key+'-'+side;canonical[name]=path
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Передний и задний корпус · ответные опоры · уплотнения и крепёж',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-')])
a=local('body_slide_latches','Передние и задние защёлки сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.45,.65])
r=local('body_slide_latch_rh','Защёлки правой сдвижной двери',lambda g:g.startswith('rh-'),[1.5,.35,.65])
l=local('body_slide_latch_lh','Защёлки левой сдвижной двери',lambda g:g.startswith('lh-'),[-1.5,.35,.65])
ends=[]
for side,s in [('rh',1),('lh',-1)]:
 for end in ('front','rear'):
  title=('Передняя' if end=='front' else 'Задняя')+' защёлка '+('правой' if side=='rh' else 'левой')+' сдвижной двери'
  sub=local('body_slide_latch_'+end+'_'+side,title,lambda g:g in (side+'-'+end,side+'-striker-'+end,side+'-context'),[-s*.85,.35,.9 if end=='front' else -.9])
  for g in sub['groups']:
   if g['id'].endswith('-context'):
    g['instances']=[i for i in g['instances'] if ('quarter' if end=='front' else 'pillar') not in i['id']]
  # Close-up exploded views use an illustrative inspection layout on the
  # camera-facing plane; each part stays individually selectable. This is
  # intentionally not a depiction of how a real locking system operates.
  import math
  physical=[i for g in sub['groups'] if not g['id'].endswith('-context') for i in g['instances']]
  center=[sum(i['position'][k] for i in physical)/len(physical) for k in range(3)]
  f=1 if end=='front' else -1
  # Perpendicular to the horizontal projection of the home view.
  right=[f*.9/math.hypot(.9,.85),0,s*.85/math.hypot(.9,.85)]
  rows=[
   ['housing-'+end+'-'+side,'face-'+end+'-'+side,'gasket-'+end+'-'+side,'return-'+end+'-'+side],
   ['face-washer-'+end+'0-'+side,'face-bolt-'+end+'0-'+side,'face-washer-'+end+'1-'+side,'face-bolt-'+end+'1-'+side],
   ['striker-support-'+end+'-'+side,'striker-shim-'+end+'-'+side,'striker-plate-'+end+'-'+side,end+'-loop-'+side],
   ['striker-washer-'+end+'0-'+side,'striker-bolt-'+end+'0-'+side,'striker-washer-'+end+'1-'+side,'striker-bolt-'+end+'1-'+side]]
  lookup={i['id']:i for i in physical}
  assert set(lookup)=={id for row in rows for id in row}
  for row,idsRow in enumerate(rows):
   for col,id in enumerate(idsRow):
    i=lookup[id];dx=(col-1.5)*.067;dy=(1.5-row)*.071
    goal=[center[k]+right[k]*dx+(dy if k==1 else 0) for k in range(3)]
    i['explode']=[round(goal[k]-i['position'][k],7) for k in range(3)]
  sub['subtitle']=('Передний' if end=='front' else 'Задний')+' корпус · ответная опора · уплотнения и крепёж'
  ends.append((sub,side,s,end))
ap=P/'assemblies.json';ad=json.loads(ap.read_text());newAssemblies=[a,r,l]+[x[0] for x in ends];ids={x['id'] for x in newAssemblies};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+newAssemblies;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-latch'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s,end in ends:
 sec=dict(id=prefix+'-'+end+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[canonical[i['id']] for g in sub['groups'] if g['id'].endswith('-context') for i in g['instances']]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.12,.06,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · защёлки сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · защёлки сдвижных дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in [*newAssemblies,car]:
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
