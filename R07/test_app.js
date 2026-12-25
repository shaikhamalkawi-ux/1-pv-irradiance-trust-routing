const fs=require('fs'),vm=require('vm'),assert=require('assert');const s=fs.readFileSync(process.argv[2],'utf8').match(/<script>([\s\S]+)<\/script>/)[1];let ctx={module:{exports:{}}};vm.runInNewContext(s,ctx);const a=ctx.module.exports;let n=0;
for(let k=0;k<=4;k++){let r=a.fixed([1,4],[-3,2,4,5],2+k);assert(r.lo<=r.hi);n++}
assert.throws(()=>a.fixed([],[],0));assert.throws(()=>a.parse("a,2"));assert.throws(()=>a.decision([[10,1]],.1));n+=3;
let r=a.sensor(a.parse("205,190\n,800\n340,342",true));assert(r.a===2&&r.b===2&&r.one===2&&r.pdiff===1);n++;
let q=a.queue([[8,2],[6,6],[5,5],[4,4],[3,3],[2,1]],34);assert(q.k===2&&q.replaced===1);n++;
let d=a.decision([[185,-5],[195,-8],[200,2],[210,3],[310,4],[900,5],[1280,-3],[1310,-9]],.1);assert(d.fixed.lo<=d.mean&&d.mean<=d.fixed.hi&&d.gain.lo<=d.mean&&d.mean<=d.gain.hi);n++;
console.log(JSON.stringify({passed:n,failed:0,example:d},null,2))
