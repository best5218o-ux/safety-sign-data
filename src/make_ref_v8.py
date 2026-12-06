import json,base64,csv,statistics as st
D=json.load(open('앱/data_index_v6.json',encoding='utf8'));FS=D['FS']
for m in D['meta']:
    if m[0]=='active': m[2]='Y/N/C — 해제일(종료일) 기준 시작일≤오늘≤종료일이면 Y(종료일 없으면 Y), 종료일=판정일이고 해제 기록이 없는 경우 C(확인 필요)'
for w in D['windows']:
    w['xy']=w['xy'].replace('있음 — 68곳(87.2%) 경위도','있음 — 68곳 경위도(FMS 번호 일치 56 + 이름 결합 12)')
b64=lambda p:'data:image/png;base64,'+base64.b64encode(open(p,'rb').read()).decode()
fmt=lambda n:f'{n:,}'
# 경과일 분포 SVG
F=D['fms'];ds=[f['d'] for f in F if f['d'] is not None]
B=[('기준일 뒤 새 조치',lambda x:x<=0),('180일 이하',lambda x:0<x<=180),('181~365일',lambda x:180<x<=365),('366~730일',lambda x:365<x<=730),('731~1,095일',lambda x:730<x<=1095),('1,096일 이상',lambda x:x>1095)]
svg='<svg width="330" height="140" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans CJK KR,sans-serif">'
for i,(k,fn) in enumerate(B):
    v=sum(1 for x in ds if fn(x)); y=4+i*22
    svg+=f'<text x="0" y="{y+12}" font-size="10.5">{k}</text><rect x="100" y="{y+1}" width="{v*9}" height="14" fill="{"#9a6212" if i==0 else "#b0302a"}"/><text x="{106+v*9}" y="{y+12}" font-size="10.5" font-weight="700">{v}곳</text>'
svg+='</svg>'
J=D['J'];JN={'점검진단실시':'점검·진단 실시정보','안전관리부서':'안전관리부서 현황','노후30년':'30년 이상 노후','교량제원':'공공교량 주요제원','성능정보':'시설물 성능정보','안전취약DE':'D·E등급 취약시설물(사용제한 정보)'}
jsvg='<svg width="420" height="134" xmlns="http://www.w3.org/2000/svg" font-family="Noto Sans CJK KR,sans-serif">'
for i,k in enumerate(JN):
    v=J[k]['unique_rate'];y=2+i*22;c='#0a6650' if v>=95 else '#9a6212' if v>=50 else '#b0302a'
    jsvg+=f'<text x="0" y="{y+11}" font-size="10">{JN[k]}</text><rect x="175" y="{y}" width="{max(v,0.8)*1.9:.1f}" height="13" fill="{c}"/><text x="{181+max(v,0.8)*1.9:.1f}" y="{y+11}" font-size="10" font-weight="700">{v:.1f}%</text>'
