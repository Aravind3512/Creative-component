import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import { renderMain } from './main_slides.mjs';
import { finalizePresentation, applyPresentationChartFont } from '/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1024.11018/skills/presentations/container_tools/artifact_tool_utils.mjs';

const ROOT='/Users/aravindadari/Documents/Codex/2026-09-20/i-a';
const BASE=path.join(ROOT,'outputs/presentations');
const BUILD=path.join(BASE,'build');
const FINAL=path.join(BASE,process.env.DECK_OUTPUT_DIR || 'revised');
const SKILL='/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1024.11018/skills/presentations';
const PY='/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
process.env.RUNTIME_NODE_MODULES='/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const content=JSON.parse(await fs.readFile(path.join(BUILD,'content.json'),'utf8'));
const P=Presentation.create({slideSize:{width:1280,height:720}});
const C={bg:'#FFFFFF',ink:'#152B40',muted:'#516476',teal:'#0F766E',light:'#DDF3EF',amber:'#AF6A12',warm:'#FFF0D5',line:'#C9D1D5',white:'#FFFFFF',red:'#A2403D'};
const FONT='Arial';
const tableOwners=[];
const chartOwners=[];
function text(s,t,x,y,w,h,size=28,color=C.ink,bold=false,align='left'){
  const a=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
  a.text=t;a.text.style={typeface:FONT,fontSize:size,color,bold,alignment:align,verticalAlignment:'top',wrap:'square',autoFit:'none',insets:0};return a;
}
function rect(s,x,y,w,h,fill=C.white,line=C.line){return s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill:line,width:1}});}
function rule(s,x,y,w,color=C.line){return s.shapes.add({geometry:'connector',kind:'straight',position:{left:x,top:y,width:w,height:0},line:{fill:color,width:1.5}});}
function node(s,label,x,y,w=176,h=74,fill=C.light,color=C.teal){
 const a=rect(s,x,y,w,h,fill,color);a.text=label;a.text.style={typeface:FONT,fontSize:25,color,bold:true,alignment:'center',verticalAlignment:'middle',insets:10};return a;
}
function link(s,a,b,dashed=false,color=C.teal,from='right',to='left'){
 return s.shapes.connect(a,b,{kind:from==='right'?'straight':'elbow',fromSide:from,toSide:to,line:{style:dashed?'dashed':'solid',fill:color,width:2.5},tail:{type:'arrow',width:'med',length:'med'}});
}
function label(s,t,x,y,w=600,color=C.muted,size=20){return text(s,t,x,y,w,Math.min(48,716-y),size,color);}
function bullets(s,items,x=64,y=210,w=340,size=27,step=112){
 items.forEach((v,i)=>{const a=text(s,'',x,y+i*step,w,step-12,size);a.text=[{bulletCharacter:'•',marginLeft:26,indent:-20,runs:[v]}];});
}
function base(n,title=content[n-1].title,dark=false){
 const s=P.slides.add();s.background.fill=C.white;
 text(s,title,64,52,1152,116,n===1?56:(title.length>54?41:45),C.ink,true);
 if(n!==1&&n!==24){rule(s,64,174,76,C.teal);}
 const foot=n>24?`SC_CC_1 · Technical backup ${String(n-24).padStart(2,'0')}`:'SC_CC_1 · Demo 2';
 label(s,foot,64,678,700,C.muted,17);
 text(s,String(n).padStart(2,'0'),1164,675,52,28,18,C.muted,false,'right');
 s.speakerNotes.text=content[n-1].notes;
 return s;
}
function table(s,values,x,y,w,h,widths,size=24){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});
 t.styleOptions={headerRow:true,bandedRows:false};
 t.borders.assign({fill:C.line,width:0.7,style:'solid'});
 t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({textStyle:{typeface:FONT,fontSize:size,color:C.ink},margins:size<24?{left:6,right:6,top:1,bottom:1}:{left:12,right:10,top:4,bottom:4},fill:C.white});
 t.cells.block({row:0,column:0,rowCount:1,columnCount:values[0].length}).assign({fill:C.white,textStyle:{typeface:FONT,fontSize:size,bold:true,color:C.teal}});
 const index=P.slides.items.length;if(!tableOwners.includes(index))tableOwners.push(index);
 return t;
}
async function image(s,file,x,y,w,h,crop){
 const bytes=await fs.readFile(path.join(BASE,'assets',file));
 s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/jpeg',alt:`Actual English application screenshot: ${file.replaceAll('_',' ')}`,fit:'contain',...(crop?{crop}:{}),position:{left:x,top:y,width:w,height:h}});
}
function statement(s,t,x=470,y=570,w=730,color=C.teal){text(s,t,x,y,w,74,27,color,true);}

await renderMain({P,C,content,base,text,label,rule,node,link,rect,table,image,applyPresentationChartFont,chartOwners});

