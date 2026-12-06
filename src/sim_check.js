// 시뮬레이션 산식 독립 검산(v5) — 진단판 index.html 안의 model()을 꺼내 돌리고, 손 산식과 대조
// 사용: node sim_check.js index.html
const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const D=JSON.parse(html.match(/const D=(\{.*?\});\n/s)[1]);
const src=html.match(/function model\([\s\S]*?\n}\n/)[0];
const fmt=n=>Number(n).toLocaleString('ko-KR');
const FS=D.FS;
const model=new Function('D','fmt','FS',src+';return model;')(D,fmt,FS);
const base=88212,dup=2351,R=26+52;let fail=0,n=0;
function eq(a,b,msg){n++;if(String(a)!==String(b)){fail++;console.log('FAIL',msg,a,'!=',b)}}
// 입력 상수 대조(원자료 재계산값)
eq(D.base_rows,base,'base');eq(D.base_dup,dup,'dup');eq(D.restricted,R,'R');
eq(D.base_unique_rate,Math.round((base-dup)/base*1000)/10,'uniq');
eq(D.gap.days,Math.round((Date.parse('2027-02-02')-Date.parse('2025-12-31'))/864e5),'gap398');
const ds=D.fms.filter(f=>f.d!==null).map(f=>f.d),pos=ds.filter(x=>x>0).sort((a,b)=>a-b);
eq(D.fms.length,78,'fms78');eq(ds.length,FS.per,'per');eq(pos.length,FS.ended,'ended');
eq(pos.length%2?pos[(pos.length-1)/2]:(pos[pos.length/2-1]+pos[pos.length/2])/2,FS.med,'median');eq(Math.max(...pos),FS.max,'max');
// 기준일(2025-12-31)에 진행 중인 조치가 있었던 곳 = 0 (조치 기간 문자열에서 직접 판정)
let act=0;for(const f of D.fms){const m=(f.em||'').match(/(\d{4}-\d\d-\d\d)~(\d{4}-\d\d-\d\d)/);if(m&&m[1]<='2025-12-31'&&m[2]>='2025-12-31')act++;}eq(act,0,'activeAtBase');
for(const L of [0,1,2])for(const P of [365,30,7,1])for(const sc of ['de','base'])for(const c of [0,1,37,50,72,87,99,100]){
  const m=model(L,P,sc,c),N=sc==='de'?212:base;
  eq(m.N,N,'N');
  eq(m.valid.v,L>=1?R:0,`valid L${L}`);
  eq(m.stale.v,L>=1?'최대 '+P+'일':'최장 '+fmt(2205)+'일',`stale L${L}`);
  eq(m.gap.v,'최대 '+(L===0?398:P)+'일',`gap L${L}`);
  eq(m.join.v,L===0?(sc==='de'?0:97.3):100,`join L${L}${sc}`);
  eq(m.pts.v,L===0?0:Math.round(N*c/100),`pts L${L} c${c}`);
  eq(m.loc.v,L===0?0:Math.round(R*c/100),`loc L${L} c${c}`);
  eq(m.calls.v,L===0?'결합 불가':L===1?fmt(sc==='de'?212:Math.ceil(base/20))+'회':'1회','calls');
  eq(m.valid.t,L>=1?'design':'real','type-valid');eq(m.loc.t,L===0?'real':(c===72?'basis':'assume'),'type-loc');
}
eq(model(2,1,"de",72).loc.v,56,"default72=56");eq(model(2,1,"de",72).loc.t,"basis","default72type");
console.log(`검산 ${n}건, 불일치 ${fail}건`);
for(const [L,P,sc,c] of [[0,365,'de',100],[2,1,'de',100],[2,1,'de',0],[1,30,'base',60],[2,7,'base',100],[1,365,'base',0]]){
 const m=model(L,P,sc,c);console.log(JSON.stringify({L,P,sc,c,valid:m.valid.v,stale:m.stale.v,gap:m.gap.v,loc:m.loc.v,join:m.join.v,pts:m.pts.v,calls:m.calls.v}))}
process.exit(fail?1:0)
