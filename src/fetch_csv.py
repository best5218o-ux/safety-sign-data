# data.go.kr 공개 파일데이터 내려받기 (이용허락범위 제한 없음) — 인증키 불필요
import subprocess,json,sys,time
L=[("15046036","uddi:c41c4122-ec42-4c4c-9ac6-f924dab2221c","안전관리현황"),("15084221","uddi:214003e4-c16c-4055-9ba4-f2506e373f68","안전취약DE"),("15110682","uddi:40af42b8-02d3-4130-bdc3-ddaaf088759a","성능정보"),("15083082","uddi:d8b2d1a5-ffd0-48f0-86e2-ae0a6ef3ead7","점검진단실시"),("15083081","uddi:a1c97e6c-8636-4f25-b0c1-e215b65c0b94","노후30년"),("15017292","uddi:75072d08-d038-4eb5-9f46-b40d78c00304","안전관리부서"),("15059786","uddi:d7fd8040-3a96-41e1-829a-836b6135fbcb","소규모취약대장"),("15038344","uddi:5c828637-44a5-4e9c-8a4c-f6c4e3e2a8f9","3종지정"),("15017286","uddi:57be2e31-3bf4-4450-8c1d-bf62fc2bcb8a","교량제원"),("15140382","uddi:6f897b45-474f-4677-808c-ddd98b53ac24","교량결함률"),("15134755","uddi:29b9e8da-757e-4124-8b8b-d0d05b3da61f","특수교위치")]
for pk,ud,nm in L:
    r=subprocess.run(['curl','-sS','-m','40','-A','Mozilla/5.0','-H','Referer: https://www.data.go.kr/data/%s/fileData.do'%pk,'https://www.data.go.kr/tcs/dss/selectFileDataDownload.do?publicDataPk=%s&publicDataDetailPk=%s&fileDetailSn=1'%(pk,ud)],capture_output=True,text=True)
    try: j=json.loads(r.stdout)
    except Exception: print(nm,'JSON 실패',r.stdout[:200]); continue
    a=j.get('atchFileId') or (j.get('fileDataRegistVO') or {}).get('atchFileId')
    if not a: print(nm,'no id',str(j)[:300]); continue
    o=subprocess.run(['curl','-sS','-m','120','-A','Mozilla/5.0','-o','csv/%s_%s.csv'%(pk,nm),'-w','%{http_code} %{size_download}','https://www.data.go.kr/cmm/cmm/fileDownload.do?atchFileId=%s&fileDetailSn=1'%a],capture_output=True,text=True)
    print(nm,a,o.stdout); time.sleep(0.3)