jsvg+='</svg>'
win=''.join(f"<tr><td><b>{w['ch']}</b><br><span class='s'>{w['ds']}</span></td><td>{w['no']}</td><td>{w['loc']}</td><td>{w['xy']}</td><td>{w['lim']}</td><td>{w['fq']}</td></tr>" for w in D['windows'])
meta=''.join(f'<tr><td>{m[0]}</td><td>{m[1]}</td><td>{m[2]}</td></tr>' for m in D['meta'])
html=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><style>
@page{{size:A4;margin:9mm 11mm}} body{{font-family:"Noto Sans CJK KR",sans-serif;font-size:8pt;color:#16211d;line-height:1.3;margin:0;word-break:keep-all}}
h1{{font-size:14pt;margin:0 0 1.5mm}} h2{{font-size:9.8pt;margin:1.8mm 0 0.9mm;border-left:4px solid #0a6650;padding-left:2mm}}
table{{border-collapse:collapse;width:100%;font-size:6.9pt}} th,td{{border:1px solid #b9c2be;padding:0.7mm 1.2mm;vertical-align:top}} th{{background:#eef2f0}}
.s{{color:#56645f;font-size:7.5pt}} .page{{}} h2{{break-after:avoid}} tr{{break-inside:avoid}} .row{{break-inside:avoid}} .row{{display:flex;gap:4mm;align-items:flex-start}} .cap{{font-size:7.7pt;color:#3d4a45;margin:0.8mm 0 0}}
.k{{display:inline-block;border:1px solid;border-radius:8px;padding:0 4px;font-size:7.3pt;font-weight:700}} .r{{color:#2b7a4b}} .d{{color:#1d4f91}} .a{{color:#9a6212}}
.box{{border:1.5px solid #b0302a;border-radius:4px;padding:1.6mm 2.4mm;background:#fbf3f2}} .big{{font-size:12pt;font-weight:800;color:#b0302a}}
p{{margin:0}}
</style></head><body>
<div class="page">
<h1>참고자료 — 「전자 위험표지 데이터」 진단 방법과 결과</h1>
<p class="s">모든 값은 2026-12-06 원문 화면·명세·파일을 직접 열람·수집해 계산함. 진단판 v6 https://best5218o-ux.github.io/safety-sign-data/ · 시연영상(1분 51초) https://best5218o-ux.github.io/safety-sign-data/demo.html (이 참고자료 PDF도 같은 주소에 게시) · 법 근거: 시설물안전법 제25조(위험표지·전자 표지, 대상 D·E = 시행령 제20조)·제23조제1항(긴급안전조치, 대상 D·E = 시행령 제18조의2)·제23조제3항(통보·공고)·제55조제1항제6호(FMS 수록)·제55조의2제1항제4호(긴급안전조치 현황 공개)·시행령 제35조의2제2항(FMS 게시) · 재현 코드·78곳 조회 기록 https://github.com/best5218o-ux/safety-sign-data · 용어: 「D·E」=안전등급 D(미흡)·E(불량), 「기준표」=공공데이터포털 「공공시설물안전관리현황」(15046036, 88,212행), 「창구」=같은 정보를 내보내는 경로(파일·오픈API·재난안전데이터 공유플랫폼·FMS 화면)</p>
<h2>1. 핵심 실측 — 파일의 사용제한·사용금지 78곳을 FMS 공개 화면에서 모두 조회 <span class="k r">실측</span></h2>
<div class="row"><div style="flex:1.15">
<div class="box"><p><span class="big">{FS['per']}곳 중 {FS['per']}곳</span> — FMS 기록상 조치 기간이 확인된 곳 모두, 파일 기준일(2025-12-31)에 진행 중인 사용제한·사용금지가 없었음. 파일 「사용제한여부」는 판정 당시 값인지 지금 값인지 정의가 없어(포털 설명 「최근 D,E등급 판정일, … 사용제한여부」), 받는 쪽은 78곳 모두를 지금 금지로 읽음</p>
<p style="margin-top:1mm">· {FS['ended']}곳은 기준일 전에 끝난 조치: 종료일~기준일 간격 <b>중앙값 {FS['med']}일 · 최장 {fmt(FS['max'])}일</b> · 1년 넘은 곳 {FS['over365']}곳<br>· 판정일 대조(기간 나온 57곳): 판정 뒤 조치 시작·종료 26 · 종료일=판정일±1일 26 · 판정이 종료 뒤 5 — 판정일에 조치가 걸려 있던 곳은 26곳뿐이라 <b>판정 당시 값으로도, 지금 값으로도 설명되지 않음</b><br>· 종료일=판정일±1일 26곳은 시작일이 모두 판정 전(24~196일, 기간 89일 9곳 최다) → FMS 종료일이 실제 해제일인지 점검 종료일인지 정의 확인 필요, 제안은 「확인 필요」 코드(C)로 개방<br>· <b>의정부체육관</b>: FMS에 종료일 없는 전면 사용금지 — 지금도 유효할 수 있으나 기계로 가려낼 창구 없음<br>· 1곳(미평1교)은 기준일 직전 조치가 2023-05-27에 끝났고, 기준일 뒤 2026-03-18~04-24에 새 조치 — 파일에는 반영 안 됨<br>· 참고: 특정한 {FS['ident']}곳 중 {FS['abc']}곳은 기준일 뒤 2026년 점검에서 A~C등급 · 기간 미기재·조치 기록 없음 {FS['noper']}곳(의정부체육관·화지교)</p></div>
<table style="margin-top:1.5mm"><tr><th>조회 결과(78곳 = 전면 사용금지 26 + 일부 사용제한 52)</th><th>전면</th><th>일부</th><th>계</th></tr>
<tr><td>시설물번호 하나로 특정(3차 재검색 포함)</td><td>18</td><td>41</td><td><b>{FS['ident']}</b></td></tr>
<tr><td>후보 여럿(이름·지역으로 하나를 고를 수 없음)</td><td>0</td><td>0</td><td>{FS['cand']}</td></tr>
<tr><td>FMS 공개 화면 미표시 — 국방부 지정 2곳(국방부 지정 표본 16곳 0곳 표시), 나머지는 전체 목록엔 있으나 화면에서 빠짐(기준표 무작위 40곳은 모두 표시)</td><td>8</td><td>11</td><td>{FS['notfound']}</td></tr></table>
<p class="cap">방법: 파일에는 번호가 없어 시설물명으로 FMS 공개 목록(/facility/pub01001_list.do)을 검색하고 시도·시군구가 맞는 1건만 「특정」으로 인정. 특정한 곳은 시설물 화면(/facilityInfo/〈번호〉, FMS 시설물 QR이 여는 주소)의 「긴급안전조치 현황」에서 사용제한·금지 조치 중 가장 늦게 끝난 것을 읽음. 경과일 = 2025-12-31 − 종료일.</p></div>
<div style="flex:0.85"><p><b>조치 기간이 나온 {FS['per']}곳 — 기준일 대비 종료 후 경과</b></p>{svg}
<p class="cap" style="margin-top:2mm"><b>예</b> 자유시장A동(충남 천안): 파일=「전면 사용금지」 / FMS=AR1969-0000378, 2025-06-18~06-30 전면 사용금지(기준일에 이미 184일 전 종료) · 울릉(사동)항 방파제: FMS 2019-05-27~12-18 종료(2,205일) · 교촌교(전북 고창): 2020-06-15 종료(2,025일)</p></div></div>
<h2>2. 한 시설물, 네 창구 — 무엇이 어디에 있나 <span class="k r">실측</span></h2>
<table><tr><th style="width:27%">창구·개방본</th><th>시설물번호</th><th>위치</th><th>좌표</th><th>사용제한·조치 기간</th><th style="width:21%">형식·갱신</th></tr>{win}</table>
<p class="cap">번호·좌표는 오픈API에, 사용제한 여부는 파일에, 조치 기간은 사람이 보는 FMS 화면에 따로 있음. FMS의 QR은 시설물마다 주는 공개 화면 주소이며, 위험표지 서식(시행규칙 별표4, 국토교통부령 제1613호, 2026-08-14 개정)에는 전자 표지·QR 기재 항목이 없음(국가법령정보센터 별표 원문 확인).</p>
<div class="row" style="margin-top:1mm"><div style="flex:1.1"><h2>3. 각 파일을 기준표에 붙였을 때 정확히 1행에 붙는 비율 <span class="k r">실측</span></h2>{jsvg}
<p class="cap">분모=각 파일의 행 수, 결합 키=시설명+주소. 초록 95% 이상·주황 50~95%·빨강 50% 미만. D·E 표는 시도를 「전남」처럼 줄여 적어 원문 그대로 0%. 약칭을 풀면 200곳(94.3%)이 붙지만 기준표에도 시설물번호·좌표가 없어 위치를 아는 곳은 0곳.</p></div>
<div style="flex:0.9"><h2>4. 갱신 공백 <span class="k r">실측</span></h2><table><tr><th>항목</th><th>값</th></tr><tr><td>파일 기준일</td><td>2025-12-31 (파일명 _20251231)</td></tr><tr><td>업데이트 주기 · 차기 등록 예정일</td><td>연간 · 2027-02-02 (포털 공고)</td></tr><tr><td>갱신 공백(최대)</td><td><b>398일</b> = 2025-12-31 → 2027-02-02</td></tr><tr><td>관리부서</td><td>AI전략실(포털 표기)</td></tr><tr><td>「사용제한여부」 공란</td><td>50곳 (포털 유의사항 「미집계로 인한 일부 공란」)</td></tr></table></div></div>
</div>
<div>
<h1 style="margin-top:3mm">참고자료 — 열 정의서(AI-Ready)·진단판 화면·시뮬레이션 산식·실연결</h1>
<div class="row"><div style="flex:1.25"><h2>5. 개방할 열 정의서·코드표 <span class="k d">설계</span></h2>
<table><tr><th>열</th><th>뜻</th><th>형식·코드</th></tr>{meta}</table>
<p class="cap">행정안전부 「공공데이터의 인공지능 친화적 관리 가이드라인」(공공데이터포털 자료실, 2026-04-24 배포·2026-09-11 1.1 배포)이 요구하는 명시적 스키마(필드 정의·코드값)를 데이터와 함께 엶. 지금 파일의 포털 항목 설명란은 항목명을 반복할 뿐이고, 설명문은 안전취약시설물을 「제1·2종에 해당하지 않는 소규모 시설물」로 적지만 파일에는 1종 3곳·2종 24곳이 들어 있음.</p></div>
<div style="flex:0.75"><h2>6. 좌표계 — 실제 응답 <span class="k r">실측</span></h2>
<p>관리원 오픈API 15046035를 인증키로 호출한 무작위 1,220행: 좌표 있는 605행 중 경위도 601행(99.3%), 미터 단위 투영 4행. 좌표계 표기 없음.</p>
<table style="margin-top:1mm"><tr><th>안산 원선로북길 (182508.99, 525941.26)</th><td>EPSG:5186 → 37.3326, 126.8026</td></tr><tr><th>안성 원곡면 외가천리 (393521.57, 212134.28)</th><td>X·Y 바꿔 EPSG:5181 → 37.0405, 127.1364</td></tr><tr><th>명세 예시값 (309361.98, 550907.20)</th><td>KATEC 역산 → 서울역 부근</td></tr></table>
<p class="cap">명세 예시와 실제 응답의 좌표계가 다르고, 응답 안에서도 섞이며 X·Y가 뒤바뀐 행이 있음. 제안: WGS84 십진수 도로 통일, 원 좌표계는 srcCrs 열.</p>
<div style="display:flex;gap:3mm;justify-content:center;margin-top:2mm;text-align:center"><div><img src="{b64('qr_safety-sign-data.png')}" style="width:24mm"><p class="cap">진단판 v6(실시간)<br>로그인 없이 열림</p></div><div><img src="{b64('qr_demo.png')}" style="width:24mm"><p class="cap">시연영상 1분 51초<br>로그인 없이 재생</p></div></div></div></div>
<h2>7. 시연화면·시연영상 — 진단판 v6 실제 화면(2026-12-06 캡처) <span class="k r">실측</span> <span class="k d">설계값</span></h2>
<img src="{b64('화면/시연화면_v8.png')}" style="width:100%;border:1px solid #ccc">
<p class="cap">왼쪽: 78곳 조회표 핵심 열 — 자유시장A동(파일은 전면 사용금지, FMS 조치는 2025-06-30 종료)·의정부체육관(FMS 종료일 없는 전면 사용금지). 오른쪽: 시뮬레이션 조작부 — 2단계·매일 갱신·좌표 기본 72%(FMS 번호 일치 56곳). 시연영상(1분 51초, 1920×1080, 장면 7개 — 첫 화면→78곳 조회(자유시장·의정부체육관)→창구 비교→시뮬레이션→실연결→열 정의서): https://best5218o-ux.github.io/safety-sign-data/demo.html</p>
<h2>8. 시뮬레이션 산식</h2>
<table><tr><th style="width:30%">지표</th><th>지금</th><th>적용 후</th></tr>
<tr><td>① 78곳 중 현재 유효 여부가 데이터로 판별되는 곳</td><td>0곳 [실측 — 파일에 기간·기준 시점 없음. FMS를 사람이 한 곳씩 조회해야 기간 나온 57곳 확인]</td><td>78곳 = 현재 유효 여부 열(Y/N, 종료일=판정일·해제 기록 없음은 C「확인 필요」) [설계값]</td></tr>
<tr><td>② 끝난 조치를 데이터로 알기까지</td><td>파일엔 종료일 없음 — FMS 종료일→기준일 최장 2,205일 · 중앙값 480.5일 [실측, 56곳]</td><td>최대 = 갱신 주기 P일, 매일이면 1일 [설계값]</td></tr>
<tr><td>③ 파일 갱신 공백(최대)</td><td>398일 = 2025-12-31 → 2027-02-02 [실측 — 포털 공고 일정]</td><td>P일 [설계값]</td></tr>
<tr><td>④ 78곳 중 기계가 위치를 아는 곳</td><td>0곳 [실측]</td><td>round(78 × c), c 기본 72% = FMS 번호가 맞고 행정안전부 통합공개 API(15073554)에 좌표가 있는 56곳 [실측 기반] · 이름만 맞는 12곳(국방 2곳 포함)은 확인 후(87%=68곳) · 그 밖의 값 [가정]</td></tr>
<tr><td>기준표 결합률 · 기준표 자체 유일률</td><td>D·E 원문 0.0% · 기준표 유일률 97.3% = (88,212 − 이름+주소 중복 2,351) ÷ 88,212 [실측] (3절 막대의 「안전관리부서 현황 97.3%」와는 다른 지표)</td><td>100% — 시설물번호 일치로 정의상 결합 [설계값]</td></tr></table>
<p class="cap">입력값 1,933가지 조합을 따로 다시 계산해 화면 값과 모두 일치함을 확인(검산 코드 src/sim_check.js 공개). 생성형 AI는 문서 작성 보조에만 썼고 수치는 모두 원자료 계산값임.</p>
<h2>9. 인증키 실연결 결과 (2026-12-06, 공공데이터포털 자동승인 활용신청) <span class="k r">실측</span></h2>
<table><tr><th style="width:30%">연결</th><th>결과</th></tr>
<tr><td>관리원 15046035 공공시설물 안전관리 정보조회 — 전체 84,585건, 무작위 61쪽 1,220행</td><td>시설물번호 100% · 좌표 약 50%(49.6%, 쪽 단위 군집표본 · 건축물 37.0 · 교량 53.3 · 하천 66.9%) · 좌표 중 경위도 99.3% · 주소가 번지·건물번호까지인 행 0.3% · 최종점검일 최대 2024-12-31</td></tr>
<tr><td>같은 API — 78곳 중 특정 59곳 번호 조회</td><td>55곳 응답 · 4곳 없음 · 좌표 30곳 · FMS 화면과 안전등급이 다른 곳 39곳</td></tr>
<tr><td>관리원 15101953 시설물 안전관리 현황(포털 표기 「실시간」)</td><td>전체 27,947건 · D 33 · E 3곳, 최근점검진단일 모두 2015~2017년 · 파일 212곳과 이름이 같은 곳 1곳 → 이 API로는 현재 D·E 목록 대조 불가(갱신 멈춤)</td></tr>
<tr><td>행정안전부 15073554 안전정보 통합공개 — 78곳 시설물명 조회</td><td>FMS 번호 72곳(FMS 화면과 일치 56 + 화면 미표시 16) · 지번 번지와 좌표 68곳(FMS 번호 일치 56 + 이름 결합 12) · 사용제한·긴급안전조치 항목 없음(점검결과·지적사항은 2026-03까지 최신)</td></tr>
<tr><td>국토교통부 15081953 전국교량표준데이터(2025-12-31, 35,593개, 좌표 100%)</td><td>D·E 교량 126곳 중 교량명+시군구 유일 결합 80곳(63.5%), 사용제한 교량 47곳 중 30곳 — 국가표준 노드링크 ID를 붙일 좌표 확보</td></tr></table>
<p class="cap">기록: 저장소 data/ (fms_de_check_78_v6, mois_fclts_78_공개용_v6 — 좌표값은 싣지 않고 유무만, rc_v6.json). 인증키는 어떤 파일에도 넣지 않음. 37.8점 출처: 행정안전부 보도자료 「2025년 공공데이터 제공 운영실태 평가결과 공개」(2026-03-31) — 684개 기관, 「평가 영역별 결과(평균점수)」 설명에서 'AI 고가치 데이터 개방'(37.8점)이 개방·활용 점수를 낮춘 요인(같은 자료의 신설 지표명은 'AI 친화·고가치 데이터 개방').</p>
</div></body></html>'''
open('참고자료_v8.html','w',encoding='utf8').write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page();pg.goto('file:///home/claude/k8/참고자료_v8.html');pg.wait_for_timeout(500)
    pg.pdf(path='pdf/참고자료_진단방법과결과.pdf',format='A4',print_background=True,prefer_css_page_size=True);b.close()
