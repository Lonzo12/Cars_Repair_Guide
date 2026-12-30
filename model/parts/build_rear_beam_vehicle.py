"""Place the standalone rear beam at the catalogue wheelbase after datum revision.
Exact fit of a real body is not established. Rebuild the rear beam assembly and
revised tank/fuel-line assemblies first; run the geometry interference checks."""
from rear_beam_datum import *
P=Path(__file__).resolve().parent
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text())
v=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems');r=next(a for a in vd['assemblies'] if a['id']=='rear_axle_beam')
def place(v):
 prefix='rear_axle_beam'
 v['groups']=[g for g in v['groups'] if not g['id'].startswith(prefix+'__')]
 v['sections']=[s for s in v['sections'] if s['id']!=prefix]
 v['initialVisible']=[i for i in v['initialVisible'] if not i.startswith(prefix+'/')]
 sec=dict(id=prefix,title=r['title'],sourceAssembly=prefix,groupIds=[])
 for g in r['groups']:
  q=dict(id=prefix+'__'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
  for i in g['instances']:
   id=prefix+'/'+i['id'];j={**i,'id':id,'sourceAssembly':prefix,'sourceInstanceId':i['id'],'position':[round(x+y/1000,9) for x,y in zip(i['position'],REAR_ORIGIN)],'sectionExplode':[0,-.16,-.20]}
   q['instances'].append(j);v['initialVisible'].append(id)
  v['groups'].append(q)
 v['sections'].append(sec)
place(v)
u=next(a for a in vd['assemblies'] if a['id']=='underbody_fuel_exhaust');place(u)
old='Задняя балка уже доступна отдельно; её место в общей компоновке требует согласования прежней позиции бака с задней осью.'
v['description']=v['description'].replace(' '+old,'').replace('Остов кузова, задняя подвеска и тормоза,','Остов кузова, задние амортизаторы, ступицы и тормоза,')
new='Задняя неприводная балка с поперечной тягой размещена по колёсной базе 2520 мм; учебное положение бака уточнено перед задней осью, горловина сохранена у прежнего условного лючка, магистрали и огибающая балку труба выпуска перепроложены. Это не подтверждение реального кузовного зазора или хода подвески.'
if new not in v['description']:v['description']+=' '+new
if new not in u['description']:u['description']+=' '+new
u['title']='Днище Toyota Raum: выпуск, топливо и задняя балка'
u['subtitle']='Бак · выпуск · магистрали · адсорбер · задняя подвеска'
u['description']=u['description'].replace('подвеска, коробка','стойки и остальные узлы подвески, коробка')
v['subtitle']='Двигатель · АКПП · передняя подвеска и тормоза · задняя балка · выпуск · топливо'
r['description']=r['description'].replace('Общая компоновка кузова требует согласования положения прежнего учебного топливного бака с задней осью; эта сборка пока имеет собственные координаты.','Балка также размещена в общей учебной компоновке по колёсной базе 2520 мм; положение прежней модели бака и трассы скорректированы, кузовные крепления ещё не измерены.')
u['sources']=list(dict.fromkeys(u['sources']+r['sources']))
v['sources']=list(dict.fromkeys(v['sources']+r['sources']+['https://www.carjunction.com/car-detail/toyota-raum-2000-28150.html','https://ameblo.jp/jawsdesign/entry-10965447135.html']))
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
ii=[i for g in v['groups'] for i in g['instances']];print('rear added',len(ii),len(set(i['partId'] for i in ii)),len(v['initialVisible']),len(v['sections']))
