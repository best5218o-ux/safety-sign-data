import os,sys,urllib.request,urllib.parse,ssl,json
K=os.environ['K']
def get(url,params,timeout=60):
    p=dict(params); p['serviceKey']=K
    u=url+'?'+urllib.parse.urlencode(p)
    with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=timeout) as r:
        return r.status, r.read().decode('utf-8','replace')
if __name__=='__main__':
    url=sys.argv[1]; params=json.loads(sys.argv[2])
    try:
        s,t=get(url,params); print(s); print(t[:1500].replace(K,'<KEY>'))
    except Exception as e: print('ERR',str(e).replace(K,'<KEY>')[:500])
