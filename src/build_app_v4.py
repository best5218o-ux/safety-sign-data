# 진단판 v4(단일 HTML) 생성 — 입력: diagnosis.csv · summary.json · analysis_result.json · api_spec_table.csv · fms_de_check_78_v6_20261206.csv
# 출력: ../앱/index.html , ../앱/data_v4.json  (외부 요청 없음)
import csv, json, re, statistics as st, os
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
# ---- FMS 78곳 조회(2026-12-06, 공개 화면)
F=[]
for r in csv.DictReader(open('fms_de_check_78_v6_20261206.csv',encoding='utf-8-sig')):
    dd=r['파일기준일(2025-12-31)_대비_종료후경과일(음수=기준일 뒤 종료)']
    F.append(dict(grp=r['파일_사용제한여부'],n=r['파일_시설물명'],a=r['파일_주소'],j=r['판정'],no=r['FMS_시설물번호'],g=r['FMS_현재등급'],
                  em=r['FMS_사용제한·금지_조치(가장 늦게 끝난 것)'],d=int(dd) if dd else None))
RC=json.load(open('rc_v6.json',encoding='utf8'))
MO=list(csv.DictReader(open('mois_fclts_78_v6_20261206.csv',encoding='utf-8-sig')))
mo={m['파일_시설물명']:m for m in MO}
for f in F:
    m=mo.get(f['n'],{}); f['mk']=m.get('MOIS_시설물key',''); f['mxy']=1 if m.get('MOIS_위도') else 0
ident=[f for f in F if f['j'].startswith('특정')]
per=[f for f in F if f['d'] is not None]
ended=[f['d'] for f in per if f['d']>0]
FS=dict(total=len(F),ident=len(ident),cand=sum(f['j'].startswith('후보') for f in F),notfound=sum(f['j'].startswith('미표시') for f in F),mil=sum('국방' in f['j'] for f in F),
        per=len(per),active_at_base=0,ended=len(ended),after=sum(1 for f in per if f['d']<=0),
        med=st.median(ended),max=max(ended),min=min(ended),over365=sum(v>365 for v in ended),
        abc=sum(1 for f in ident if re.match(r'^[ABC]등급',f['g'])),
        noper=len(ident)-len(per))
