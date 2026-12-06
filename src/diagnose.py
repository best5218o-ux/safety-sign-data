# 국토안전관리원 개방 데이터 결합키·AI-Ready 진단 (data.go.kr 상세페이지 JSON-LD 기준, 수집일 2026-12-06)
import csv,json,re,glob,collections,datetime
R={(r['kind'],r['id']):r for r in csv.DictReader(open('catalog.csv',encoding='utf-8-sig'))}
out=[]
KEY={'좌표':r'위도|경도|좌표|lat|lon|lng|X좌표|Y좌표|xcrd|ycrd',
 '주소':r'주소|소재지|도로명|지번|위치',
 '행정코드':r'법정동|행정동|시군구코드|시도코드|행정구역코드|지역코드|bjd|sgg',
 '시설물번호':r'시설물번호|시설물코드|시설물ID|시설물 ?고유|FMS ?번호|관리번호|fclt.?no|시설물일련',
 '건축물대장키':r'건축물관리번호|건축물대장|PNU|필지고유|건물관리번호',
 '안전등급':r'안전등급|상태등급|등급',
 '시설물명':r'시설물명|시설명|교량명|터널명|건축물명|현장명|공사명'}
for (k,i),r in R.items():
    h=open(f'raw/detail/{k}_{i}.html',encoding='utf8',errors='ignore').read()
    m=re.search(r'application/ld\+json">(\{.*?\})</script>',h,flags=re.S)
    cols=[];freq='';basis='';lic=''
    if m:
        try:
            j=json.loads(m.group(1)); cols=[v.get('name','') for v in j.get('variableMeasured',[])]
            ap={a['name']:a['value'] for a in j.get('additionalProperty',[])}; freq=ap.get('업데이트 주기','');basis=ap.get('보유근거','');lic=j.get('license',{}).get('name','')
        except Exception as e: pass
    rows=re.search(r'전체 행</th>\s*<td[^>]*>\s*([\d,]+)',h); 
    if not rows: rows=re.search(r'전체 행\s*</[^>]+>\s*<[^>]+>\s*([\d,]+)',h)
    nxt=re.search(r'차기 등록 예정일\s*</[^>]+>\s*<[^>]+>\s*([\d-]+)',h)
    cs=' '.join(cols)
    d=dict(id=i,kind=k,title=r['title'],formats=r['formats'],updated=r['updated'],freq=freq,rows=(rows.group(1).replace(',','') if rows else ''),next=(nxt.group(1) if nxt else ''),downloads=r['downloads'],views=r['views'],ncols=len(cols),license=lic,basis=basis,cols='|'.join(cols))
    for name,pat in KEY.items(): d['k_'+name]=int(bool(re.search(pat,cs,flags=re.I)))
    out.append(d)
w=csv.DictWriter(open('diagnosis.csv','w',newline='',encoding='utf-8-sig'),fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
F=[d for d in out if d['kind']=='FILE']; T=[d for d in F if 'CSV' in d['formats']]
print('전체',len(out),'파일',len(F),'표형(CSV)',len(T),'열정보 있는 표형',sum(1 for d in T if d['ncols']))
for name in KEY: print(name, sum(d['k_'+name] for d in T), '/',len(T))
loc=[d for d in T if d['k_주소'] or d['k_좌표'] or d['k_행정코드']]
print('위치 열(주소·좌표·행정코드) 있음',len(loc)); print(' 그중 좌표',sum(d['k_좌표'] for d in loc),'행정코드',sum(d['k_행정코드'] for d in loc),'시설물번호',sum(d['k_시설물번호'] for d in loc),'건축물대장키',sum(d['k_건축물대장키'] for d in loc))
print('주소만 있고 좌표·코드·번호 없음', sum(1 for d in loc if d['k_주소'] and not(d['k_좌표'] or d['k_행정코드'] or d['k_시설물번호'] or d['k_건축물대장키'])))
print(collections.Counter(d['freq'] for d in F)); print(collections.Counter(d['license'] for d in F))
print('--- 위치열 있는 표형 데이터')
for d in sorted(loc,key=lambda d:-int(d['downloads'] or 0)): print(d['downloads'],d['rows'],d['k_좌표'],d['k_행정코드'],d['k_시설물번호'],d['k_안전등급'],d['title'],'::',d['cols'][:150])
print('--- 비표형'); 
for d in F:
    if 'CSV' not in d['formats']: print(d['formats'],d['downloads'],d['title'])
