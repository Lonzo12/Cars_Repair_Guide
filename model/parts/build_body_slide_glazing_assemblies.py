"""Register original EXZ10 sliding-door glass and seals, shared body context."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=141','https://xparts.kbsr.co.jp/chassis/EXZ10/rear-door-panel-glass-05-1997-9705','https://www.drom.ru/reviews/toyota/raum/37879/','https://www.carjunction.com/car-detail/toyota-raum-2000-57229.html']
cert='Оригинальная учебная реконструкция остекления сдвижных дверей EXZ10: подвижное основное и неподвижное узкое стекло отдельно, условная толщина 3,5 мм, форма, профиль, уплотнения, центральный башмак по схеме руководства (по одному на дверь) и размеры оценочные. Статическое визуальное размещение в реконструированной дверной рамке, не заводская CAD. Ход стеклоподъёмника, герметичность, прочность стекла и заводскую комплектность не подтверждали. Применимость уточнять по VIN.'
data=json.loads((P/'body_slide_glazing_positions.json').read_text());pos=data['assets']
def pid(n):return 'body.structure.slide_glazing_'+n.replace('-','_')
rows=[('moving','Подвижное основное стекло','Movable side pane','glass',(.12,.19,0)),
 ('fixed','Неподвижное узкое заднее стекло','Fixed quarter light','glass',(.10,.18,-.10)),
 ('main-run','Передний и верхний П-образный ворсовый уплотнитель','Front upper window run','runs',(-.09,.12,.03)),
 ('division-run','Ворсовый вкладыш направляющей разделительной планки','Division guide insert','runs',(-.075,.14,-.055)),
 ('fixed-gasket','Контурный уплотнитель неподвижного стекла','Fixed quarter glazing gasket','runs',(-.075,.12,-.08)),
 ('outer-belt','Наружный поясной молдинг','Outer belt moulding','belt',(.08,.025,0)),
 ('inner-belt','Внутренний поясной уплотнитель','Inner belt seal','belt',(-.09,.025,0)),
 ('door-seal','Условный полый контурный уплотнитель','Hollow perimeter weatherstrip','runs',(-.15,-.055,0))]
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[];groups={}
def group(side,g):
 return groups.setdefault(side+'-'+g,dict(id=side+'-'+g,title=({'glass':'Подвижное и неподвижное стекло','runs':'Ворсовые и контурные уплотнители','belt':'Поясные молдинги','shoes':'Башмаки и вкладыши стекла','context':'Существующие штамповки, рамка и направляющие'}[g]+' '+('правой' if side=='rh' else 'левой')+' двери'),instances=[]))
def part(n,ru,en,ref):
 asset='public/parts/raum-5efe/body-slide-glass-'+n+'.glb';assert (P.parent.parent/asset).exists()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src+(['https://xparts.kbsr.co.jp/catalog/M/98d/98d3a3da9b688c34a73038e477271da3.png'] if n.startswith('door-seal-') else []),geometryCertainty=cert+(' Отдельно: EPC 670673-G показывает 67871/67872-46010 как нижнюю полосу; условный полный контур сохраняется без присвоения этого номера.' if n.startswith('door-seal-') else ''),minimumTriangles=24 if n=='shoe-pad' else 48))
for side,s,ru in [('rh',1,'правой'),('lh',-1,'левой')]:
 for key,title,en,g,ex in rows:
  n=key+'-'+side
  ref={'moving':('68103-46020 / 68103-46030' if s>0 else '68104-46020 / 68104-46030'),'fixed':('68123-46020 / 68123-46030' if s>0 else '68124-46020 / 68124-46030'),'main-run':('68142 / 68152 (вариант уточнять)'), 'division-run':'Состав направляющей (реконструкция)','fixed-gasket':'Состав неподвижного стекла (реконструкция)','outer-belt':'Поясная накладка (вариант по VIN)','inner-belt':'Поясной уплотнитель (вариант по VIN)','door-seal':'Условный контурный уплотнитель; точный OEM не подтверждён'}[key]
  part(n,title+' '+ru+' сдвижной двери',en+' '+side.upper(),ref)
  group(side,g)['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=[s*ex[0],ex[1],ex[2]]))
for n,ru,en in [('shoe','Монтажный башмак подвижного стекла с проушиной','Lower glass mounting shoe'),('shoe-pad','Эластичная подкладка башмака стекла','Glass shoe elastomer insert')]:part(n,ru,en,'68103 / 68104 (состав узла, учебная реконструкция)')
for x in data['shared']:group(x['side'],'shoes')['instances'].append(dict(id=x['id'],partId=pid(x['name']),position=x['p'],rotation=x['rot'],explode=x['ex']))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.slide_glazing_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']};canonical={}
for side in ('rh','lh'):
 for key in ('outer','inner','window-frame','belt-reinf','division','front-guide','rear-guide'):
  id='body-rear-slide-doors/'+key+'-'+side;i=existing[id];name='existing-'+key+'-'+side;canonical[name]=id
  group(side,'context')['instances'].append(dict(id=name,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
def local(id,title,pick,direction):
 gg=copy.deepcopy([g for g in groups.values() if pick(g['id'])])
 return dict(id=id,title=title,subtitle='Подвижное и неподвижное стекло · уплотнители · поясные молдинги · башмаки',group='structure',description=cert,sources=src,direction=direction,groups=gg,initialVisible=[i['id'] for g in gg for i in g['instances'] if not i['id'].startswith('existing-') or 'window-frame' in i['id'] or 'division' in i['id']])
a=local('body_slide_glazing','Остекление задних сдвижных дверей Toyota Raum EXZ10',lambda g:True,[1.5,.5,.8])
r=local('body_slide_glazing_rh','Остекление правой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('rh-'),[1.5,.35,.55]);l=local('body_slide_glazing_lh','Остекление левой сдвижной двери Toyota Raum EXZ10',lambda g:g.startswith('lh-'),[-1.5,.35,.55])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ids={x['id'] for x in [a,r,l]};ad['assemblies']=[x for x in ad['assemblies'] if x['id'] not in ids]+[a,r,l];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-slide-glass';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if not g['id'].startswith(prefix+'-')];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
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
if ' · остекление сдвижных дверей' not in car['subtitle']:car['subtitle']+=' · остекление сдвижных дверей'
car['description']=car['description'].replace('стекло и стеклоподъёмники сдвижных дверей','стеклоподъёмники сдвижных дверей')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,r,l,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
