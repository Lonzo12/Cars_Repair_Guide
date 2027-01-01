"""Register exactly 12 EPC side trim retainers with four updated parents."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
d=json.loads((P/'body_deck_mount_positions.json').read_text())
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/deck-board-deck-trim-cover-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/861/8617384708f0722565c9ed0b7cc377fe.png','https://www.toyotapartsdeal.com/oem/toyota~clip~for~roof~side~inner~garnish~90468-05077.html','https://www.nengun.com/oem/toyota/90468-05077']
cert='Учебная реконструкция креплений боковой обшивки EXZ10 по EPC 640245-B: четыре клипсы 90467-10161 и две 90468-05077 на каждую сторону. Для второй клипсы форма восстановлена по опубликованному фото; размеры, точные позиции, условные посадочные пластины и геометрия защёлки оценочные. Не заводская CAD, проверять VIN и фактический крепёж. В варианте с динамиками винты 90168-40108 для варианта без динамиков не добавлены.'
pid='body.structure.deck_mount_black_retainer'
rp=P/'parts.json';r=json.loads(rp.read_text());r['parts']=[p for p in r['parts'] if p['id']!=pid]
r['parts'].append(dict(id=pid,nameRu='Чёрная клипса боковой облицовки багажника',nameEn='Black tapered deck side trim spring retainer',asset='public/parts/raum-5efe/body-deck-mount-black-retainer.glb',variant='Toyota Raum EXZ10 1999–2003 2WD; учебная реконструкция',oemReference='90468-05077',dimensionsMm=None,origin='glTF metres; clip axis local +X',category='structure',sources=src,geometryCertainty=cert,minimumTriangles=24))
vp=P/'vehicle_layouts.json';v=json.loads(vp.read_text());c=next(a for a in v['assemblies'] if a['id']=='vehicle_systems')
old={i['id']:i for g in c['groups'] for i in g['instances']}
parents={old[id]['partId'] for id in ['body-deck-side/board-rh','body-deck-side/board-lh','body-quarter/panel-rh','body-quarter/panel-lh']}
for p in r['parts']:
 if p['id'] in parents:
  tail=' Добавлены условные интегральные монтажные носители и сквозные отверстия клипс; прежняя геометрия и её положение сохранены.'
  if tail.strip() not in p['geometryCertainty']:p['geometryCertainty']+=tail
  p['sources']=list(dict.fromkeys(p['sources']+src))
rp.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
ap=P/'assemblies.json';a=json.loads(ap.read_text());local=next(g for g in a['assemblies'] if g['id']=='body_deck_side')
local['groups']=[g for g in local['groups'] if g['id']!='retainers']
local['groups'].insert(2,dict(id='retainers',title='Двенадцать съёмных клипс',instances=d['instances']))
local['initialVisible']=[i for i in local['initialVisible'] if not i.startswith(('white-','black-'))]+[i['id'] for i in d['instances']]
local['subtitle']='Две боковые панели · шесть съёмных крышек · 12 клипс · открытые решётки динамиков'
local['description']+= ' '+cert if cert not in local['description'] else ''
local['sources']=list(dict.fromkeys(local['sources']+src));ap.write_text(json.dumps(a,ensure_ascii=False,indent=2)+'\n')
prefix='body-deck-side';gid=prefix+'-retainers';c['groups']=[g for g in c['groups'] if g['id']!=gid]
sec=next(x for x in c['sections'] if x['id']==prefix)
sec['groupIds']=[i for i in sec['groupIds'] if i!=gid]+[gid]
g=dict(id=gid,title='Двенадцать съёмных клипс боковых панелей',instances=[{**i,'id':prefix+'/'+i['id'],'sourceAssembly':local['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.04,.16]} for i in d['instances']]);c['groups'].append(g)
c['initialVisible']=[i for i in c['initialVisible'] if not i.startswith((prefix+'/white-',prefix+'/black-'))]+[i['id'] for i in g['instances']]
c['sources']=list(dict.fromkeys(c['sources']+src))
vp.write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (local,c):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len(set(i['partId'] for i in ii)),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
