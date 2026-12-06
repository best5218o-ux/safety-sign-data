# 오픈API 23종 출력 항목 전수 표 — fetch_api_spec.py 결과(api_spec.json, 포털형) + 상세 화면의 swaggerJson(게이트웨이형)
import re, json, glob, os, csv
spec=json.load(open('api_spec.json',encoding='utf-8'))
ops=[]
for x in spec:
    ops.append(dict(id=x['id'],title=x['title'].split('|')[0].strip(),op=x['op'],kind='포털형',url=x['url'],
      req=[(r[1],r[0],r[4] if len(r)>4 else '') for r in x['req'] if len(r)>1],
      res=[(r[1],r[0],r[4] if len(r)>4 else '') for r in x['res'] if len(r)>1],max_rows=x['max_rows']))
for f in sorted(glob.glob('raw/detail/API_*.html')):
    t=open(f,encoding='utf-8').read(); pid=os.path.basename(f)[4:-5]
    m=re.search(r'const swaggerJson = `(.*?)`;',t,re.S)
    if not m or not m.group(1).strip(): continue
    sj=json.loads(m.group(1)); title=sj['info']['title']; defs=sj.get('definitions',{})
    def flat(name,depth=0):
        d=defs.get(name,{}); out=[]
        for k,v in d.get('properties',{}).items():
            if '$ref' in v and depth<4:
                out+=flat(v['$ref'].split('/')[-1],depth+1)
            elif v.get('type')=='array' and '$ref' in v.get('items',{}) and depth<4:
                out+=flat(v['items']['$ref'].split('/')[-1],depth+1)
            else: out.append((k,v.get('description',''),str(v.get('example',''))))
        return out
    vos=sj.get('swaggerOprtinVOs') or []
    if vos:
        def leaves(lst):
            o=[]
            for q in lst:
                if q.get('subParam'): o+=leaves(q['subParam'])
                elif q['paramtrNm'] not in ('header','body','items','item'): o.append((q['paramtrNm'].strip(),q.get('paramtrDc',''),str(q.get('paramtrBassValue',''))))
            return o
        for v in vos:
            res=[r for r in leaves(v.get('resList',[])) if r[0] not in ('resultCode','resultMsg','numOfRows','pageNo','totalCount')]
            ops.append(dict(id=pid,title=title,op=v.get('oprtinNm',''),kind='게이트웨이형',url=v.get('oprtinUrl',''),
              req=[(q['paramtrNm'],q.get('paramtrDc',''),str(q.get('paramtrBassValue',''))) for q in v.get('reqList',[])],res=res,max_rows=''))
    seen={o['op'] for o in ops if o['id']==pid}
    for p,pv in sj['paths'].items():
        g=pv.get('get') or pv.get('post') or {}
        if g.get('summary',p) in seen: continue
        params=pv.get('parameters') or g.get('parameters') or []
        res=[]
        s=g.get('responses',{}).get('200',{}).get('schema',{})
        for k,v in s.get('properties',{}).items():
            if '$ref' in v: res+=flat(v['$ref'].split('/')[-1])
        if not res:
            for dn in defs:
                if dn.endswith('_item') and dn.startswith(p.strip('/').split('/')[-1]): res+=flat(dn)
        ops.append(dict(id=pid,title=title,op=g.get('summary',p),kind='게이트웨이형',url='https://'+sj.get('host','')+p,
          req=[(q['name'],q.get('description',''),str(q.get('example',''))) for q in params],res=res,max_rows=''))
NUM=re.compile(r'brgCd|facil_?no|^fcltyNo|brgCd|arNo|bridge.?(cd|code)|시설물번호|건축물번호|교량코드',re.I)
ADR=re.compile(r'addr|주소|소재지|위치|PSTN|loc',re.I)
CRD=re.compile(r'gis|lat|lon|위도|경도|좌표|xcrd|ycrd|^x$|^y$|crd',re.I)
GRD=re.compile(r'grade|등급',re.I); LIM=re.compile(r'사용제한|사용금지|use_?lmt|주민|공지',re.I)
rows=[]
for o in ops:
    names=[f'{a} {b}' for a,b,c in o['res']]
    def has(rx): return [a for a,b,c in o['res'] if rx.search(a) or rx.search(b)]
    num=[a for a,b,c in o['res'] if NUM.search(a) or NUM.search(b)]
    adr=has(ADR); crd=[a for a,b,c in o['res'] if (CRD.search(a) or CRD.search(b)) and '경도' not in b.replace('위도','') or ('위도' in b or 'GIS' in b.upper())]
    crd=[a for a,b,c in o['res'] if re.search(r'gis|lat|lon|위도|경도|좌표|crd',a+b,re.I) and '반발' not in b and '경도값' not in b]
    ex=[f"{a}={c}" for a,b,c in o['res'] if a in crd and c]
    reqf=[a for a,b,c in o['req'] if a.lower() not in ('servicekey','numofrows','pageno','type','resulttype','datatype')]
    rows.append(dict(API=o['id'],서비스=o['title'],기능=o['op'],형=o['kind'],출력항목수=len(o['res']),
      번호=';'.join(num),주소=';'.join(adr),좌표=';'.join(crd),좌표예시=' / '.join(ex),
      등급=';'.join(has(GRD)),사용제한=';'.join(has(LIM)),요청조건=';'.join(reqf),페이지한도=o['max_rows'],요청주소=o['url']))
with open('api_spec_table.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(ops,open('api_ops_full.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
ids=sorted(set(r['API'] for r in rows))
print('APIs',len(ids),'ops',len(rows))
for r in rows: print(r['API'],r['기능'][:28],'|n',r['번호'],'|a',r['주소'][:30],'|c',r['좌표'],'|ex',r['좌표예시'][:70],'|g',r['등급'],'|L',r['사용제한'],'|q',r['요청조건'][:60],'|max',r['페이지한도'])