// 25 — Operations: semantic operation versus storage decision.
{
const s=base(25,'Operations, decisions and lifecycle');
table(s,[['Operation','Meaning'],['ADD','Introduce a supported scoped claim'],['REPLACE','Change a named claim with an expected old value'],['RETRACT','Withdraw an assertion with support'],['CONFIRM','Add support; not automatically a semantic change']],64,225,1152,297,[275,877],27);
text(s,'APPLY / PRESERVE / DEFER are decisions; NOOP alone is not justified preservation.',64,561,1152,76,28,C.amber,true);
}
// 26 — Technical graph algorithm.
{
const s=base(26,'Source-chain algorithms and limits');
const rows=[['Identity','Source + sender + exact message ID + timestamp'],['Bounds','At most 500 contexts; 10,000 predecessor declarations'],['Diagnostics','Missing parents; conflicts; branches; merges; cycles'],['Sequence selection','Immediate edges; deterministic longest path'],['Limit','Structure alone grants no semantic validity or quota credit']];
table(s,[['Check','Contract'],...rows],64,220,1152,376,[292,860],26);
label(s,'Invalid duplicate identities and cycles fail explicitly; older ancestry may remain unknown.',64,629,1152,C.amber,22);
}
// 27 — Pilot research stays clearly silver/development evidence.
{
const s=base(27,'Pilot annotations and evaluation exposure');
text(s,'8 / 15',64,230,380,100,80,C.teal,true);text(s,'early category agreements',64,344,370,78,31);
text(s,'7 cancellation disagreements',500,235,700,48,31,C.amber,true);
text(s,'Separated lifecycle, current claims and retained history',500,302,700,100,29);
rule(s,64,442,1152);
bullets(s,['Later passes clarified axes and retained disagreement.','All 15 exploratory pairs had been inspected before splitting.','These are silver consistency checks, not independent accuracy.'],64,480,1152,27,54);
}
// 28 — Original targets, never a progress percentage.
{
const s=base(28,'Collection and original research coverage');
table(s,[['Target per source family','Required'],['Eligible real revision pairs','50'],['Development groups','10'],['Reserved groups','10'],['Sequences with at least three real versions','3']],64,223,1152,310,[920,232],28);
text(s,'One bounded WZDx development pair ≠ global benchmark completion',64,574,1152,62,29,C.amber,true);
label(s,'Repeated captures and authored examples cannot satisfy these real-data targets.',64,637,1152,C.muted,22);
}
// 29 — Budget math and terminal outcomes.
{
const s=base(29,'Actual attempts and call-budget accounting');
table(s,[['Accounting','Retained value'],['Qualification / study reservations','14 / 0'],['Qualification / study / total ceilings','16 / 88 / 104'],['13 cases × at most 6 calls','78 ≤ 88'],['15 cases × at most 6 calls','90 > 88'],['C2 rejection accounting','Unresolved; no automatic restart']],64,222,1152,354,[690,462],28);
label(s,'O1, Q2 and C2 are retained outcomes; stopped reservations cannot be reused.',64,617,1152,C.amber,23);
}
// 30 — No bypass from selected view to mutation.
{
const s=base(30,'Safe-view and real-domain trust boundaries');
const ns=['Projection','Admission','Pair certificate','Source packet'].map((v,i)=>node(s,v,64+i*294,225,260,85));for(let i=0;i<3;i++)link(s,ns[i],ns[i+1]);
text(s,'Bound to original capture, feature identity and processing code',64,365,1152,54,31,C.ink,true);
bullets(s,['Reject scope drift and oversized packets without truncation.','Keep source facts separate from mechanical labels and reference answers.','Current real-domain gateway: deterministic only; application disabled.'],64,454,1152,27,62);
}
// 31 — Complete B01–B14; split rows into two readable native tables.
{
const s=base(31,'Resolved defects and instrumentation limits');
const rows=[['B01','Source-scoped identity'],['B02','Content-bound deduplication'],['B03','Header-only CAP cancellation'],['B04','Correct graph coverage counting'],['B05','Invalidate stale UI results'],['B06','Registry race protection'],['B07','Pending-context classification'],['B08','Bound decompression output'],['B09','Reject incomplete streams'],['B10','Retain charges after decode failure'],['B11','Block scope drift and oversize'],['B12','Classify permission rejection'],['B13','Add scoped outcome measures'],['B14','Transfer checks and actual counts']];
table(s,[['ID','Correction / protection'],...rows.slice(0,7)],64,220,548,368,[82,466],23);
table(s,[['ID','Correction / protection'],...rows.slice(7)],668,220,548,368,[82,466],23);

}
// 32 — All 26 feature IDs visible; code/evidence links stay in native notes.
{
const s=base(32,'Feature-to-slide implementation trace');
const names=['Typed proposal','Atomic executor','NWS ingest','SQLite run history','Explicit demo fallback','Four-source workspace','Single-alert analysis','Bounded capture','Registry safeguards','Reference graph','Ancestry grouping','Source-policy adapters','Chain diagnostics','Protocol inspection UI','Scoped claim contract','Scoped comparison UI','Selected-feature proof','Real four-field report','Two model stages','Attempt/runtime guard','Atomic research store','Recovery/history UI','Silver pilots/contracts','Five comparison methods','Scoped scorecard','ISU setup bundle'];
const refs=['03','03,14','03,05','03,15','03','05','05–06','06','06,10','07–08','07–08','05,07','07','07,26','09','09,12','10–11','11–12,19','13,16','16,22','14–15','15,19','27','17','18–19','22–23'];
const rows=names.map((name,i)=>[`F${String(i+1).padStart(2,'0')}`,name,refs[i]]);
table(s,[['ID','Capability','Slide'],...rows.slice(0,13)],64,210,548,427,[69,376,103],19);
table(s,[['ID','Capability','Slide'],...rows.slice(13)],668,210,548,427,[69,376,103],19);
}
// 33 — Complete risk register, with acceptance details in notes.
{
const s=base(33,'Acceptance gates and remaining risks');
const risks=[['R01','Qualify the target server/model workload'],['R02','Complete the real-model integration'],['R03','Resolve C2 rejection accounting'],['R04','Run the study and isolated reference stages'],['R05','Expand source, context and sequence coverage'],['R06','Assess correlated model judgments'],['R07','Verify reproduction on the target system'],['R08','Validate source availability and active periods']];
table(s,[['Risk','Next validation priority'],...risks],64,220,1152,389,[135,1017],25);

}
// 34 — Actual server-readiness distinctions.
{
const s=base(34,'Reproduction, persistence and ISU/Nova setup');
table(s,[['Prepared foundation','Target qualification steps'],['Local Mac and clean-source checks','Fresh target install + inference'],['Python 3.9-compatible ISU bundle','Linux isolation + GPU behavior'],['Pinned runtime; separated outputs','Nova scheduler/container/GPU route'],['Lossless registry snapshots','Complete real-workflow reproduction']],64,225,1152,331,[576,576],26);

}
// 35 — Historical emphasis does not imply exclusive component ownership.
{
const s=base(35,'Contribution credits and client communication');
text(s,'Aravind Adari',64,225,525,48,34,C.teal,true);text(s,'Sai Ujwal',670,225,546,48,34,C.teal,true);
bullets(s,['Source history and provenance','Dataset validation and preparation','Grouping and exposure safeguards'],64,300,525,27,65);
bullets(s,['Research interface and replay','Model stages and pipeline controls','Methods and regression validation'],670,300,546,27,65);
rule(s,64,528,1152);text(s,'Shared review, testing and documentation',64,554,1152,47,29,C.ink,true);

}
// 36 — Actual retained timeout metadata supports the demonstration fallback.
{
const s=base(36,'Retained model history for the demo');
label(s,'Actual Q2 real-input attempt',64,195,1152,C.teal,24);
await image(s,'q2_failure.jpg',64,247,1152,393,{left:0.29,top:0.20,right:0.045,bottom:0.16});
}

