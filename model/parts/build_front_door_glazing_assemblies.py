import copy,json
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/front-door-panel-glass-05-1997-9705','https://xparts.kbsr.co.jp/chassis/EXZ10/side-moulding-05-1997-9705','https://toyota.jp/ucar/catalog/brand-TOYOTA/car-RAUM/199908/1006108/','https://www.megazip.net/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahssk-912732/front-door-panel-glass-17761792']
cert='Оригинальная учебная реконструкция бокового остекления EXZ10, форма, толщина (условно 4 мм), уплотнения и размеры оценочные. Проверено статическое геометрическое размещение в реконструированной двери; ход стеклоподъёмника, прочность, герметичность и заводская комплектность не подтверждены. Точную комплектацию проверять по номеру кузова.'
data=json.loads((P/'front_door_glazing_positions.json').read_text());pos=data['assets']
def pid(n):return 'body.structure.door_glazing_'+n.replace('-','_')
rows=[('pane','Боковое опускное стекло','Tempered side window glass','glass'),('run','П-образный ворсовый уплотнитель-направляющая стекла','Open U-section glass run','weatherstrips'),('outer-belt','Наружный поясной молдинг стекла','Outer belt moulding','belt'),('inner-belt','Внутренний поясной уплотнитель стекла','Inner belt weatherstrip','belt'),('door-seal','Полый непрерывный уплотнитель двери','Hollow door weatherstrip','weatherstrips')]
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[];groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'glass':'Боковое стекло','weatherstrips':'Контурные уплотнители','belt':'Поясные молдинги и уплотнители','shoes':'Монтажные башмаки стекла','context':'Существующая рамка, панели и направляющие'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
def part(n,ru,en,ref):
 asset='public/parts/raum-5efe/body-door-glass-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=24 if n=='shoe-pad' else 48))
for side,s,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g in rows:
  n=key+'-'+side
  ref={
   'pane':('68101-46020 / 68101-46030' if s>0 else '68102-46020 / 68102-46030'),
   'run':('68141-46010' if s>0 else '68151-46010'),
   'outer-belt':('75710-46010 / 75710-46011' if s>0 else '75720-46010 / 75720-46011'),
   'inner-belt':('68172-46011 (каталожная позиция 68171/68172)' if s>0 else '68172 (каталожная позиция, вариант уточнять)'),
   'door-seal':('67861-46010' if s>0 else '67862-46010')}[key]
  part(n,title+' '+ru+' передней двери',en+' '+side.upper(),ref)
  ex={'pane':(s*.12,.18,0),'run':(-s*.06,.13,0),'outer-belt':(s*.085,.015,0),'inner-belt':(-s*.10,.015,0),'door-seal':(-s*.15,-.045,0)}[key]
  group(side,g)['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=list(ex)))
for n,ru,en in [('shoe','Монтажный башмак опускного стекла с проушиной','Lower glass mounting shoe'),('shoe-pad','Эластичная подкладка монтажного башмака стекла','Glass shoe setting pad')]:
 part(n,ru,en,'68101 / 68102 (состав узла стекла, оценочная реконструкция)')
for x in data['shared']:
 group(x['side'],'shoes')['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
assert set(pos)=={p['id'].removeprefix('body.structure.door_glazing_').replace('_','-') for p in new}
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.door_glazing_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
canonical={}
for side in ('rh','lh'):
 for key in ('outer','inner','window-frame','belt-reinf','front-guide','rear-guide'):
  id='body-front-doors/'+key+'-'+side;i=existing[id];name='existing-'+key+'-'+side;canonical[name]=id
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Опускное стекло · уплотнители · поясные молдинги · башмаки',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-') or 'window-frame' in i['id'] or 'belt-reinf' in i['id']])
a=local('body_front_door_glazing','Остекление передних дверей Toyota Raum EXZ10',lambda g:True,[1.5,.5,.8])
r=local('body_front_door_glazing_rh','Остекление правой передней двери',lambda g:g.startswith('rh-'),[1.5,.35,.55]);l=local('body_front_door_glazing_lh','Остекление левой передней двери',lambda g:g.startswith('lh-'),[-1.5,.35,.55])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-door-glass';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for sub,side,s in [(r,'rh',1),(l,'lh',-1)]:
 sec=dict(id=prefix+'-'+side,title=sub['title'],sourceAssembly=sub['id'],groupIds=[],sharedInstanceIds=[v for k,v in canonical.items() if k.endswith('-'+side)]);car['sections'].append(sec)
 for g in sub['groups']:
  if g['id'].endswith('-context'):continue
  q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':sub['id'],'sourceInstanceId':i['id'],'sectionExplode':[s*.16,.08,0]});car['initialVisible'].append(uid)
  car['groups'].append(q)
for k,v in canonical.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · остекление передних дверей' not in car['subtitle']:car['subtitle']+=' · остекление передних дверей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
