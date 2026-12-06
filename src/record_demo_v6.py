import asyncio, time, os, json, sys
from playwright.async_api import async_playwright
URL='https://best5218o-ux.github.io/safety-sign-data/'
OUT='rec6'; frames=[]
import qrcode,io,base64
_q=qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M,border=2,box_size=10);_q.add_data(URL);_q.make()
_b=io.BytesIO();_q.make_image().save(_b,format='PNG');QR='data:image/png;base64,'+base64.b64encode(_b.getvalue()).decode()
CSS='''
#__cap{position:fixed;left:50%;bottom:34px;transform:translateX(-50%);max-width:1180px;width:max-content;word-break:keep-all;
 background:rgba(14,22,38,.92);color:#fff;font:600 23px/1.45 "Noto Sans CJK KR","Noto Sans KR",sans-serif;
 padding:12px 26px;border-radius:12px;z-index:99999;text-align:center;box-shadow:0 6px 24px rgba(0,0,0,.35);letter-spacing:-.2px}
#__cap b{color:#ffb4a8}
#__tag{position:fixed;right:22px;top:16px;z-index:99999;background:#c0392b;color:#fff;font:700 15px "Noto Sans CJK KR",sans-serif;padding:6px 12px;border-radius:8px}
#__title{position:fixed;inset:0;z-index:100000;background:linear-gradient(135deg,#0f1b33,#24324f);color:#fff;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:18px;font-family:"Noto Sans CJK KR",sans-serif;transition:opacity .6s}
#__title h1{font-size:46px;margin:0;font-weight:800;letter-spacing:-1px}
#__title p{font-size:24px;margin:0;opacity:.9}
#__title .k{font-size:20px;opacity:.75}
#__title em{color:#ff8a78;font-style:normal}
.__hlr td{background:#fde2de!important;font-weight:700;border-top:3px solid #e74c3c!important;border-bottom:3px solid #e74c3c!important}
.__hl{outline:4px solid #e74c3c !important;outline-offset:2px;background:rgba(231,76,60,.10)!important;transition:outline .2s}
'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':1280,'height':720},device_scale_factor=1.5,locale='ko-KR')
        pg=await ctx.new_page()
        errs=[]; pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
        pg.on('pageerror', lambda e: errs.append(str(e)))
        r=await pg.goto(URL, wait_until='networkidle'); assert r.status==200
        await pg.add_style_tag(content=CSS)
        await pg.evaluate("""()=>{const c=document.createElement('div');c.id='__cap';c.style.display='none';document.body.appendChild(c);
          const t=document.createElement('div');t.id='__tag';t.style.display='none';document.body.appendChild(t);}""")
        cnt=[0]
        async def snap(d):
            await pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
            f=f'{OUT}/f{cnt[0]:05d}.jpg'; cnt[0]+=1
            await pg.screenshot(path=f,type='jpeg',quality=92); frames.append((f,d))
        async def W(d): await snap(d)
        marks=[]
        async def caption(html, tag=None):
            if tag and (not marks or marks[-1][1]!=tag): marks.append((round(sum(d for _,d in frames),1),tag))
            await pg.evaluate("([h,t])=>{const c=document.getElementById('__cap');if(h){c.innerHTML=h;c.style.display='block'}else c.style.display='none';const g=document.getElementById('__tag');if(t){g.textContent=t;g.style.display='block'}else g.style.display='none'}",[html,tag])
        async def scroll_to(y, dur=1.2):
            y0=await pg.evaluate('scrollY'); steps=max(1,int(dur*15))
            for i in range(1,steps+1):
                k=i/steps; k=k*k*(3-2*k)
                await pg.evaluate(f'window.scrollTo(0,{y0+(y-y0)*k})'); await snap(dur/steps)
        async def top_of(sel, off=70):
            return await pg.evaluate(f"(()=>{{const e=document.querySelector('{sel}');return e.getBoundingClientRect().top+scrollY-{off}}})()")
        # title card
        await pg.evaluate("""()=>{const d=document.createElement('div');d.id='__title';d.innerHTML='<div class=k>국토안전관리원 AI·공공데이터·정보공개 대국민 혁신 아이디어 공모전 · 공공데이터 부문</div><h1>사용금지 시설을 기계도 읽게 — 「전자 위험표지 데이터」</h1><p>개방 파일이 <em>「사용금지」</em>라 적은 78곳 — 지금도 금지인지 <em>기계는 알 수 없습니다</em></p><div class=k>진단판 v6 시연 · 2026-12-06 실측 · 실제 공개 화면</div>';document.body.appendChild(d)}""")
        await W(4.5)
        
        for o in [0.75,0.5,0.25,0]:
            await pg.evaluate(f"document.getElementById('__title').style.transition='none';document.getElementById('__title').style.opacity={o}"); await W(0.12)
        await pg.evaluate("document.getElementById('__title').remove()")
        # scene 1 first screen
        await caption('개방 파일(15084221)이 사용제한·사용금지로 적은 <b>78곳</b> — FMS 기록상 기간이 나온 <b>57곳 모두</b> 파일 기준일에 진행 중인 조치 없음','1/7 첫 화면')
        await W(4.5)
        await pg.evaluate("document.getElementById('tiles').classList.add('__hl')"); 
        await caption('파일엔 종료일이 없어 받는 쪽은 모두 지금 금지로 읽음 · FMS 종료→파일 기준일 <b>최장 2,205일</b> · 위치 아는 곳 <b>0/78</b>','1/7 첫 화면')
        await W(4.5)
        await pg.evaluate("document.getElementById('tiles').classList.remove('__hl')")
        # scene 2: 78 lookup
        await scroll_to(await top_of('#s3',10),1.4)
        await caption('78곳을 FMS 공개 화면에서 한 곳씩 조회 — 59곳 특정, FMS 기록상 기간이 나온 57곳 중 <b>기준일에 진행 중인 조치 0곳</b>','2/7 78곳 실측')
        await W(4.5)
        y=await top_of('#fg',90); await scroll_to(y,1.2)
        await caption('조회표에서 「전면 사용금지 26곳」만 골라 봅니다','2/7 78곳 실측'); await W(1.2)
        await pg.select_option('#fg',index=1); await W(1.8)
        await caption('시설물명 검색 — 「자유시장」','2/7 78곳 실측')
        await pg.click('#fq')
        for ch in '자유시장':
            await pg.keyboard.insert_text(ch); await pg.dispatch_event('#fq','input'); await W(0.35)
        await W(0.8)
        await pg.evaluate("""()=>{const r=[...document.querySelectorAll('#fms tr')].find(t=>t.textContent.includes('자유시장A동'));if(r){r.classList.add('__hlr')}}""")
        await caption('파일: <b>「전면 사용금지」</b>(판정 2025-03-21) → FMS: 조치 <b>2025-06-18~06-30 종료</b> — 파일만 보면 지금도 금지로 읽힘','2/7 78곳 실측')
        await W(5)
        await pg.select_option('#fg',index=0); await pg.fill('#fq',''); 
        await pg.click('#fq')
        for ch in '의정부체육관':
            await pg.keyboard.insert_text(ch); await pg.dispatch_event('#fq','input'); await W(0.25)
        await pg.evaluate("""()=>{const r=[...document.querySelectorAll('#fms tr')].find(t=>t.textContent.includes('의정부체육관'));if(r){r.classList.add('__hlr')}}""")
        await caption('반대로 <b>의정부체육관</b>은 FMS에 종료일 없는 전면 사용금지 — 지금도 유효할 수 있지만 <b>기계로는 못 가려냄</b>','2/7 78곳 실측')
        await W(5.5)
        # scene 3: windows compare
        await scroll_to(await top_of('#s1',10),1.6)
        await caption('같은 FMS 원천이 창구마다 다른 모양 — 포털 파일 · 오픈API · 행정안전부 통합공개 · FMS 화면','3/7 창구 비교')
        await W(4)
        await caption('「번호 + 위치 + 지금 유효한 사용제한」을 한 번에 주는 창구는 <b>없음</b>','3/7 창구 비교'); await W(3.5)
        await scroll_to(await top_of('#s4',10),1.3)
        await caption('한 장면 — 자유시장A동: 파일은 금지만, FMS는 기간을 사람용 화면으로만, 제안은 기계가 읽는 한 줄로','3/7 창구 비교'); await W(5)
        # scene 4: simulation
        await scroll_to(await top_of('#s2',10),1.6)
        await pg.select_option('#lv','0'); await pg.select_option('#pd','365')
        await caption('시뮬레이션 — 「지금 그대로」(연 1회): 유효 여부 확인 <b>0곳</b> · 갱신 공백 <b>398일</b> · 위치 <b>0곳</b>','4/7 시뮬레이션'); await W(5)
        await pg.evaluate("document.getElementById('lv').classList.add('__hl')")
        await caption('개방 수준 → <b>1단계</b>(시설물번호·조치 기간·현재 유효 여부 열 추가)','4/7 시뮬레이션')
        await pg.select_option('#lv','1'); await W(3.8)
        await caption('개방 수준 → <b>2단계</b>(좌표 WGS84·열 정의서·변동분 오픈API)','4/7 시뮬레이션')
        await pg.select_option('#lv','2'); await W(3.8)
        await pg.evaluate("document.getElementById('lv').classList.remove('__hl');document.getElementById('pd').classList.add('__hl')")
        await caption('갱신 주기 → <b>매일</b>: 끝난 조치를 데이터로 알기까지 <b>최대 1일</b>','4/7 시뮬레이션')
        await pg.select_option('#pd','30'); await W(1.2); await pg.select_option('#pd','1'); await W(3.6)
        await pg.evaluate("document.getElementById('pd').classList.remove('__hl');document.getElementById('cr').classList.add('__hl')")
        await caption('좌표 채움률 — 기본 72%는 실측(FMS 번호 일치 56곳 좌표), 움직이면 <b>가정</b>으로 표시되고 즉시 재계산','4/7 시뮬레이션')
        async def slide(a,bv,dur):
            steps=int(dur*15)
            for i in range(steps+1):
                v=round(a+(bv-a)*i/steps)
                await pg.evaluate(f"(()=>{{const e=document.getElementById('cr');e.value={v};e.dispatchEvent(new Event('input',{{bubbles:true}}))}})()"); await W(dur/steps)
        await slide(72,100,1.5); await W(0.8); await slide(100,40,2.5); await W(0.8); await slide(40,72,1.6); await W(1.2)
        await pg.evaluate("document.getElementById('cr').classList.remove('__hl')")
        y=await top_of('#fx',120); await scroll_to(y,1.2)
        await caption('산식과 값의 출처를 화면에 함께 — 실측·설계값·가정을 칸마다 구분','4/7 시뮬레이션'); await W(4)
        # scene 5: real connection
        await scroll_to(await top_of('#s8',10),1.4)
        await caption('인증키 실호출 — 관리원 API 좌표 <b>약 50%</b>, 「실시간」 표기 API의 D·E 점검일 <b>2015~2017</b>, 행정안전부 API 번호 일치 좌표 <b>56곳</b>','5/7 실연결 결과'); await W(6)
        # scene 6: column definition
        await scroll_to(await top_of('#s7',10),1.4)
        await caption('열 정의서 — 범위는 현 파일 212곳에서 법 제25조 대상 D·E 전체로, 「사용제한여부」를 현재·이력으로 분리, <b>현재 유효 여부</b>는 해제일로 산출(종료일=판정일 기록은 「확인 필요」)','6/7 열 정의서'); await W(4)
        y=await pg.evaluate("(()=>{const h=[...document.querySelectorAll('#s7 h3')].find(x=>x.textContent.includes('좌표계'));return h.getBoundingClientRect().top+scrollY-90})()")
        await scroll_to(y,1.4)
        await caption('좌표계 메타데이터 — 명세는 KATEC 예시, 실응답은 EPSG 5186·5181 혼재(X·Y 뒤바뀜) → WGS84로 통일','6/7 열 정의서'); await W(5)
        # end
        await caption(None,None)
        await pg.evaluate("""()=>{const d=document.createElement('div');d.id='__title';d.style.opacity=0;d.innerHTML='<h1>「번호 + 위치 + 지금 유효한 사용제한」을 한 줄로</h1><p>새로 수집하지 않고 FMS에 이미 있는 긴급안전조치 기록을 기계판독 형식으로 개방</p><p style=font-size:28px;font-weight:700>best5218o-ux.github.io/safety-sign-data</p><img src=QRDATA style=width:190px;height:190px;background:#fff;padding:10px;border-radius:10px><div class=k>QR · 로그인 없이 열림 · 진단판 v6 · 7/7</div>';document.body.appendChild(d);d.style.transition='none';d.style.opacity=1}""".replace('QRDATA',QR))
        await W(5.5)
        json.dump({'frames':frames,'errs':errs,'marks':marks},open('frames.json','w'),ensure_ascii=False)
        print('frames',len(frames),'dur',sum(d for _,d in frames),'errs',errs)
        await b.close()
asyncio.run(main())
