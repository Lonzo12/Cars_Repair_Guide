"""Register center lap belt in its own, mounted and rear-restraint contexts."""
from pathlib import Path
import json,copy
P=Path(__file__).resolve().parent
src=['https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=10','https://www.farpost.ru/zapchasti/%2B/%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0%2B%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8/model/toyota%2Braum/engine/5efe/?query=%D1%81%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0+%D0%B1%D0%B5%D0%B7%D0%BE%D0%BF%D0%B0%D1%81%D0%BD%D0%BE%D1%81%D1%82%D0%B8%2C+%D0%B4%D0%B2%D0%B8%D0%B3%D0%B0%D1%82%D0%B5%D0%BB%D1%8C+%D0%B2+%D1%81%D0%B1%D0%BE%D1%80%D0%B5']
cert='Оригинальная статическая учебная реконструкция центрального поясного ремня Toyota Raum EXZ10. В каталожных предложениях встречается 73350-46010-B0/C0; точная комплектация, форма, размеры, материал и позиции крепления не подтверждены. Лента, мягкая стойка отдельного замка, внешняя форма регулятора с отверстиями и широкая проушина показаны оценочно; чёрный корпус, накладки, красная кнопка, проушина стойки и условный болт переиспользованы из предыдущих визуальных сборок. Пряжка и ремень показаны расстёгнутыми; рабочие механизмы, прочность, электроника и ремонт не моделировались. Не заводская CAD, не руководство по изготовлению или установке; проверять по VIN и руководству Toyota.'
d=json.loads((P/'rear_center_lap_positions.json').read_text())
def pid(n):return 'body.structure.rear_center_lap_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.rear_center_lap_')]
for n,x in d['assets'].items():
 reg['parts'].append(dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-rear-center-lap-'+n+'.glb',variant='Toyota Raum EXZ10 SEPA ранний 2000; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local visual datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24))
for p in reg['parts']:
 if p['id'] in ('body.structure.floor_center_pan','body.structure.rear_seat_cushion_pad','body.structure.rear_seat_cushion_cover'):
  p['sources']=list(dict.fromkeys(p.get('sources',[])+src))
  extra=' Добавлены отдельные условные визуальные отверстия центрального поясного ремня; места и размеры оценочные.'
  if extra not in p['geometryCertainty']:p['geometryCertainty']+=extra
rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
titles={'lap':'Поясная лента','buckle':'Отдельный центральный замок и мягкая стойка','anchors':'Условные проушины и крепёж','tongue':'Наружный язычок-регулятор'}
groups={}
for i in d['instances']:
 n=i['asset'];partId=('body.structure.rear_belt_webbing_lower_bolt' if n=='existing-bolt' else 'body.structure.rear_belt_buckle_'+n[9:] if n.startswith('existing-') else pid(n))
 g=groups.setdefault(i['group'],dict(id=i['group'],title=titles[i['group']],instances=[]))
 g['instances'].append(dict(id='rear-center-lap-'+i['id'],partId=partId,position=i['p'],rotation=i['r'],explode=i['ex']))
def model(id,title,gs,show=None,direction=None):
 return dict(id=id,title=title,subtitle='Поясная лента · замок · регулятор · проушины',group='structure',description=cert,sources=src,direction=direction or [1.4,1.0,1.3],groups=copy.deepcopy(gs),initialVisible=show if show is not None else [i['id'] for g in gs for i in g['instances']])
a=model('body_rear_center_lap','Центральный поясной ремень Toyota Raum',list(groups.values()));subs=[a]
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(x for x in vd['assemblies'] if x['id']=='vehicle_systems');prefix='body-rear-center-lap'
car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[s for s in car['sections'] if s['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')];car['physicalAliases']={k:v for k,v in car['physicalAliases'].items() if not k.startswith(prefix+'/')}
existing={i['id']:i for g in car['groups'] for i in g['instances']}
ap=P/'assemblies.json';ad=json.loads(ap.read_text());lookup={v['id']:v for v in ad['assemblies']}
ctx=[];aliases={}
for n,uid in [('frame','body-rear-seat-cushion/rear-seat-cushion-frame'),('pad','body-rear-seat-cushion/rear-seat-cushion-pad'),('cover','body-rear-seat-cushion/rear-seat-cushion-cover'),('floor','body-floor/center-pan')]:
 i=existing[uid];key='existing-seat-'+n;aliases[key]=uid
 ctx.append(dict(id=key,partId=i['partId'],position=i['position'],rotation=i['rotation'],explode=[0,-.16 if n in ('floor','frame') else .20,.05]))
c=dict(id='seat-context',title='Подушка, каркас, тканевый чехол и пол',instances=ctx)
show=a['initialVisible']+['existing-seat-pad','existing-seat-cover']
m=model('body_rear_center_lap_mounted','Центральный поясной ремень в задней подушке',a['groups']+[c],show);subs.append(m)
sec=dict(id=prefix,title='Центральный поясной ремень',sourceAssembly=m['id'],groupIds=[],sharedInstanceIds=list(aliases.values()));car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':m['id'],'sourceInstanceId':i['id'],'sectionExplode':i['explode']});car['initialVisible'].append(uid)
 car['groups'].append(q)
for k,v in aliases.items():car['physicalAliases'][prefix+'/'+k]=v
for oldid,newid,title in [('body_rear_seat_with_buckles','body_rear_seat_with_all_buckles','Задний диван со всеми тремя замками и центральным ремнём'),('body_rear_outer_with_buckles','body_rear_restraints_complete','Все три задних ремня')]:
 old=lookup[oldid];gg=copy.deepcopy(old['groups'])
 for g in gg:g['id']='prior-'+g['id']
 subs.append(model(newid,title,a['groups']+gg,a['initialVisible']+old['initialVisible']))
ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in {x['id'] for x in subs}]+subs;ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
car['sources']=list(dict.fromkeys(car['sources']+src));vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for a in subs+[car]:
 ii=[i for g in a['groups'] for i in g['instances']];print(a['id'],len(ii),len({i['partId'] for i in ii}),len(a['initialVisible']),len(a.get('sections',[])),len(a.get('physicalAliases',{})))
