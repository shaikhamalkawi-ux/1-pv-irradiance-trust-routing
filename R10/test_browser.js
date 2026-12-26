const fs=require('fs'),{frontierModel}=require('./frontier.js');
const xs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));let passed=0;
for(const x of xs){
 const f=frontierModel(x.g.map((g,i)=>[g,x.d[i],x.groups[i]])),res=f.inverse(x.budget,x.target);
 if(res.radius!==null&&x.radius!==null?Math.abs(res.radius-x.radius)>1e-12:res.radius!==x.radius)throw Error('radius '+JSON.stringify({x,res}));
 if(res.attained!==x.attained||Math.abs(f.profile(.5).loss(x.budget,x.target)/f.K-x.cap_min_margin)>1e-9)throw Error('endpoint or cap '+JSON.stringify({x,res}));
 passed++;
}
console.log(JSON.stringify({golden:xs.length,passed,checks:3*passed}));
