# 결합 실증: 국토안전관리원 개방 CSV 11종 — 주소 정밀도·결합률·중복키  (실행: python3 analyze.py)
import csv,glob,re,collections,json,io
def load(p):
    b=open(p,'rb').read()
    for enc in('utf-8-sig','cp949'):
        try: t=b.decode(enc); break
        except Exception: pass
    return list(csv.DictReader(io.StringIO(t)))
T={re.sub(r'^\d+_|\.csv$','',p.split('/')[-1]):load(p) for p in sorted(glob.glob('csv/*.csv'))}
res={}
def gran(a):
    a=(a or '').strip(); tk=a.split()
    if not a: return '공란'
    if re.search(r'\d+(-\d+)?\s*(번지)?$',a) or re.search(r'(로|길)\s*\d+',a): return '번지·건물번호'
    if re.search(r'(읍|면|동|리|가)$',tk[-1]) and len(tk)>=3: return '읍면동'
    if len(tk)>=2: return '시군구'
    return '시도'
for n,rows in T.items():
    cols=list(rows[0].keys()); ac=next((c for c in cols if re.search('주소|소재지|^위치$',c)),None)
    nc=next((c for c in cols if re.search('시설물명|시설명|교량명',c)),None)
    g=collections.Counter(gran(r[ac]) for r in rows) if ac else {}
    if n=='소규모취약대장': g=collections.Counter(gran(' '.join([r['광역시도'],r['시군구'],r['이하주소']])) for r in rows)
    key=collections.Counter((r.get(nc,'').strip(),r.get(ac,'').strip()) for r in rows) if nc and ac else None
    dup=sum(v for v in key.values() if v>1) if key else None
    res[n]=dict(rows=len(rows),cols=cols,addr_col=ac,gran=dict(g),dup_rows_on_name_addr=dup,uniq_keys=len(key) if key else None)
    print(n,len(rows),ac,dict(g),'| 이름+주소 중복행',dup); print('   ',rows[0])
# 결합: 안전관리현황(기준) <- DE, 성능정보, 점검진단실시, 노후30년, 안전관리부서
def K(r,nc,ac): return (re.sub(r'\s+','',r[nc]),re.sub(r'\s+','',r[ac]))
base=T['안전관리현황']; bk=collections.Counter(K(r,'시설물명','주소') for r in base)
J={}
for n,nc,ac in[('안전취약DE','시설물명','주소'),('성능정보','시설명','소재지'),('점검진단실시','시설물명','소재지'),('노후30년','시설물명','시설물소재지'),('안전관리부서','시설물명','시설물소재지'),('교량제원','시설물명','주소')]:
    rows=T[n]; hit=one=0
    for r in rows:
        c=bk.get(K(r,nc,ac),0); hit+=c>0; one+=c==1
    J[n]=dict(n=len(rows),matched=hit,unique=one,rate=round(hit/len(rows)*100,1),unique_rate=round(one/len(rows)*100,1))
    print('JOIN',n,J[n])
res['join_to_안전관리현황']=J
# 이름만으로 결합하면?
bn=collections.Counter(re.sub(r'\s+','',r['시설물명']) for r in base)
print('기준표 시설물명 중복행', sum(v for v in bn.values() if v>1), '/',len(base))
res['base_name_dup_rows']=sum(v for v in bn.values() if v>1)
# 등급 분포, DE
print(collections.Counter(r['등급'] for r in base).most_common()); res['grade']=dict(collections.Counter(r['등급'] for r in base))
de=T['안전취약DE']; print(collections.Counter(r['시설물구분'] for r in de), collections.Counter(r['사용제한여부'] for r in de).most_common(6)); print(collections.Counter(r['주소'].split()[0] for r in de).most_common())
res['de']=dict(n=len(de),kind=dict(collections.Counter(r['시설물구분'] for r in de)),limit=dict(collections.Counter(r['사용제한여부'] for r in de)),sido=dict(collections.Counter(r['주소'].split()[0] for r in de)),notice=dict(collections.Counter(r['주민공지여부'] for r in de).most_common(8)))
print(collections.Counter(r['시설물구분'] for r in base).most_common())
json.dump(res,open('analysis_result.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
# --- 추가: 표기 정규화 후 D·E 결합, 기한 경과
import datetime
SIDO={'서울':'서울특별시','부산':'부산광역시','대구':'대구광역시','인천':'인천광역시','광주':'광주광역시','대전':'대전광역시','울산':'울산광역시','세종':'세종특별자치시','경기':'경기도','강원':'강원특별자치도','충북':'충청북도','충남':'충청남도','전북':'전북특별자치도','전남':'전라남도','경북':'경상북도','경남':'경상남도','제주':'제주특별자치도'}
def nm(s): return re.sub(r'\s+','',s)
bde=[r for r in base if r['등급'] in('D등급','E등급')]
bname=collections.Counter(nm(r['시설물명']) for r in base); bdename=collections.Counter(nm(r['시설물명']) for r in bde)
def sgg_ok(r,b):
    tk=r['주소'].split(); sd=SIDO.get(tk[0],tk[0]); sg=tk[1] if len(tk)>1 else ''
    return b['주소'].startswith(sd) and (sg=='' or sg in b['주소'])
m_all=m_de=m_norm=0
for r in de:
    cand=[b for b in base if nm(b['시설물명'])==nm(r['시설물명'])]
    m_all+=len(cand)>0
    c2=[b for b in cand if sgg_ok(r,b)]; m_norm+=len(c2)==1
    m_de+=any(b['등급'] in('D등급','E등급') for b in c2)
print('DE 212 중 이름 일치',m_all,'| 시도 약칭 풀고 시군구 부분일치로 유일 결합',m_norm,'| 그중 기준표도 D·E',m_de)
today=datetime.date(2026,12,6)
past=sum(1 for r in de if r['차기점검진단일'] and datetime.date.fromisoformat(r['차기점검진단일'])<today); blank=sum(1 for r in de if not r['차기점검진단일'])
print('차기점검진단일 경과',past,'공란',blank); print(collections.Counter(r['DE등급판정일'][:4] for r in de))
bld=[r for r in de if r['시설물구분']=='건축물']; print('건축물 DE',len(bld),collections.Counter(r['사용제한여부'] for r in bld)); print(collections.Counter(r['종별'] for r in de))
print('기준표 DE 구분',collections.Counter(r['시설물구분'] for r in bde))
res.update(de_join=dict(name_match=m_all,norm_unique=m_norm,norm_de=m_de),de_due_past=past,de_due_blank=blank,de_bld=dict(n=len(bld),limit=dict(collections.Counter(r['사용제한여부'] for r in bld))),de_year=dict(collections.Counter(r['DE등급판정일'][:4] for r in de)))
json.dump(res,open('analysis_result.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
