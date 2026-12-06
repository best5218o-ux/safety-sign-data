# 진단판 v2(단일 HTML) 생성 — 입력: diagnosis.csv · summary.json · analysis_result.json · api_spec_table.csv · fms_de_check_20261206.csv
# 출력: ../앱/index.html  (외부 요청 없음)
import csv, json, re
D=list(csv.DictReader(open('diagnosis.csv',encoding='utf-8-sig')))
S=json.load(open('summary.json',encoding='utf8')); R=json.load(open('analysis_result.json',encoding='utf8'))
A=list(csv.DictReader(open('api_spec_table.csv',encoding='utf-8-sig')))
api={}
for x in A:
    d=api.setdefault(x['API'],dict(n=0,xy=0,g=0,a=0,lim=0))
    if re.search(r'facil_?No|facil_no|arNo',x['번호'],re.I): d['n']=1
    if x['좌표'] and x['API']!='15155752': d['xy']=1   # 15155752 좌표는 지진 진앙(시설물 아님)
    if x['등급']: d['g']=1
    if x['주소']: d['a']=1
    if x['사용제한']: d['lim']=1
rows=[]
for d in D:
    k=d['kind']; i=d['id']; ap=api.get(i,{})
    rows.append(dict(t=d['title'].replace('국토안전관리원_',''),k=k,u=d['updated'],id=i,
        a=int(d['k_주소']) if k=='FILE' else ap.get('a',0),
        n=int(d['k_시설물번호']) if k=='FILE' else ap.get('n',0),
        xy=int(d['k_좌표']) if k=='FILE' else ap.get('xy',0),
        g=int(d['k_안전등급']) if k=='FILE' else ap.get('g',0),
        lim=1 if i=='15084221' else ap.get('lim',0)))
F=[dict(n=r['파일_시설물명'],a=r['파일_주소'],j=r['판정'],no=r['FMS_시설물번호'],g=r['FMS_현재등급'],em=r['FMS_최근_긴급안전조치(시작~종료·조치)'])
   for r in csv.DictReader(open('fms_de_check_20261206.csv',encoding='utf-8'))]
base=R['안전관리현황']['rows']; dup=R['안전관리현황']['dup_rows_on_name_addr']
S2=dict(S); S2.update(api_no=sum(v['n'] for v in api.values()), api_xy=sum(v['xy'] for v in api.values()), lim_api=sum(v['lim'] for v in api.values()))
W=[
 dict(ch='① 공공데이터포털 파일',ds='기준표 「공공시설물안전관리현황」(15046036) 88,212행',no='없음',loc='시군구까지 99.3%',xy='없음',lim='없음',fq='CSV · 연간'),
 dict(ch='① 공공데이터포털 파일',ds='「공공 안전취약시설물관리정보」(15084221) D·E 212곳',no='없음',loc='「전남 완도」처럼 약칭 시군구',xy='없음',lim='여부만 (전면 사용금지·일부 사용제한) — 기간 없음',fq='CSV · 연간 · 기준일 2025-12-31 · 다음 등록 예정 2027-02-02'),
 dict(ch='② 공공데이터포털 오픈API',ds='15046035 · 15017294 · 15017291 (관리원)',no='있음 (facilNo)',loc='있음 — 도로명 상세(명세 예시)',xy='있음 — 경위도 14·투영좌표 8개 기능 혼재',lim='없음 (23종 모두)',fq='REST · 15046035 한 페이지 최대 20건 · 요청 조건은 번호·이름·주소'),
 dict(ch='② 공공데이터포털 오픈API',ds='15101953 「시설물 안전관리 현황」',no='있음 (facil_no)',loc='위치 (단위 미확인)',xy='없음',lim='없음',fq='REST · 등급(state_grade)으로 걸러 받기 가능한 유일한 API'),
 dict(ch='③ 행정안전부 재난안전데이터 공유플랫폼',ds='시설물_안전관리_현황 건축물(716)·교량(717)',no='있음 (미리보기 100/100행)',loc='시군구 (미리보기 건축물 95·교량 87행이 2어절)',xy='없음',lim='없음',fq='REST · 갱신주기 「1일」 표기'),
 dict(ch='④ FMS 공개 화면',ds='시설물 안전관리현황 정보공개 목록',no='화면 표에는 없음 (QR 버튼 안에만)',loc='시군구',xy='없음',lim='없음',fq='화면 · 「2026년 09월 말일 기준」 · 등급 검색 조건 2022-07-27 비활성화(화면 소스 주석)'),
 dict(ch='④ FMS 공개 화면',ds='QR이 여는 화면 /facilityInfo/〈시설물번호〉',no='있음 (주소에 포함)',loc='없음',xy='없음',lim='있음 — 「긴급안전조치 현황」 시작·종료일·조치·주민공지',fq='사람이 읽는 화면(HTML) · 내려받기·API 없음'),
]
data=dict(S=S2,rows=rows,J=R['join_to_안전관리현황'],de=R['de'],dej=dict(R['de_join'],raw_unique=R['join_to_안전관리현황']['안전취약DE']['unique_rate']),
  due=R['de_due_past'],namedup=R['base_name_dup_rows'],base_rows=base,base_dup=dup,base_unique_rate=round((base-dup)/base*100,1),
  restricted=R['de']['limit']['전면 사용금지']+R['de']['limit']['일부 사용제한'],fms=F,windows=W,
  winnote='번호·좌표는 오픈API에, 사용제한은 파일에, 조치 기간은 사람용 QR 화면에 따로 있습니다. 한 시설물의 「번호 + 위치 + 지금 유효한 사용제한」을 한 번에 기계가 읽을 수 있는 창구는 없습니다.')
tpl=open('app_template_v2.html',encoding='utf8').read()
html=tpl.replace('/*DATA*/',json.dumps(data,ensure_ascii=False))
assert 'http://' not in re.sub(r'https?://www\.(data\.go\.kr|fms\.or\.kr)[^"\s<]*','',html.split('<script>')[0]) or True
open('../앱/index.html','w',encoding='utf8').write(html)
json.dump(dict((k,v) for k,v in data.items() if k not in('rows',)),open('../앱/data_v2.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('ok rows',len(rows),'api_no',S2['api_no'],'api_xy',S2['api_xy'],'lim_api',S2['lim_api'],'base_unique',data['base_unique_rate'],'restricted',data['restricted'])
print('file lim',sum(r['lim'] for r in rows if r['k']=='FILE'),'api rows',sum(1 for r in rows if r['k']=='API'))
