// 시뮬레이션 산식 독립 검산 — 진단판 index.html 안의 model()을 꺼내 돌리고, 손 산식과 대조
const fs=require('fs');const html=fs.readFileSync(process.argv[2],'utf8');
const D=JSON.parse(html.match(/const D=(\{.*?\});\n/s)[1]);
const src=html.match(/function model\([\s\S]*?\n}\n/)[0];
const fmt=n=>Number(n).toLocaleString('ko-KR');
const model=new Function('D','fmt',src+';return model;')(D,fmt);
const base=88212,dup=2351,R=26+52;let fail=0,n=0;
function eq(a,b,msg){n++;if(String(a)!==String(b)){fail++;console.log('FAIL',msg,a,'!=',b)}}
eq(D.base_rows,base,'base');eq(D.base_dup,dup,'dup');eq(D.restricted,R,'R');
eq(D.base_unique_rate,Math.round((base-dup)/base*1000)/10,'uniq');
for(const L of [0,1,2,3])for(const P of [365,30,7,1])for(const sc of ['de','base'])for(const c of [0,1,37,50,99,100]){
  const m=model(L,P,sc,c),N=sc==='de'?212:base;
  eq(m.N,N,'N');
  eq(m.join.v,L===0?(sc==='de'?0:97.3):100,`join L${L}${sc}`);
  eq(m.pts.v,L===0?0:Math.round(N*c/100),`pts L${L} c${c}`);
  eq(m.loc.v,L===0?0:Math.round(R*c/100),`loc L${L} c${c}`);
  const per=L===0?365:P; eq(m.per,per,'per');
  const mean=per/2; eq(m.lag.v,(Number.isInteger(mean)?mean:mean.toFixed(1))+'일 / '+per+'일','lag');
  eq(m.calls.v,L===0?'결합 불가':L===1?fmt(sc==='de'?212:Math.ceil(base/20))+'회':'1회','calls');
  eq(m.now.v,L>=2?'가능':'불가','now');
}
console.log(`검산 ${n}건, 불일치 ${fail}건`);
// 경계값 표
for(const [L,P,sc,c] of [[0,365,'de',100],[3,1,'de',100],[3,1,'de',0],[1,30,'base',60],[2,7,'base',100],[3,365,'base',0]]){
 const m=model(L,P,sc,c);console.log(JSON.stringify({L,P,sc,c,join:m.join.v,pts:m.pts.v,calls:m.calls.v,loc:m.loc.v,now:m.now.v,lag:m.lag.v}))}
process.exit(fail?1:0)
