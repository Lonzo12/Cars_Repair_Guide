"""Register the 2000 EXZ10 glovebox, canonical mounted assembly and
separate detached inspection pose. No physical double counting of the moving parts."""
from pathlib import Path
import json,copy,math
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772','https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5501/illustration/550637D','https://greenparts.ru/carparts/view?id=12798995299','https://www.picknbuy24.com/photo/00/00/89/66/05/02_l3.jpg']
cert='Оригинальная учебная реконструкция по EPC 550637-D и фото оригинальной дверцы 55550-46010-B1 спереди и сзади: закруглённая передняя панель, небольшая утопленная ручка, глубокий открытый лоток с рёбрами и две пары ушек. Серый цвет Type F условный. Размеры, крепления, профиль штифтов и упоров, ход и фиксация не измерены. Дверца с внутренним лотком и видимыми элементами ручки — одна каталожная сборка, оси 55574-10010 (2 шт.), штифт 55562-10010, кронштейн 55378-46010 и два эластичных упора 90541-05080 отдельно. Замок и ответная часть 55560/55561 в нижнем боксе варианта B на другой иллюстрации не смешаны с этой дверцей. Модель не заводская CAD, не подтверждает точную посадку, работу замка или инструкцию по монтажу. Сверять по VIN.'
d=json.loads((P/'glove_compartment_positions.json').read_text());pid=lambda n:'body.structure.glove_compartment_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.glove_compartment_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-glove-compartment-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 07.1999+, SEPA Type F (оценка); учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
# Update prior shell metadata to describe the verified photographic re-fit,
# not a newly counted model. The two older bezels are byte-exact.
for p in reg['parts']:
 if p['id']=='body.structure.instrument_panel_main':
  p['geometryCertainty']=p['geometryCertainty'].replace('Приборы, магнитола, дефлекторы, воздуховоды, ящик, подушка и нижние накладки будут добавлены отдельно.','Проём бардачка уточнён по фото снятой детали 55550-46010-B1; приборы, магнитола, дефлекторы, воздуховоды, подушка и нижние накладки добавляются отдельно.')
  p['sources']=list(dict.fromkeys(p['sources']+[src[3]]))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'door':'Дверца и лоток в сборе','hinges':'Две оси и эластичные упоры','latch':'Штифт и кронштейн замка'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,desc=cert,direction=[1.15,1.50,-2.25]):
 return dict(id=id,title=title,subtitle='Левый пассажирский бардачок · полый лоток · оси и фиксатор',group='structure',description=desc,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-glove-compartment'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
dash=context('dash','Торпедо и рамки',['body-instrument-panel/main','body-instrument-panel/meter-bezel','body-instrument-panel/radio-bezel'],[0,.23,.16])
gs=list(groups.values());vis=[i['id'] for g in gs for i in g['instances']]
a=make('body_glove_compartment','Бардачок Toyota Raum EXZ10: детали и полость',gs,vis,direction=[-1.0,1.8,2.4])
b=make('body_glove_compartment_mounted','Бардачок в приборной панели Toyota Raum',gs+[dash],['door']+[i['id'] for i in dash['instances']],direction=[.4,1.8,-2.4])
# Separate inspection pose of the removed assembly. Rotation and translation
# are deliberate display transforms, not an animation of real hinge travel.
angle=-math.radians(48);center=[x/1000 for x in d['hingeAxisMm']]
opened=copy.deepcopy(gs)
for g in opened:
 for i in g['instances']:
  if i['id'] not in ('door','link-pin','hinge-1','hinge-2'):continue
  x,y,z=i['position'];y-=center[0];z-=center[1]
  i['position']=[x,center[0]+math.cos(angle)*y-math.sin(angle)*z-.08,center[1]+math.sin(angle)*y+math.cos(angle)*z-.24];i['rotation']=[angle,0,0]
c=make('body_glove_compartment_detached','Снятый бардачок: осмотр внутреннего лотка',opened+[dash],['door']+[i['id'] for i in dash['instances']],desc=cert+' Отдельная условная поза снятой детали: дверца сдвинута от панели и повернута для осмотра лотка. Не показано движение при штатном открытии; траектория и реальный ход не проверены.',direction=[.7,2.1,-2.4])
sec=dict(id=prefix,title='Бардачок и крепления',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if i['id']=='door':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id'],c['id'],'body_glove_compartment_open'}]+[a,b,c];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,c,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
