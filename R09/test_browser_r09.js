const fs=require('fs'),vm=require('vm'),assert=require('assert');
const app=fs.readFileSync(process.argv[2],'utf8');const code=app.match(/<script>([\s\S]+)<\/script>/)[1];const ctx={module:{exports:{}}};vm.runInNewContext(code,ctx);const m=ctx.module.exports;
const rows=fs.readFileSync(process.argv[3],'utf8').trim().split('\n').map(JSON.parse);const frac=s=>s===null?null:s.includes('/')?Number(s.split('/')[0])/Number(s.split('/')[1]):Number(s);
let n=0;for(let z of rows){let q=m.criticalRadius(z.ghi.map((g,i)=>[g,z.contrast[i]]),z.lower,z.upper,frac(z.cap));for(let k of ['fixed','variable','gain']){let a=q.models[k],e=z.expected[k],r=frac(e.radius);assert(r===null?a.radius===null:a.radius!==null&&Math.abs(r-a.radius)<2e-12,JSON.stringify({z,k,a,e}));assert.strictEqual(a.attained,e.attained);n++}}
console.log(JSON.stringify({goldenCases:rows.length,checks:n,passed:n,failed:0}));