# 기준일 시점 진행 중인 조치 수(51곳 모두 0) — 미평1교는 기준일 뒤 새 조치(2026-03-18~04-24), 기준일 직전 조치는 2023-05-27 종료
assert FS['per']==57 and FS['ended']==56 and FS['after']==1 and FS['ident']==59 and FS['notfound']==19, FS
base=R['안전관리현황']['rows']; dup=R['안전관리현황']['dup_rows_on_name_addr']
S2=dict(S); S2.update(api_no=sum(v['n'] for v in api.values()), api_xy=sum(v['xy'] for v in api.values()), lim_api=sum(v['lim'] for v in api.values()))
W=[
 dict(ch='① 공공데이터포털 파일',ds='전체 목록 「공공시설물안전관리현황」(15046036) 88,212행 — 이하 「기준표」',no='없음',loc='시군구까지(99.3% 행)',xy='없음',lim='없음',fq='CSV · 연간'),
 dict(ch='① 공공데이터포털 파일',ds='「공공 안전취약시설물관리정보」(15084221) D·E 212곳',no='없음',loc='시군구까지, 시도 약칭(예: 전남 완도)',xy='없음',lim='여부만 (전면 사용금지·일부 사용제한) — 정의·기간 없음, 공란 50곳',fq='CSV · 연간 · 기준일 2025-12-31 · 다음 등록 예정 2027-02-02'),
 dict(ch='② 관리원 오픈API (인증키 실호출)',ds='15046035 「공공시설물 안전관리 정보조회」 전체 84,585건 — 무작위 61쪽 1,220행',no='있음 (100%)',loc='있음 — 그러나 번지·건물번호까지는 0.3%(대부분 시군구+도로명·읍면동)',xy='있음 — 채움 49.6%(건축물 37.0·교량 53.3%), 경위도 99.3%·투영 4건(좌표계 섞임·X·Y 뒤바뀜)',lim='없음 (23종 모두)',fq='REST · 한 페이지 20건 고정 · 최종점검일 최대 2024-12-31'),
 dict(ch='② 관리원 오픈API (인증키 실호출)',ds='15101953 「시설물 안전관리 현황」(포털 표기 「실시간」)',no='있음 (facil_no)',loc='시군구',xy='없음',lim='없음',fq='REST · 전체 27,947건, D·E 36곳 최근점검 전부 2015~2017 — 갱신 멈춤'),
 dict(ch='③ 행정안전부 안전정보 통합공개 오픈API (인증키 실호출)',ds='15073554 시설물 정보 조회(getFcltsInfoSearch_4) — 파일 78곳 이름 조회',no='있음 — 72곳(FMS 화면 미표시 16곳 포함)',loc='있음 — 지번 번지까지 68곳',xy='있음 — 68곳(87.2%) 경위도',lim='없음 (점검결과·지적사항만, 2026-03까지 최신)',fq='REST · 시설물별 점검정보 별도 기능'),
 dict(ch='③ 행정안전부 재난안전데이터 공유플랫폼',ds='시설물_안전관리_현황 건축물(716)·교량(717)',no='있음 (미리보기 100행 모두)',loc='시군구 (미리보기 기준)',xy='없음',lim='없음',fq='REST · 갱신주기 「1일」 표기 · 공유플랫폼 별도 키'),
 dict(ch='④ FMS 공개 화면',ds='시설물 안전관리현황 정보공개 목록',no='화면 표에는 없음 (QR 버튼 안에만)',loc='시군구',xy='없음',lim='없음',fq='화면 · 「2026년 09월 말일 기준」 · 파일 78곳 중 19곳 미표시(국방부 지정 2곳 포함)'),
 dict(ch='④ FMS 공개 화면',ds='FMS 시설물 QR이 여는 화면 /facilityInfo/〈시설물번호〉',no='있음 (주소에 포함)',loc='없음',xy='없음',lim='있음 — 「긴급안전조치 현황」 시작·종료일·조치·주민공지',fq='사람이 읽는 화면(HTML) · 내려받기·API 없음'),
]
META=[
 ('facilNo','시설물번호','문자 · FMS 번호(예: AR1969-0000378)','FMS 시설물번호 — 결합 기본키'),
 ('facilNm','시설물명','문자','FMS'),
 ('roadAddr','도로명주소','문자 · 도로명+건물번호','FMS 시설물 주소'),
 ('bldMgtNo','건물관리번호(건축물)','문자 · 도로명주소 건물관리번호','도로명주소 DB와 결합'),
 ('linkId','노드링크 ID(교량)','문자 · 국가표준 노드링크','교통 정보와 결합'),
 ('lon / lat','경도 / 위도','십진수 도 · WGS84(EPSG:4326)','오픈API 좌표를 WGS84로 변환해 통일'),
 ('srcCrs','원 좌표계','코드 · 예: EPSG:5186','변환 전 좌표계를 메타데이터로 남김(실호출 표본에서 5186·5181 혼재 확인)'),
 ('sfGrade · gradeDate','안전등급 · 판정일','코드 A~E · 날짜(ISO 8601)','FMS'),
 ('measure','조치 구분','코드 1=전면 사용금지 · 2=일부 사용제한 · 3=사용제한 없음 · 9=미입력(사유 코드 별도)','FMS 「긴급안전조치 현황」'),
 ('measureStart · measureEnd','조치 시작일 · 종료일','날짜(ISO 8601) · 종료일 없으면 빈 값','FMS 「긴급안전조치 현황」'),
 ('active','현재 유효 여부','Y/N — 기준 시각에 시작일≤오늘≤종료일(종료일 없으면 Y)이면 Y로 자동 산출','산출 열 — 「사용제한여부」를 현재/이력으로 분리'),
 ('notice','주민공지 방법','코드 · 위험표지/방송·인터넷','FMS'),
 ('signUrl','전자 표지 주소','URL · /facilityInfo/〈시설물번호〉','FMS 시설물 QR 주소와 동일'),
 ('updated','변경일','날짜·시각','지정·해제·변경 시 기록 — 변동분 API의 기준'),
]
data=dict(S=S2,rows=rows,J=R['join_to_안전관리현황'],de=R['de'],dej=dict(R['de_join'],raw_unique=R['join_to_안전관리현황']['안전취약DE']['unique_rate']),
  due=R['de_due_past'],namedup=R['base_name_dup_rows'],base_rows=base,base_dup=dup,base_unique_rate=round((base-dup)/base*100,1),
  restricted=R['de']['limit']['전면 사용금지']+R['de']['limit']['일부 사용제한'],fms=F,FS=FS,windows=W,meta=META,rc=RC,cm=87,
  gap=dict(base='2025-12-31',next='2027-02-02',days=398),
  winnote='좌표는 행정안전부 통합공개 API(78곳 중 68곳)와 관리원 API(절반)에, 사용제한 여부는 파일에, 조치 기간은 사람이 보는 FMS 화면에 따로 있습니다. 「번호 + 위치 + 지금 유효한 사용제한」을 기계가 한 번에 읽을 수 있는 창구는 없습니다.')
tpl=open('app_template_v4.html',encoding='utf8').read()
html=tpl.replace('/*DATA*/',json.dumps(data,ensure_ascii=False))
os.makedirs('../앱',exist_ok=True)
open('../앱/index.html','w',encoding='utf8').write(html)
json.dump(dict((k,v) for k,v in data.items() if k not in('rows',)),open('../앱/data_v4.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print('ok',FS,'api_no',S2['api_no'],'api_xy',S2['api_xy'],'lim_api',S2['lim_api'],'base_unique',data['base_unique_rate'],'restricted',data['restricted'])
