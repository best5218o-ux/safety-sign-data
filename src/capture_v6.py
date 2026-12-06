# 기획서 3쪽용 시연화면(진단판 v6 실화면) — 핵심 부분만 좁게 잘라 지면 글자를 키움
import asyncio,sys
from playwright.async_api import async_playwright
URL=sys.argv[1] if len(sys.argv)>1 else 'https://best5218o-ux.github.io/safety-sign-data/'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        ctx=await b.new_context(viewport={'width':1280,'height':900},device_scale_factor=4,locale='ko-KR')
        pg=await ctx.new_page(); errs=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        r=await pg.goto(URL, wait_until='networkidle'); print('status',r.status if r else None)
        # A: 78곳 조회표 — 「전면 사용금지」 중 자유시장A동(파일=금지, FMS=종료)·의정부체육관(종료일 없음) 두 줄, 핵심 5열
        await pg.select_option('#fg',index=1)
        await pg.add_style_tag(content='''
          .__hlr td{background:#fde2de!important;font-weight:700}
          .__cap6 th:nth-child(3),.__cap6 td:nth-child(3),.__cap6 th:nth-child(4),.__cap6 td:nth-child(4),
          .__cap6 th:nth-child(6),.__cap6 td:nth-child(6),.__cap6 th:nth-child(9),.__cap6 td:nth-child(9){display:none}
          .__cap6{width:520px!important;table-layout:auto;font-size:16px!important} .__cap6 td,.__cap6 th{font-size:16px!important;padding:5px 7px!important} .__tw6{max-height:none!important;overflow:visible!important;width:max-content!important}
          .__ctl6{width:430px!important;font-size:15px!important;display:grid!important;grid-template-columns:1fr!important;gap:6px!important}
          .__ctl6 small{display:none} .__ctl6 select{font-size:15px!important}''')
        await pg.evaluate("""()=>{const t=document.getElementById('fms').closest('table');t.classList.add('__cap6');t.parentElement.classList.add('__tw6');
          for(const tr of document.querySelectorAll('#fms tr')){const k=tr.textContent;if(k.includes('자유시장A동')){tr.classList.add('__hlr')}else if(!k.includes('의정부체육관')){tr.style.display='none'}}}""")
        bb=await pg.evaluate("(()=>{const r=document.getElementById('fms').closest('table').getBoundingClientRect();return [r.left,r.top+scrollY,r.width,r.height]})()")
        x,y,w,h=bb; await pg.screenshot(path='capA6.png',clip=dict(x=x-3,y=y-3,width=w+6,height=h+6),full_page=True); print('A',bb)
        # B: 시뮬레이션 조작부 — 2단계·매일, 좌표 채움률(기본 72% 실측)
        await pg.select_option('#lv','2'); await pg.select_option('#pd','1')
        await pg.evaluate("""()=>{const c=document.getElementById('lv').closest('.ctl');c.classList.add('__ctl6');document.getElementById('sc').closest('label').style.display='none'}""")
        bb=await pg.evaluate("(()=>{const r=document.querySelector('.__ctl6').getBoundingClientRect();return [r.left,r.top+scrollY,r.width,r.height]})()")
        x,y,w,h=bb; await pg.screenshot(path='capB6.png',clip=dict(x=x-3,y=y-3,width=w+6,height=h+6),full_page=True); print('B',bb)
        print('errs',errs, await pg.evaluate('document.title')); await b.close()
asyncio.run(main())
