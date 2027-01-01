"""Register tools in an illustrative stowed layout and separate open
chock pose, reusing exactly the same physical parts, no extra bag variant."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/standard-tool-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/0ab/0abbef2bd4aa3c42b31d464d48416060.png','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=16','https://www.toyotapartsdeal.com/oem/toyota~bag~tool~09120-16030.html','https://www.toyotapartsnow.com/oem/toyota~wrench-hub-nut-box~09150-40010','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpd/large/abb308fa68d2251f189f14a81ab30eb8/6e13de682a40a5941bfcca14dcde0252.jpg','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpd/medium/dd863dc45bd7220a34c1454ce365f692/4fc68d2cba91fe3bc5186b93c5491e26.jpg','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpd/medium/5b3318bef54752354972af52a050c71e/85d835881fe10533a2e3a571124e8439.jpg','https://www.toyotapartsnow.com/resources/encry/actual-picture/tpd/medium/63dd74864d132ef0faa085da847c482f/6197ae021767f6cfa6e1470ec5768743.jpg','https://toyotadirectparts.co.uk/product/toyota-collapsible-wheel-chock/']
cert='Оригинальная учебная реконструкция штатного комплекта Toyota Raum EXZ10 по EPC 090044-B и изображениям деталей: сумка 09120-16030 с центральным ремешком, баллонный ключ 09150-40010, рожковые 99914-10810 и 99914-11214, клещи 99913-11500, отвёртка 99915-10700 и складной упор 09184-00010. Форма, габариты, материал, отдельные шарниры и положение в багажнике оценочные; показана условная укладка, способ крепления не подтверждён. Это не заводская CAD, не подтверждение посадки инструмента или грузоподъёмности упора. Проверять комплектность, пригодность и безопасное применение по VIN и руководству.'
data=json.loads((P/'standard_tools_positions.json').read_text())
def pid(n):return 'body.structure.standard_tools_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-tools-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local datum; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in data['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.standard_tools_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(k,title):return groups.setdefault(k,dict(id=k,title=title,instances=[]))
for x in data['instances']:
 n=x['id'];key,title= ('bag','Сумка с ремешком') if n=='bag' else ('wrenches','Баллонный и рожковые ключи') if n.startswith(('wheel-wrench','spanner-')) else ('pliers','Клещи и ось шарнира') if n.startswith('pliers-') else ('driver','Рукоятка и стержень отвёртки') if n.startswith('screwdriver-') else ('chock','Складной противооткатный упор')
 group(key,title)['instances'].append(dict(id=n,partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
a=dict(id='body_standard_tools',title='Штатный набор инструментов Toyota Raum EXZ10',subtitle='Сумка · ключи · клещи · отвёртка · складной упор',group='structure',description=cert,sources=src,direction=[1.4,1.2,-1.3],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances']])
# Separate open representation is just a second pose, not extra physical
# chock or alternate bag in the complete vehicle.
op=copy.deepcopy(groups['chock']);by={i['id']:i for i in data['instances']}
for i in op['instances']:
 if 'openRotation' in by[i['id']]:i['rotation']=by[i['id']]['openRotation']
b=dict(id='body_standard_chock_open',title='Складной противооткатный упор (раскрытый вид)',subtitle='Пластина · опора · распорка · две оси',group='structure',description=cert+' Раскрытая поза иллюстративная; геометрия не подтверждает фиксацию или безопасность упора.',sources=src,direction=[-1.4,.75,1.4],groups=[op],initialVisible=[i['id'] for i in op['instances']])
# Focused pouch context uses the same canonical physical tools; initial
# pose hides only the pouch so the tools are visible immediately.
pg=copy.deepcopy([g for g in a['groups'] if g['id']!='chock'])
c=dict(id='body_standard_tool_pouch',title='Содержимое штатной сумки инструментов',subtitle='Баллонный ключ · рожковые ключи · клещи · отвёртка · сумка',group='structure',description=cert,sources=src,direction=[1.1,1.6,-1.3],groups=pg,initialVisible=[i['id'] for g in pg if g['id']!='bag' for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id'] not in (a['id'],b['id'],c['id'])]+[a,b,c];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='body-standard-tools';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
sec=dict(id=prefix,title='Штатный комплект инструментов (условная укладка)',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.18,.12]})
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,b,c,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
