const fs=require("fs"),vm=require("vm"),assert=require("assert");
const html=fs.readFileSync(process.argv[2]||"docs/frontier.html","utf8");
let saved,download,plot=0;
const g=new Proxy({}, {get:(o,k)=>o[k]??(()=>{plot++}),set:(o,k,v)=>(o[k]=v,true)});
class Element {
 constructor(tag="div",value=""){this.tag=tag;this._value=String(value);this.children=[];this.dataset={};this.handlers={};this.attrs={};this.innerHTML="";this.textContent="";this.disabled=false;this.hidden=false;this.width=1050;this.height=395}
 get value(){return this._value} set value(v){this._value=String(v)}
 setAttribute(k,v){this.attrs[k]=String(v)}
 addEventListener(k,f){this.handlers[k]=f}
 append(...nodes){nodes.forEach(n=>{n.parent=this;this.children.push(n)})}
 replaceChildren(...nodes){this.children=[];this.append(...nodes)}
 remove(){this.parent.children=this.parent.children.filter(x=>x!==this)}
 querySelectorAll(tag){return this.children.flatMap(n=>[...(n.tag===tag?[n]:[]),...n.querySelectorAll(tag)])}
 querySelector(tag){return this.querySelectorAll(tag)[0]}
 getContext(){return g} scrollIntoView(){}
 click(){if(this.tag==="a")download=this.download;else this.handlers.click?.()}
}
const els={};
for(const m of html.matchAll(/<(input|select|textarea|button|div|canvas|p|tbody|section)\b([^>]*\bid="([^"]+)"[^>]*)>/g)){
 const id=m[3],value=(m[2].match(/value="([^"]*)"/)||[])[1]??"";els[id]=new Element(m[1],value);
}
els.preset.value="manufacturing";
vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],vm.createContext({document:{getElementById:id=>els[id],createElement:t=>new Element(t)},Blob,URL:{createObjectURL:b=>{saved=b;return"blob:synthetic"},revokeObjectURL:()=>{}},setTimeout:f=>f(),console}));
const run=()=>{els.run.click();assert(!els.status.textContent,els.status.textContent)};
const result=async()=>{els.save.click();return JSON.parse(await saved.text())};
async function go(){
 let reports=[];
 for(const preset of ["manufacturing","water_monitoring","laboratory_quality","photovoltaics"]){
  els.preset.value=preset;els.preset.handlers.change();assert(!els.status.textContent,els.status.textContent);
  const t=await result();assert(t.version==="1.0.2"&&els.tableBody.children.length>=8);assert(t.models[0].worst_margin_at_error<=t.models[1].worst_margin_at_error+1e-12);
  els.csvMode.click();run();assert.deepEqual(await result(),t);
  els.tableMode.click();run();assert.deepEqual(await result(),t);
  reports.push({preset,K:t.nominal_count,table_csv_identical:true,global:t.models[0].certificate.radius,group:t.models[1].certificate.radius});
 }
 els.clearRows.click();assert(els.tableBody.children.length===1);
 for(const [i,row] of [[200,3,"day-A"],[250,2,"day-A"],[195,-4,"day-A"]].entries()){
  if(i)els.addRow.click();
  els.tableBody.children[i].querySelectorAll("input").forEach((el,j)=>{el.value=row[j];el.handlers.input()});
 }
 els.lower.value=200;els.upper.value=1300;els.reserve.value=0;els.budget.value=1;run();assert((await result()).nominal_count===2);
 assert(els.plainResult.innerHTML.includes("A is nominally ahead"));
 els.tableBody.children[2].querySelector("button").click();run();assert(els.tableBody.children.length===2);
 els.addRow.click();els.tableBody.children[2].querySelectorAll("input")[1].value=2;
 els.run.click();assert(els.status.textContent.includes("Invalid measurement")&&els.save.disabled);
 els.startPV.click();assert(!els.status.textContent);
 els.budget.value=0;els.reserve.value=0;run();assert((await result()).models.every(m=>m.certificate.status==="censored_through_cap"));
 els.csvMode.click();els.rows.value="measurement,contrast,group\nNaN,2,line";els.run.click();assert(els.status.textContent.includes("Invalid measurement")&&els.save.disabled);
 assert(plot>0&&download==="threshold-frontier-v1.0.2.json");
 els.startPV.click();els.report.click();const report=await saved.text();
 assert(download==="TDRF_Engineering_Report.html"&&report.includes("Engineering decision report")&&report.includes("Conditional robustness")&&report.includes("Print / Save PDF")&&report.includes("No target loss through the declared cap")===false);
 els.budget.value=3;els.budget.handlers.input();assert(els.save.disabled&&els.report.disabled);run();assert(!els.report.disabled);
 els.tableBody.children[0].querySelectorAll("input")[0].value="181";els.tableBody.children[0].querySelectorAll("input")[0].handlers.input();assert(els.report.disabled&&els.save.disabled);run();
 els.clearRows.click();assert(els.report.disabled&&els.save.disabled);
 els.startPV.click();els.units.value="<script>bad</script>";els.units.handlers.input();run();els.report.click();assert((await saved.text()).includes("&lt;script&gt;bad&lt;/script&gt;"));
 console.log(JSON.stringify({test_environment:"Node VM with instrumented DOM",preset_table_csv_equivalence:reports,manual_input:true,add_remove_clear:true,invalid_input:true,zero_budget:true,optional_export:true,engineering_report:true,stale_exports_blocked:true,report_html_escaped:true,chart_calls:plot},null,2));
}
go().catch(e=>{console.error(e);process.exit(1)});
