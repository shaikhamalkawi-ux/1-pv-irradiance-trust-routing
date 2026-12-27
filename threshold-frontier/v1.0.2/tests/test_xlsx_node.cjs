const fs=require('fs'),vm=require('vm'),assert=require('assert'),{xml2js}=require('xml-js');
function wrap(n){
  const kids=(n.elements||[]).filter(x=>x.type==='element').map(wrap);
  const names=(x)=>x.name?.split(':').pop();
  return {name:n.name,children:kids,textContent:(n.elements||[]).map(e=>e.type==='text'?e.text:e.type==='element'?wrap(e).textContent:'').join(''),getAttribute:k=>n.attributes?.[k]??null,getAttributeNS:(ns,k)=>n.attributes?.['r:'+k]??null,getElementsByTagNameNS:(ns,k)=>kids.flatMap(x=>[...(names(x)===k?[x]:[]),...x.getElementsByTagNameNS(ns,k)])}
}
class Parser{parseFromString(t){let d=xml2js(t,{compact:false});let w=wrap(d);w.getElementsByTagName=k=>w.getElementsByTagNameNS('*',k);return w}}
const html=fs.readFileSync('docs/frontier.html','utf8');
const code=html.slice(html.indexOf('async function xlsxRows'),html.indexOf('let importGeneration'));
const ctx=vm.createContext({TextDecoder,Uint8Array,DataView,Blob,DecompressionStream,DOMParser:Parser,console});
vm.runInContext(code,ctx);
const f=fs.readFileSync('docs/TDRF_Input_Template.xlsx');
const JSZip=require('jszip');
async function altered(fn){const z=await JSZip.loadAsync(f);await fn(z);return z.generateAsync({type:'nodebuffer',compression:'DEFLATE'})}
async function changeSheet(z,fn){const name='xl/worksheets/sheet1.xml';z.file(name,fn(await z.file(name).async('string')))}

(async()=>{const x=await ctx.xlsxRows(f);assert.equal(x.count,9);assert.equal(x.sheet,'Data');const clean=x.csv.replaceAll('"','');assert.equal(clean,fs.readFileSync('examples/photovoltaics.csv','utf8').trim());await assert.rejects(ctx.xlsxRows(Buffer.from('invalid')),/size/);
const formula=await altered(z=>changeSheet(z,t=>t.replace(/(<(?:\w+:)?c\b[^>]*r="A2"[^>]*>)/,'$1<x:f>1+1</x:f>')));await assert.rejects(ctx.xlsxRows(formula),/Formula/);
const missing=await altered(z=>changeSheet(z,t=>t.replace(/<(?:\w+:)?c\b[^>]*r="B2"[^>]*>[\s\S]*?<\/(?:\w+:)?c>/,'')));await assert.rejects(ctx.xlsxRows(missing),/Invalid measurement/);
const macro=await altered(z=>z.file('xl/vbaProject.bin','synthetic macro marker'));await assert.rejects(ctx.xlsxRows(macro),/Macros/);
const legacy=await altered(z=>z.remove('xl/workbook.xml'));await assert.rejects(ctx.xlsxRows(legacy),/missing/);
const stored=await (await JSZip.loadAsync(f)).generateAsync({type:'nodebuffer',compression:'STORE'});assert.equal((await ctx.xlsxRows(stored)).csv,x.csv);
console.log(JSON.stringify({actual_template_rows:x.count,sheet:x.sheet,exact_CSV_equivalence:true,malformed_ZIP_rejected:true,formula_rejected:true,missing_value_rejected:true,macro_rejected:true,missing_workbook_rejected:true,stored_and_deflated_identical:true,environment:"Node XML DOM adapter + native ZIP/deflate"}));})().catch(e=>{console.error(e);process.exit(1)})
