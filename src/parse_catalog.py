# data.go.kr 국토안전관리원 목록(HTML) -> catalog.csv  (수집일 2026-12-06)
import re,glob,csv,html
rows={}
for f in sorted(glob.glob('raw/list_*.html')):
    typ='FILE' if '_FILE_' in f else 'API'
    h=open(f,encoding='utf8',errors='ignore').read()
    for blk in h.split('<div class="apply-result-item">')[1:]:
        m=re.search(r'<a href="/data/(\d+)/(fileData|openapi)\.do[^"]*">\s*(.*?)\s*</a>',blk,flags=re.S)
        if not m: continue
        did=m.group(1); kind='FILE' if m.group(2)=='fileData' else 'API'
        title=html.unescape(re.sub(r'\s+',' ',m.group(3)))
        fm=[re.sub(r'\s+',' ',x).strip() for x in re.findall(r'<span class="krds-badge[^"]*"[^>]*>\s*(.*?)\s*</span>',blk.split('apply-result-link')[1].split('<a ')[0],flags=re.S)] if 'apply-result-link' in blk else []
        cat=[re.sub(r'\s+',' ',x).strip() for x in re.findall(r'<span class="krds-badge small[^"]*">\s*(.*?)\s*</span>',blk,flags=re.S)]
        summ=html.unescape(re.sub(r'\s+',' ',(re.search(r'apply-result-summary">\s*(.*?)\s*</span>',blk,flags=re.S) or [None,''])[1]))
        def g(k):
            mm=re.search(r'<strong>'+k+r'</strong>\s*(.*?)\s*</li>',blk,flags=re.S); return re.sub(r'\s+',' ',mm.group(1)).strip() if mm else ''
        rows[(kind,did)]=dict(id=did,kind=kind,title=title,formats='|'.join(fm),category='|'.join(cat),org=g('제공기관'),updated=g('수정일'),views=g('조회수').replace(',','').replace('건',''),downloads=(g('다운로드') or g('활용신청')).replace(',','').replace('건',''),keywords=g('키워드'),summary=summ)
w=csv.DictWriter(open('catalog.csv','w',newline='',encoding='utf-8-sig'),fieldnames=list(next(iter(rows.values())).keys()))
w.writeheader(); [w.writerow(r) for r in rows.values()]
print(len(rows))
