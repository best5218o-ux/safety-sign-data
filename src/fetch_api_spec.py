# 관리원 오픈API 23종 명세(요청·출력 항목) 수집 — 인증키 불필요 (공공데이터포털 상세 화면이 쓰는 호출)
import re, html, json, glob, os, subprocess, time
D='raw/detail'; O='raw/apifunc'; os.makedirs(O,exist_ok=True)
def txt(x): return html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))).strip()
out=[]
for f in sorted(glob.glob(D+'/API_*.html')):
    t=open(f,encoding='utf-8').read()
    pk=re.search(r'id="publicDataPk"[^>]*value="([^"]*)"',t) or re.search(r'value="([^"]*)"[^>]*id="publicDataPk"',t)
    dpk=re.search(r'id="publicDataDetailPk"[^>]*value="([^"]*)"',t) or re.search(r'publicDataDetailPk" value="([^"]*)"',t)
    title=re.search(r'<title>([^<]*)',t); title=txt(title.group(1)) if title else ''
    sel=re.search(r'id="open_api_detail_select".*?</select>',t,re.S)
    opts=re.findall(r'<option value="(\d+)"[^>]*>(.*?)</option>',sel.group(0),re.S) if sel else []
    pid=os.path.basename(f)[4:-5]
    pkv=pk.group(1) if pk else pid
    for sq,nm in opts:
        fn=f'{O}/{pid}_{sq}.html'
        if not os.path.exists(fn) or os.path.getsize(fn)<500:
            subprocess.run(['curl','-s','-m','40','-X','POST','https://www.data.go.kr/tcs/dss/selectApiDetailFunction.do',
              '-d',f'oprtinSeqNo={sq}&publicDataDetailPk={dpk.group(1) if dpk else ""}&publicDataPk={pkv}','-o',fn])
            time.sleep(0.5)
        r=open(fn,encoding='utf-8',errors='ignore').read()
        tables=re.findall(r'<table.*?</table>',r,re.S)
        def rows(tb): 
            res=[]
            for tr in re.findall(r'<tr.*?</tr>',tb,re.S):
                c=[txt(x) for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>',tr,re.S)]
                if c and c[0]!='항목명(국문)': res.append(c)
            return res
        url=re.search(r'요청주소.*?(https?://[^\s<"]+)',txt(r))
        lim=re.search(r'최대\s*([0-9,]+)\s*건',txt(r))
        out.append(dict(id=pid,title=title,op=txt(nm),seq=sq,url=url.group(1) if url else '',
            req=rows(tables[-2]) if len(tables)>=2 else [], res=rows(tables[-1]) if tables else [],
            max_rows=lim.group(1) if lim else '', bytes=len(r)))
json.dump(out,open('api_spec.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(out),'operations from',len(glob.glob(D+'/API_*.html')),'APIs')
