const fs=require("fs"),vm=require("vm"),assert=require("assert");
const html=fs.readFileSync(process.argv[2],"utf8");
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
let saved=null,download=null,plot=0;
const g=new Proxy({}, {get:(o,k)=>o[k]??(()=>{plot++}),set:(o,k,v)=>(o[k]=v,true)});
const els={};
for(const m of html.matchAll(/<(input|select|textarea|button|div|canvas|p)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){
 const id=m[3],value=(m[2].match(/value="([^"]*)"/)||[])[1]??"";
 els[id]={_value:String(value),get value(){return this._value},set value(v){this._value=String(v)},innerHTML:"",textContent:"",disabled:false,width:1050,height:395,handlers:{},addEventListener(k,f){this.handlers[k]=f},getContext:()=>g};
}
els.preset.value="manufacturing";
const sandbox={document:{getElementById:id=>els[id],createElement:()=>({click(){download=this.download}})},Blob,URL:{createObjectURL:b=>{saved=b;return"blob:synthetic"},revokeObjectURL:()=>{}},setTimeout:f=>f(),console};
vm.createContext(sandbox);vm.runInContext(script,sandbox);
async function go(){
 let results=[];
 for(const k of ["manufacturing","water_monitoring","laboratory_quality","photovoltaics"]){
  els.preset.value=k;els.preset.handlers.change();assert(!els.status.textContent,els.status.textContent);
  assert(els.results.innerHTML.includes("Group-preserving"));
  els.save.handlers.click();let j=JSON.parse(await saved.text());assert(j.version==="1.0.0"&&j.models.length===2&&j.curve_complete&&j.models[0].curve.length===j.nominal_count+1);
  assert(j.models[0].worst_margin_at_error<=j.models[1].worst_margin_at_error+1e-12);
  results.push({preset:k,K:j.nominal_count,global:j.models[0].certificate.radius,group:j.models[1].certificate.radius,unit:j.contrast_units});
 }
 els.budget.value="0";els.reserve.value="0";els.run.handlers.click();assert((els.results.innerHTML.match(/No loss through cap/g)||[]).length===2);
 els.rows.value="measurement,contrast,group\nNaN,2,line";els.run.handlers.click();assert(els.status.textContent.includes("Invalid measurement"));assert(els.save.disabled);
 assert(plot>0&&download==="threshold-frontier-v1.0.0.json");
 console.log(JSON.stringify({preset_checks:4,zero_budget:true,invalid_input_rejected:true,certificate_export:true,chart_calls:plot,results}));
}
go().catch(e=>{console.error(e);process.exit(1)});