await fs.mkdir(path.join(BUILD,'renders'),{recursive:true});await fs.mkdir(FINAL,{recursive:true});
const proto=P.toProto();
await fs.writeFile(path.join(BUILD,'presentation.json'),JSON.stringify(proto));
for(let i=0;i<P.slides.items.length;i++){
 if(process.env.RENDER_ONLY && !process.env.RENDER_ONLY.split(',').map(Number).includes(i+1))continue;
 const s=P.slides.items[i];const stem=`slide-${String(i+1).padStart(2,'0')}`;
 const png=await P.export({slide:s,format:'png',scale:1.5});
 await fs.writeFile(path.join(BUILD,'renders',stem+'.png'),new Uint8Array(await png.arrayBuffer()));
 const layout=await s.export({format:'layout'});await fs.writeFile(path.join(BUILD,'renders',stem+'.layout.json'),await layout.text());
 console.log(`Rendered ${i+1}/36`);
}
if(process.env.RENDER_REFRESH_ONLY==='1')process.exit(0);
// PDF is assembled from the reviewed full-resolution render set by export_pdf.py.
// The bundled renderer currently lacks its #standard-fonts/Helvetica PDF module.
const candidate=path.join(BUILD,'candidate.pptx');await (await PresentationFile.exportPptx(P)).save(candidate);
const receipt=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:path.join(FINAL,'SC_CC_1_demo2_slides.pptx'),pythonExecutable:PY,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tableOwners.flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:36,requiredNativeTableOwnerSlides:tableOwners,requiredNativeChartOwnerSlides:chartOwners,materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(BUILD,'review_validation.json')});
await fs.writeFile(path.join(BUILD,'requirements.json'),JSON.stringify({explicitTotalSlideCount:36,tableOwners,chartOwners,fontPolicy:{basis:'design',families:[FONT]}},null,2));
console.log(JSON.stringify(receipt));
