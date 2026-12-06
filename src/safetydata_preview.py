# 행안부 재난안전데이터 공유플랫폼 미리보기(인증키 불필요, POST /disaster-data/previewFilteredDataTable) 판독
import re, json, collections
out={}
for s,nm in (('716','건축물'),('717','교량')):
    t=open(f'raw/safetydata/preview_{s}.txt',encoding='utf-8',errors='ignore').read()
    objs=re.findall(r'\{(FRVI_PHOTO.*?)\}',t,re.S)
    rows=[dict(re.findall(r'(\w+):"(.*?)"',o)) for o in objs]
    w=collections.Counter(len(r.get('PSTN','').split()) for r in rows)
    out[s]=dict(name=nm,n=len(rows),no_filled=sum(1 for r in rows if r.get('FCLTY_NO')),pstn_words=dict(w),
      grades=dict(collections.Counter(r.get('STTS_GRD_NM') for r in rows)),
      recent_max=max(r.get('RCNT_CHCK_DGNS_DAY','') for r in rows),sample=[(r.get('FCLTY_NO'),r.get('FCLTY_NM'),r.get('PSTN')) for r in rows[:2]],
      fields=sorted(rows[0].keys()) if rows else [])
print(json.dumps(out,ensure_ascii=False,indent=1))
json.dump(out,open('safetydata_preview_result.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
