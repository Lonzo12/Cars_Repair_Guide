"""Register side outer stampings; same canonical windscreen and inner sill."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/side-member-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/f9b/f9b3bfc7a7d254b03f01baa9e854e482.png']
cert='Оригинальная визуальная реконструкция по каталожному рисунку EXZ10, где показаны раздельные наружные штамповки и приблизительные размеры проёма. Размеры и форма оценочные, не заводская CAD. Внутренние стойки, задняя четверть, крыша и двери добавляются отдельно.'
rows=[]
for i,side in enumerate(('rh','lh')):
 ru=['Правая','Левая'][i];en=side.upper()
 for n,t,e,oem,g in [('a-pillar',ru+' наружная передняя стойка кузова','Front body upper outer pillar '+en,['61131-46010','61132-46010'][i],'posts'),('b-pillar',ru+' наружная средняя стойка кузова','Center body outer pillar '+en,['61311-46010','61312-46010'][i],'posts'),('rocker',ru+' наружная панель порога','Outer rocker panel '+en,['61451-46010','61461-46010'][i],'rockers'),('roof-rail',ru+' наружная боковая балка крыши','Outer roof side rail '+en,['61211-46010','61212-46010'][i],'roof')]:
  rows.append((n+'-'+side,t,e,oem,g))
def pid(n):return 'body.structure.side_'+n.replace('-','_')
pos=json.loads((P/'body_side_positions.json').read_text());assert set(pos)=={n for n,*_ in rows}
rp=P/'parts.json';reg=json.loads(rp.read_text());new=[]
for n,ru,en,oem,g in rows:
 asset='public/parts/raum-5efe/body-side-'+n+'.glb';assert (P.parent.parent/asset).is_file()
 new.append(dict(id=pid(n),nameRu=ru,nameEn=en,asset=asset,variant='Toyota Raum EXZ10 2000 2WD; учебная реконструкция',oemReference=oem,dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,minimumTriangles=48))
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.side_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={i:dict(id=i,title=t,instances=[]) for i,t in [('posts','Передние и средние стойки'),('rockers','Наружные панели порогов'),('roof','Наружные балки крыши'),('existing','Существующее стекло и внутренние пороги')]}
visible=[];whole_visible=[]
for n,_,__,___,g in rows:
 sg=1 if n.endswith('rh') else -1
 exp=(sg*.20,.05,0) if g=='posts' else (sg*.22,-.09,0) if g=='rockers' else (sg*.13,.18,0)
 groups[g]['instances'].append(dict(id=n,partId=pid(n),position=pos[n],rotation=[0,0,0],explode=list(exp)));visible.append(n);whole_visible.append(n)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');old={i['id']:i for g in car['groups'] for i in g['instances']}
canonical=['body-floor/inner-side-member-rh','body-floor/inner-side-member-lh','body-cowl/windshield','body-cowl/glass-dam']
for k in canonical:
 q={j:copy.deepcopy(v) for j,v in old[k].items() if j in ('partId','position','rotation','explode')};q['id']='existing-'+k.replace('/','-');groups['existing']['instances'].append(q);visible.append(q['id'])
a=dict(id='body_side_outer',title='Наружные стойки, пороги и балки крыши Toyota Raum EXZ10',subtitle='Передние и средние стойки · открытые профили · пороги · боковые балки крыши',group='structure',description=cert+' В локальной сборке показаны уже существующие внутренние пороги и лобовое стекло — те же экземпляры переиспользуются в общей компоновке.',sources=src,direction=[1.35,.8,1.55],groups=list(groups.values()),initialVisible=visible)
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-side';car['groups']=[q for q in car['groups'] if not q['id'].startswith(prefix+'-')];car['sections']=[q for q in car['sections'] if not q['id'].startswith(prefix+'-')];car['initialVisible']=[x for x in car['initialVisible'] if not x.startswith(prefix+'/')]
sec=dict(id=prefix+'-main',title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=canonical);car['sections'].append(sec)
for g in groups.values():
 if g['id']=='existing':continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.12,-.05]});car['initialVisible'].append(uid)
 car['groups'].append(q)
car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
for k in canonical:car['physicalAliases'][prefix+'/existing-'+k.replace('/','-')]=k
car['sources']=list(dict.fromkeys(car['sources']+src));car['title']='Общая 3D-компоновка Toyota Raum (передний и боковой каркас)'
if ' · наружные стойки' not in car['subtitle']:car['subtitle']+=' · наружные стойки'
car['description']=car['description'].replace('стойки и наружные панели ещё не созданы','передние и средние наружные стойки, пороги и боковые балки крыши созданы; крыша, задняя четверть и наружные панели ещё не завершены')
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
