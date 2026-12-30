"""Derive the first assembled engine core from the existing physical part groups.
The four component assemblies keep their independent routes and coordinates.
Placement is an estimated educational reconstruction, never factory CAD.
"""
import json
from pathlib import Path
P=Path(__file__).resolve().parent
path=P/'assemblies.json';m=json.loads(path.read_text())
by={a['id']:a for a in m['assemblies']};parts={p['id'] for p in json.loads((P/'parts.json').read_text())['parts']}
# Core datum: crank axis X, cylinder head on machined block deck Y=.204.
# Timing face visual offset X=.229 balances the pump housing face with
# existing front casting and camshaft; local positions intentionally approximate.
specs=[
 ('shortblock','Кривошипно-шатунный механизм',[0,0,0],[0,-.12,0],.60),
 ('cylinderhead','Головка блока цилиндров',[0,.204,0],[0,.33,0],.62),
 ('timing_drive','Газораспределительный механизм',[.229,0,0],[.32,.06,-.045],.59),
 ('oil_pump','Масляный насос',[.229,0,0],[-.08,-.12,.48],.58),
]
# Retain exactly one physical occurrence, preferring the unit where it is
# mounted/serviced. Repeated fasteners elsewhere still have separate identities.
aliases={}
for group in by['shortblock']['groups']:
 if group['id']=='pulleys':
  for i in group['instances']:
   source=i['id']
   if source=='front-crank-seal':canonical='oil_pump/engine.shortblock.front_crank_seal'
   elif source.startswith('secondary_bolt_'):canonical='timing_drive/aux_pulley_bolt_'+source.split('_')[-1]
   else:canonical='timing_drive/'+i['partId']
   aliases['shortblock/'+source]=canonical
aliases['oil_pump/engine.timing.oil_pump_pulley']='timing_drive/oil-pump-pulley'
aliases['oil_pump/pulley-nut']='timing_drive/engine.oilpump.pulley_nut'
# Default lightweight skin, drawn only from real parts, not a duplicate
# proxy GLB. Cover(s) or group toggle can load concealed details on demand.
overview_ids={
 'shortblock':{'cylinder-block','engine.oil.pan','engine.oil.drain_plug','engine.oil.drain_washer','rear-seal-retainer','rear-crank-seal','crankshaft','water-drain-cock',*(f'plug_{i}_{j}' for i in [1,2] for j in [1,2,3])},
 'cylinderhead':{'casting','gasket','engine.oil.head_cover','engine.oil.head_cover_gasket','engine.oil.filler_cap','engine.oil.filler_gasket',*(f'plug_seal_{i}' for i in range(1,5)),*(f'cover_nut_{i}' for i in range(1,7))},
 'timing_drive':{'cover-upper','cover-lower','cover-back','engine.shortblock.crank_pulley','engine.shortblock.crank_pulley_secondary','engine.shortblock.crank_pulley_bolt','tension-bracket',*(f'cover_bolt_{i}' for i in range(1,10)),*(f'aux_pulley_bolt_{i}' for i in range(1,5))},
 'oil_pump':{'housing','engine.shortblock.front_crank_seal','strainer-tube','strainer-cup','strainer-screen','crank-sensor'},
}
groups=[];sections=[];initial=[];allids={}
for source,title,offset,displace,scale in specs:
 section={'id':source,'title':title,'sourceAssembly':source,'groupIds':[]};sections.append(section)
 for original in by[source]['groups']:
  group={'id':source+'__'+original['id'],'title':original['title'],'instances':[]}
  for inst in original['instances']:
   id=source+'/'+inst['id']
   if id in aliases:continue
   assert inst['partId'] in parts and id not in allids
   i={**inst,'id':id,'sourceAssembly':source,'sourceInstanceId':inst['id'],'position':[round(x+y,8) for x,y in zip(inst['position'],offset)],'explode':[round(x*scale+y,8) for x,y in zip(inst['explode'],displace)],'sectionExplode':displace}
   group['instances'].append(i);allids[id]=i
   if inst['id'] in overview_ids[source]:initial.append(id)
  if group['instances']:
   groups.append(group);section['groupIds'].append(group['id'])
# Every alias points to the same physical geometry ID, not merely a duplicate name.
raw={a['id']+'/'+i['id']:i for a in by.values() if a['id'] in {s[0] for s in specs} for g in a['groups'] for i in g['instances']}
for dup,canonical in aliases.items():
 assert dup not in allids and canonical in allids,(dup,canonical)
 assert raw[dup]['partId']==allids[canonical]['partId'],(dup,canonical)
assert len(raw)==len(allids)+len(aliases)
assert len(initial)==len(set(initial)) and set(initial)<=allids.keys()
a=dict(id='engine_core',title='Двигатель 5E-FE — единая разборная сборка',subtitle='Блок · ГБЦ · ГРМ · масляный насос',group='engine_core',
 description='Единая учебная 3D-компоновка фактически созданных узлов двигателя. Внешние детали загружаются первыми, внутренние по выбору. Доступны разборка по узлам и внутри узлов, изоляция, отдельные модели. Совпадающие физические детали в КШМ, ГРМ и масляном насосе сведены к одному экземпляру. Смещения, посадочные поверхности, геометрия и сборка ориентировочные, не заводская CAD и не регламент ремонта. Стартер, генератор и остальные системы двигателя сохраняются отдельно и будут присоединены при уточнении размещения.',
 sources=list(dict.fromkeys(s for ident,*_ in specs for s in by[ident].get('sources',[]))),
 direction=[1.15,.65,1.65],groups=groups,sections=sections,initialVisible=initial,physicalAliases=aliases)
m['assemblies']=[a0 for a0 in m['assemblies'] if a0['id']!=a['id']]
# Full engine overview first, individual assemblies still independently accessible.
m['assemblies'].insert(0,a)
path.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
print('engine core',len(allids),'instances',len(set(i['partId'] for i in allids.values())),'unique',len(aliases),'deduplicated',len(initial),'initial',len(set(allids[i]['partId'] for i in initial)),'initial unique')
