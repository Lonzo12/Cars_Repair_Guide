"""One canonical washer reservoir and dual-output pump assembly."""
from pathlib import Path
import json
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=168','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=171','https://xparts.kbsr.co.jp/chassis/EXZ10/windshield-washer-03-1998-9803','https://xparts.kbsr.co.jp/catalog/M/c10/c103478cdad05f472be8d03ab4bed5ff.png','https://baza.drom.ru/novosibirsk/sell_spare_parts/bachok-omyvatelja-toyota-raum-2001-8531546010-exz10-5e-fe-g18313516650.html','https://www.origine-pieces-auto.com/en/windshield-washer-pump/6352-toyota-washer-pump.html','https://xparts.kbsr.co.jp/catalog/M/122/122eeb92558af41c51bb8ba8d234f210.png']
cert='Оригинальная учебная реконструкция EXZ10 с задним стеклоочистителем на основе руководства стр. 168, 171, EPC 850498/850244-F и фотографий. Один общий бачок 85315-46010 под левой фарой, один насос 85330-10290 с двумя противоположными выходами и тремя контактами, крепёж, передняя магистраль с двумя форсунками на капоте и начальный шланг задней магистрали до передней перегородки. Геометрия насосного корпуса, длины, размеры, трассы, посадки, точки крепления оценочные; истинная гидравлика, распайка и кинематика капота не моделируются. Не заводская CAD и не инструкция монтажа. Длинный задний шланг от передней перегородки к задней двери будет добавлен отдельно.'
data=json.loads((P/'body_washer_supply_positions.json').read_text())
def pid(n):return n if n.startswith('body.washer.') else 'body.washer.supply_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text());reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.washer.supply_') and p['id'] not in ('body.washer.pump_dual','body.washer.tank_mount_bolt')]
def addp(id,ru,en,asset,ref):
 reg['parts'].append(dict(id=id,nameRu=ru,nameEn=en,asset='public/parts/raum-5efe/'+asset,variant='Toyota Raum EXZ10 1999–2002 2WD с задним стеклоочистителем; учебная реконструкция',oemReference=ref,dimensionsMm=None,origin='glTF metres, local origin; common vehicle datum via assembly',sources=src,geometryCertainty=cert,minimumTriangles=24))
addp('body.washer.pump_dual','Общий двухвыходной насос переднего и заднего омывателей','Dual-output shared washer pump','washer-dual-pump.glb','85330-10290')
addp('body.washer.tank_mount_bolt','Болт крепления бачка омывателя','Washer reservoir mounting flange bolt','washer-tank-mount-bolt.glb','90119-06419')
for n,info in data['assets'].items():addp(pid(n),info['ru'],info['en'],'body-washer-supply-'+n+'.glb',info['ref'])
# Previous front-only pump remains an inspectable variant, not installed in
# the vehicle with a rear washer. It is not discarded or double counted.
for p in reg['parts']:
 if p['id']=='body.washer.pump_front':
  p['nameRu']='Одновыходной насос омывателя (вариант без задней щётки)'
  p['variant']='Front-only variant without rear wiper; not the pump installed in the depicted rear-wiper-equipped car'
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src[:2]))
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');existing={i['id']:i for g in car['groups'] for i in g['instances']}
groups={k:dict(id=k,title=t,instances=[]) for k,t in [('tank','Общий бачок, крышка, втулка и насос'),('front-route','Передний шланг и разветвитель'),('front-nozzles','Две форсунки капота'),('rear-route','Начальный шланг заднего омывателя'),('fasteners','Три болта бачка и клипсы'),('body-context','Существующий капот, левая фара, крыло и панель кузова')]}
for i in data['instances']:groups[i['group']]['instances'].append(dict(id=i['id'],partId=pid(i['asset']),position=i['p'],rotation=i['r'],explode=i['ex']))
aliases={}
for j,source in enumerate(['body-hood/panel','body-lamp/lh-case','body-lamp/lh-lens','body-hood/fender-lh','body-fascia/lower-cover','body-front/apron-front-lh','body-dash/panel']):
 i=existing[source];n='existing-'+str(j);aliases[n]=source;groups['body-context']['instances'].append(dict(id=n,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=i['explode']))
a=dict(id='body_washer_supply',title='Общий бачок и насос омывателей Toyota Raum EXZ10',subtitle='Один бачок · два выхода насоса · передняя магистраль · задний вывод',group='washer',description=cert,sources=src,direction=[-.7,.75,1.35],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() if not g['id'].endswith('-context') for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[x for x in ad['assemblies'] if x['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
prefix='body-washer-supply';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
sec=dict(id=prefix,title=a['title'],sourceAssembly=a['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 if g['id'].endswith('-context'):continue
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[-.1,.04,.15]})
  if g['id']!='fasteners' and i['id']!='grommet':car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
car['sources']=list(dict.fromkeys(car['sources']+src))
if ' · общий бачок и насос омывателей' not in car['subtitle']:car['subtitle']+=' · общий бачок и насос омывателей'
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for u in (a,car):
 ii=[i for g in u['groups'] for i in g['instances']];print(u['id'],len(ii),len({i['partId'] for i in ii}),len(u['initialVisible']),len(u.get('sections',[])),len(u.get('physicalAliases',{})))
