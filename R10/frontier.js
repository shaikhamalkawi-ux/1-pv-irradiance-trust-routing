/* Original generic, local-only implementation. A swap is one removal + one addition. */
function fsum(xs){let s=0,c=0;for(let x of xs){let t=s+x;c+=Math.abs(s)>=Math.abs(x)?(s-t)+x:(x-t)+s;s=t}return s+c}
function frontierModel(rows,L=200,U=1300,cap=.5,useGroups=true){
 if(!Array.isArray(rows)||!rows.length||rows.length>20000||!(L>0&&U>L&&cap>=0&&cap<1)||rows.some(r=>r.length<2||!Number.isFinite(r[0])||!Number.isFinite(r[1])||r[0]<0))throw Error("Need 1–20,000 finite paired rows, nonnegative GHI, valid gate and cap.");
 const nom=rows.map(r=>r[0]>=L&&r[0]<U),K=nom.filter(Boolean).length;if(!K)throw Error("No nominally admitted records.");
 const nominal=fsum(rows.filter((_,i)=>nom[i]).map(r=>r[1]))/K,s=Math.sign(nominal);
 const a=rows.map((r,i)=>({i,nom:nom[i],a:r[0]?(L-r[0])/r[0]:Infinity,b:r[0]?(U-r[0])/r[0]:Infinity,w:s*r[1],group:useGroups?String(r[2]??"all"):"all"}));
 const base=fsum(a.filter(r=>r.nom).map(r=>r.w)),es=[...new Set([0,cap,...a.flatMap(r=>[Math.abs(r.a),Math.abs(r.b)]).filter(v=>v<=cap)])].sort((a,b)=>a-b);
 const cache=new Map();
 function profile(e,right=false){
  if(e<0||e>cap||right&&e===cap)throw Error("Invalid evaluation error.");
  const key=e+"|"+right;if(cache.has(key))return cache.get(key);
  const groups=new Map();
  for(const r of a){if(!Number.isFinite(r.a))continue;let M=(right?-e>r.a:-e>=r.a)&&e<r.b,V=e>=r.a&&(right?-e<=r.b:-e<r.b);if(r.nom&&!M||!r.nom&&V){if(!groups.has(r.group))groups.set(r.group,[[],[]]);groups.get(r.group)[r.nom?0:1].push(r)}}
  let swaps=[];
  for(const [R,A] of groups.values()){R.sort((a,b)=>b.w-a.w||a.i-b.i);A.sort((a,b)=>a.w-b.w||a.i-b.i);for(let j=0;j<Math.min(R.length,A.length);j++){let gain=R[j].w-A[j].w;if(gain>0)swaps.push({r:R[j],a:A[j],gain})}}
  swaps.sort((a,b)=>b.gain-a.gain);
  function loss(B,t=0){if(!Number.isInteger(B)||B<0||t<0)throw Error("Invalid budget or target.");let values=[base,-t*K];for(let j=0;j<Math.min(B,swaps.length);j++)values.push(-swaps[j].r.w,swaps[j].a.w);return fsum(values)}
  function first(t=0){if(loss(0,t)<=0)return 0;if(loss(swaps.length,t)>0)return null;let lo=1,hi=swaps.length;while(lo<hi){let m=(lo+hi)>>1;if(loss(m,t)<=0)hi=m;else lo=m+1}return lo}
  function witness(B,t=0){const ss=swaps.slice(0,B);return {swaps:ss.length,changedIndicators:2*ss.length,margin:loss(B,t)/K,remove:ss.map(x=>x.r.i),add:ss.map(x=>x.a.i)}}
  const p={loss,first,witness};cache.set(key,p);return p;
 }
 function inverse(B,t=0){
  const bad=i=>profile(es[i],i<es.length-1).loss(B,t)<=0;
  if(!bad(es.length-1))return {radius:null,attained:null,witnessError:cap,...profile(cap).witness(B,t)};
  let lo=0,hi=es.length-1;while(lo<hi){let m=(lo+hi)>>1;if(bad(m))hi=m;else lo=m+1}
  const r=es[lo],at=profile(r).loss(B,t)<=0,e=at?r:r+(es[lo+1]-r)/2,w=profile(e).witness(B,t);
  if(w.margin>0)throw Error("Numerical endpoint ambiguity; increase precision offline.");
  return {radius:r,attained:at,witnessError:e,...w}
 }
 return {K,nominal,profile,inverse,cap};
}
if(typeof module!=="undefined")module.exports={frontierModel};
