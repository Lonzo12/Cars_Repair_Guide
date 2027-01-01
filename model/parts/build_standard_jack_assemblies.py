"""Register reconstructed jack components, a local folded assembly and
an explicitly approximate stowage in the whole car (hidden by default)."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parent
src=['https://xparts.kbsr.co.jp/chassis/EXZ10/standard-tool-05-1997-9705','https://xparts.kbsr.co.jp/catalog/M/0ab/0abbef2bd4aa3c42b31d464d48416060.png','https://partsouq.com/en/catalog/genuine/unit?c=Toyota&cid=4&q=&ssd=%24%2AKwHR5fT_ua-LqIK73KrY7YmdvbqknZeMg_rPioCLgcbZ1snF3N3MwdjH3NDS1MWWlsGNwN_G29HV0o2Nip6ck42Hop7F2deK2cLH1dfX1taKloTDwIyQwdjFxer1-qKvx8jDwIiEmI6IwaOp0dOwyKb_5OaowMnEwZSGxYCUxpaOicjDwIOO3paSw9PVmQAAAAAVBntS%24&uid=46942&vid=0','https://baza.drom.ru/g18364346059.html','https://static.baza.drom.ru/drom/1781755308239_bulletin','https://static.baza.drom.ru/drom/1781755308213_bulletin','https://static.e92.ru/upload/file/25229/534e0044dccf5/Toyota%20Raum_1997-2003.pdf#page=16']
cert='Оригинальная статическая учебная реконструкция складного винтового домкрата 09111-46010 по EPC 090044-B, фотографиям снятого узла Raum EXZ10 2001 года и руководству 1997–2003. Штатная рукоятка 09113-52010. Каталог указывает домкрат в сборе: внутренние элементы и их геометрия, резьба и размеры оценочные, не заводская CAD. Положение инструмента в багажнике условное (перед запаской, один из вариантов сумки типа 1); точный способ фиксации не подтверждён. Не применять чертёж для изготовления, подбора или проверки грузоподъёмности; реальный домкрат устанавливать только в точках, указанных производителем; не работать под автомобилем на одном домкрате. Проверять VIN.'
data=json.loads((P/'standard_jack_positions.json').read_text())
def pid(n):return 'body.structure.standard_jack_'+n.replace('-','_')
rp=P/'parts.json';reg=json.loads(rp.read_text())
new=[dict(id=pid(n),nameRu=x['ru'],nameEn=x['en'],asset='public/parts/raum-5efe/body-jack-'+n+'.glb',variant='Toyota Raum EXZ10 1999–2002 2WD; учебная реконструкция',oemReference=x['ref'],dimensionsMm=None,origin='glTF metres, local centre; common body datum',sources=src,geometryCertainty=cert,category='structure',minimumTriangles=24) for n,x in data['assets'].items()]
reg['parts']=[p for p in reg['parts'] if not p['id'].startswith('body.structure.standard_jack_')]+new;rp.write_text(json.dumps(reg,ensure_ascii=False,indent=2)+'\n')
groups={}
def group(k,title):return groups.setdefault(k,dict(id=k,title=title,instances=[]))
for x in data['instances']:
 n=x['id'];key,title= ('arms','Штампованные рычаги') if n.startswith(('upper-','lower-')) else ('plates','Подошва и опорная головка') if n in ('base','saddle') else ('pivots','Шарниры и оси') if ('-pin-' in n or n.startswith('trunnion')) else ('screw','Ходовой винт и упорная втулка') if n in ('lead-screw','thrust-collar') else ('handle','Съёмная рукоятка')
 group(key,title)['instances'].append(dict(id=n,partId=pid(x['asset']),position=x['p'],rotation=x['r'],explode=x['ex']))
a=dict(id='body_standard_jack',title='Штатный винтовой домкрат Toyota Raum EXZ10',subtitle='Складной домкрат · рычаги · шарниры · винт · рукоятка',group='structure',description=cert,sources=src,direction=[1.1,.56,1.7],groups=list(groups.values()),initialVisible=[i['id'] for g in groups.values() for i in g['instances']])
ap=P/'assemblies.json';ad=json.loads(ap.read_text());ad['assemblies']=[v for v in ad['assemblies'] if v['id']!=a['id']]+[a];ap.write_text(json.dumps(ad,ensure_ascii=False,indent=2)+'\n')
vp=P/'vehicle_layouts.json';vd=json.loads(vp.read_text());car=next(a for a in vd['assemblies'] if a['id']=='vehicle_systems')
prefix='body-standard-jack';car['groups']=[g for g in car['groups'] if not g['id'].startswith(prefix+'-')];car['sections']=[g for g in car['sections'] if g['id']!=prefix];car['initialVisible']=[i for i in car['initialVisible'] if not i.startswith(prefix+'/')]
sec=dict(id=prefix,title='Домкрат и рукоятка (условное место хранения)',sourceAssembly=a['id'],groupIds=[]);car['sections'].append(sec)
for g in a['groups']:
 q=dict(id=prefix+'-'+g['id'],title=g['title'],instances=[]);sec['groupIds'].append(q['id'])
 for i in g['instances']:
  uid=prefix+'/'+i['id'];q['instances'].append({**i,'id':uid,'sourceAssembly':a['id'],'sourceInstanceId':i['id'],'sectionExplode':[0,.18,.12]})
 car['groups'].append(q)
car['sources']=list(dict.fromkeys(car['sources']+src))
vp.write_text(json.dumps(vd,ensure_ascii=False,separators=(',',':'))+'\n')
for x in (a,car):
 ii=[i for g in x['groups'] for i in g['instances']];print(x['id'],len(ii),len({i['partId'] for i in ii}),len(x['initialVisible']),len(x.get('sections',[])),len(x.get('physicalAliases',{})))
