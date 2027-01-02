"""Register the reinforcement and actual same-OEM reused bolt."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://www.megazip.ru/zapchasti-dlya-avtomobilej/toyota/raum-38358/exz10-55275/exz10-ahsxk-912729/instrument-panel-glove-compartment-17761772','https://storage.megazip.ru/catalog/M/226/226757d606a984b755ae28d1bcf269f4.png','https://xparts.kbsr.co.jp/chassis/EXZ10/instrument-panel-glove-compartment-05-1997-9705','https://partsouq.com/en/catalog/toyota/diagram/JP/1999/RAUM/EXZ15-AHSSK/catalog/146110/category/3/diagram/5501/illustration/550637D']
cert='Оригинальная учебная реконструкция по EPC 550637-D: ступенчатая поперечина 55330-46010 с торцевыми пластинами, приварными лапками и настоящими отверстиями; две разные открытые стойки 55306-46010 и 55307-46010, угловой кронштейн 55381-46010, фланцевая гайка 90179-08040, закладная пружинная гайка 90183-05094. Болт 90105-08120 переиспользован из каталога усилителя бампера как тот же OEM, экземпляры не совпадают физически. Форма сечения, толщина, размеры, координаты и количество части крепежа условны. Привязка к ранее реконструированным щиту, рулевой колонке и кронштейну пола — учебное расположение, не подтверждённая заводская посадка; соединение с рулевой колонкой, точки кузовного крепления и момент затяжки не установлены. Не заводская CAD; сверять по VIN.'
d=json.loads((P/'instrument_reinforcement_positions.json').read_text())
pid=lambda n:'body.structure.instrument_reinforcement_'+n.replace('-','_') if n!='existing-bolt' else 'body.structure.fascia_beam_bolt'
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.instrument_reinforcement_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-instrument-reinforcement-'+n+'.glb',variant='Toyota Raum EXZ10 RHD 1997–2003; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=48))
for p in reg['parts']:
 if p['id']==pid('existing-bolt'):
  assert p['oemReference']=='90105-08120'
  p['nameRu']='Болт крепления усилителя (бампер и каркас торпедо)'
  p['nameEn']='Reinforcement mounting bolt (bumper and instrument panel)'
  p['geometryCertainty']=p['geometryCertainty'].split(' Тот же каталожный номер')[0]+' Тот же каталожный номер применён в EPC 550637-D (каркас торпедо), поэтому используются новые физические экземпляры существующей модели.'
  p['sources']=list(dict.fromkeys(p['sources']+src))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'beam':'Стальная поперечина с лапками','braces':'Две вертикальные стойки и кронштейн','fasteners':'Болты, гайки и закладная гайка'}
groups={}
for i in d['instances']:
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
def make(id,title,gs,show,direction=[1.25,1.7,-2.5]):
 return dict(id=id,title=title,subtitle='Поперечина · открытые стойки · крепёж',group='structure',description=cert,sources=src,direction=direction,groups=copy.deepcopy(gs),initialVisible=show)
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-instrument-reinforcement'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
aliases={}
def context(gid,title,uids,ex):
 items=[]
 for uid in uids:
  i=existing[uid];key='existing-'+uid.replace('/','-');aliases[key]=uid
  items.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=ex))
 return dict(id=gid,title=title,instances=items)
floor=context('floor','Прежний кронштейн пола (учебный ориентир)',['body-floor/instrument-brace-bracket'],[0,-.13,0])
steer=context('steering','Прежние опоры правой рулевой колонки',['steering-column/upper-bracket','steering-column/dash-support','steering-column/column-tube'],[0,0,-.23])
fire=context('firewall','Щит передка',['body-dash/panel'],[0,0,.22])
dash=context('dash','Торпедо и бардачок',['body-instrument-panel/main','body-glove-compartment/door'],[0,.18,-.20])
gs=list(groups.values());vis=[i['id'] for g in gs for i in g['instances']]
a=make('body_instrument_reinforcement','Металлический каркас приборной панели Toyota Raum',gs,vis)
b=make('body_instrument_reinforcement_mounted','Каркас торпедо рядом с щитом и рулевой колонкой',gs+[floor,steer,fire,dash],vis+[i['id'] for g in (floor,steer) for i in g['instances']])
sec=dict(id=prefix,title='Металлический каркас торпедо',sourceAssembly=b['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in gs:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':b['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']})
  if g['id']!='fasteners':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {a['id'],b['id']}]+[a,b];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in [a,b,car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
