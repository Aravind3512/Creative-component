import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import { finalizePresentation, applyPresentationChartFont } from '/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1024.11018/skills/presentations/container_tools/artifact_tool_utils.mjs';

const ROOT='/Users/aravindadari/Documents/Codex/2026-09-20/i-a';
const BASE=path.join(ROOT,'outputs/presentations');
const BUILD=path.join(BASE,'build');
const FINAL=path.join(BASE,'final');
const SKILL='/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1024.11018/skills/presentations';
const PY='/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
process.env.RUNTIME_NODE_MODULES='/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const content=JSON.parse(await fs.readFile(path.join(BUILD,'content.json'),'utf8'));
const P=Presentation.create({slideSize:{width:1280,height:720}});
const C={bg:'#F8F7F2',ink:'#152B40',muted:'#516476',teal:'#0F766E',light:'#DDF3EF',amber:'#AF6A12',warm:'#FFF0D5',line:'#C9D1D5',white:'#FFFFFF',red:'#A2403D'};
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
 const s=P.slides.add();s.background.fill=dark?C.ink:C.bg;
 text(s,title,64,52,1152,116,n===1?56:(title.length>54?41:45),dark?C.white:C.ink,true);
 if(n!==1&&n!==24){rule(s,64,174,1152,dark?'#667B8C':C.line);}
 const foot=n>24?`SC_CC_1 · Technical backup ${String(n-24).padStart(2,'0')}`:'SC_CC_1 · Demo 2';
 label(s,foot,64,678,700,dark?'#BDCFD7':C.muted,17);
 text(s,String(n).padStart(2,'0'),1164,675,52,28,18,dark?'#BDCFD7':C.muted,false,'right');
 s.speakerNotes.text=content[n-1].notes;
 return s;
}
function table(s,values,x,y,w,h,widths,size=24){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});
 t.styleOptions={headerRow:true,bandedRows:false};
 t.borders.assign({fill:C.line,width:0.7,style:'solid'});
 t.cells.block({row:0,column:0,rowCount:values.length,columnCount:values[0].length}).assign({textStyle:{typeface:FONT,fontSize:size,color:C.ink},margins:size<24?{left:6,right:6,top:1,bottom:1}:{left:12,right:10,top:4,bottom:4},fill:C.white});
 t.cells.block({row:0,column:0,rowCount:1,columnCount:values[0].length}).assign({fill:C.ink,textStyle:{typeface:FONT,fontSize:size,bold:true,color:C.white}});
 const index=P.slides.items.length;if(!tableOwners.includes(index))tableOwners.push(index);
 return t;
}
async function image(s,file,x,y,w,h){
 const bytes=await fs.readFile(path.join(BASE,'assets',file));
 s.images.add({blob:bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.byteLength),contentType:'image/jpeg',alt:`Actual English application screenshot: ${file.replaceAll('_',' ')}`,fit:'contain',position:{left:x,top:y,width:w,height:h}});
}
function statement(s,t,x=470,y=570,w=730,color=C.teal){text(s,t,x,y,w,74,27,color,true);}

// 01 — Cover: the research question, with no decorative imagery.
{
const s=base(1,'Can Language Models Understand\nWhat an Update Actually Changes?',true);
text(s,'Demo 2: progress beyond the controlled prototype',64,298,1100,64,31,'#BDCFD7');
text(s,'SC_CC_1',64,443,450,40,28,'#80D3C3',true);
text(s,'Sai Ujwal  ·  Aravind Adari',64,492,1050,45,30,C.white);
text(s,'October 27, 2026',64,560,1050,40,26,'#BDCFD7');
}
// 02 — A specific update, three possible effects.
{
const s=base(2);bullets(s,content[1].bullets);
const u=node(s,'New message',470,240,198,82,C.white,C.ink);
const ch=node(s,'Change',870,220,280,74);
const pr=node(s,'Preserve',870,340,280,74,C.white,C.ink);
const de=node(s,'Wait',870,460,280,74,C.warm,C.amber);
link(s,u,ch);link(s,u,pr,false,C.ink);link(s,u,de,true,C.amber);
label(s,'Authored concept: one update can affect facts differently',470,594,730);
}
// 03 — Exactly one Demo 1 comparison.
{
const s=base(3);bullets(s,content[2].bullets);
const t=table(s,[['Zone','Before','After'],['A','CLOSED','OPEN'],['B','CLOSED','CLOSED'],['C','CLOSED','CLOSED'],['D','CLOSED','CLOSED']],480,222,710,327,[142,284,284],28);
t.getCell(1,2).fill=C.light;
label(s,'Controlled prototype · supplied example zones',480,580,720);
}
// 04 — End-to-end architecture, with the incomplete route visibly dashed.
{
const s=base(4);
const ns=['Collect','Connect','Compare','Review','Update / wait'].map((v,i)=>node(s,v,64+i*234,238,202,82,i<3?C.light:C.warm,i<3?C.teal:C.amber));
for(let i=0;i<4;i++)link(s,ns[i],ns[i+1],i>=2,i>=2?C.amber:C.teal);
const rail=node(s,'Original source records · hashes · attempts · processing history',180,430,920,74,C.white,C.ink);
for(const n of [ns[0],ns[2],ns[4]])link(s,n,rail,false,C.muted,'bottom','top');
label(s,'Solid: implemented source/software stages',64,565,550,C.teal,23);
label(s,'Dashed: complete real-model route remains unfinished',650,565,566,C.amber,23);
label(s,'Supplied test workflows demonstrate controlled review and execution.',64,620,1152,C.muted,23);
}
// 05 — Source rules, rather than a grid of logos.
{
const s=base(5);
table(s,[['Source family','What identifies a related update'],['Weather · NWS','Declared message identity and references'],['Emergency · FEMA IPAWS','Declared links and cancellation rules'],['Transit · GTFS-Realtime','Affected routes/stops and separate time periods'],['Road work · WZDx','Event, location, direction and source update time']],64,225,1152,337,[413,739],28);
label(s,'IPAWS is an archive here; fetches are manual and bounded.',64,610,1152,C.muted,25);
}
// 06 — Evidence chain and retained failure.
{
const s=base(6);bullets(s,content[5].bullets,64,210,345,27,120);
const a=node(s,'Request',470,230,180,72);const b=node(s,'Original bytes',740,230,210,72);const c=node(s,'Hash + receipt',1000,230,210,72);
link(s,a,b);link(s,b,c);
const d=node(s,'Normalized version',740,425,220,80);const e=node(s,'Registry group',1000,425,210,80);
link(s,c,e,false,C.teal,'bottom','top');link(s,b,d,false,C.teal,'bottom','top');link(s,d,e);
label(s,'Failed request → retained failure record',470,572,740,C.amber,27);
label(s,'A hash checks bytes; it does not prove source truth.',470,620,740);
}
// 07 — Authored topology; never imply the UI already draws this graph.
{
const s=base(7);bullets(s,content[6].bullets,64,210,350,27,119);
const a=node(s,'Version A',470,255,184,75);const b=node(s,'Version B',760,255,184,75);
const c=node(s,'Version C',1010,215,190,75);const d=node(s,'Version D',1010,425,190,75,C.white,C.ink);
link(s,a,b);link(s,b,c);link(s,b,d);
const m=node(s,'Missing parent',470,465,228,74,C.warm,C.amber);link(s,m,a,true,C.amber,'top','bottom');
label(s,'Authored illustrative structure · candidate links, not semantic proof',470,584,740,C.muted,22);
}
// 08 — Saved-corpus counts; native editable chart.
{
const s=base(8);bullets(s,content[7].bullets,64,210,350,27,119);
const ch=s.charts.add('bar',{position:{left:470,top:215,width:720,height:300},categories:['IPAWS','NWS'],series:[{name:'Saved alerts',values:[65,48],fill:C.teal}],barOptions:{direction:'bar',grouping:'clustered'},hasLegend:false,dataLabels:{showValue:true,position:'outEnd',textStyle:{fontSize:24,color:C.ink}},xAxis:{minimumScale:0,maximumScale:70},chartFill:'none',plotAreaFill:'none'});
applyPresentationChartFont(ch,{fontFamily:FONT});chartOwners.push(8);
text(s,'15 candidate links',480,545,340,54,34,C.teal,true);text(s,'0 resolved three-message paths',870,545,340,80,30,C.amber,true);
label(s,'Historical saved CAP corpus · 113 records · not a current coverage count',470,627,740, C.muted,20);
}
// 09 — Native claim table makes scope concrete.
{
const s=base(9);bullets(s,content[8].bullets,64,210,350,27,119);
table(s,[['Claim field','Supplied example'],['Subject / fact','Road section · access status'],['Value','CLOSED'],['Location / direction','Selected segment · eastbound'],['Valid times','Two distinct periods retained'],['Evidence','Source version + citation']],470,220,730,350,[242,488],25);
label(s,'Authored example · unknown scope stays unknown',470,602,740,C.amber,23);
}
// 10 — Selection boundary is evidence, not an invented product screenshot.
{
const s=base(10);bullets(s,content[9].bullets,64,210,350,27,119);
text(s,'Saved feed',475,215,300,40,28,C.ink,true);
const a=node(s,'Permitted record',470,290,280,75);node(s,'Reserved sibling',470,405,280,65,C.warm,C.amber);node(s,'Reserved sibling',470,500,280,65,C.warm,C.amber);
const b=node(s,'Selected view',930,290,270,75);link(s,a,b);
label(s,'Parent hash + feature identity\n+ current permission check',900,408,300,C.muted,24);
label(s,'Evaluation exposure protection · reserved examples remain sealed',470,620,740,C.amber,22);
}
// 11 — Exact real-source values, including estimated/UTC qualifications.
{
const s=base(11);label(s,'Iowa DOT · IA-92 eastbound · retained real-source comparison',64,195,1152,C.teal,25);
table(s,[['Field','Earlier version','Later version'],['Estimated start (UTC)','Oct 19, 2026 · 13:00','Oct 14, 2026 · 13:00'],['Estimated end (UTC)','Oct 22, 2026 · 23:00','Oct 16, 2026 · 23:00'],['Vehicle impact','all-lanes-open','all-lanes-open'],['Event status','Not supplied','Unresolved; no inference']],64,255,1152,302,[306,423,423],26);
text(s,'Schedule changes only; these dates do not establish actual reopening.',64,591,1152,60,27,C.amber,true);
}
// 12 — Genuine current UI, plus comparison versus authority.
{
const s=base(12);bullets(s,content[11].bullets,64,218,350,27,119);
await image(s,'scoped_comparison.jpg',450,210,766,431);
label(s,'Actual application · supplied authored example · no catalog change',450,640,766,C.muted,19);
}
// 13 — Sequential handoff and two separate model passes.
{
const s=base(13);bullets(s,content[12].bullets,64,210,350,27,119);
const src=node(s,'Source evidence',540,215,600,66,C.white,C.ink);
const ann=node(s,'Pass 1\nPropose',500,350,270,108,C.warm,C.amber);const ver=node(s,'Pass 2\nVerify separately',900,350,270,108,C.warm,C.amber);
link(s,src,ann,false,C.ink,'bottom','top');link(s,src,ver,false,C.ink,'bottom','top');link(s,ann,ver,false,C.amber);
const st=node(s,'Retain both raw responses + disagreement',540,560,600,70,C.white,C.ink);link(s,ann,st,false,C.muted,'bottom','top');link(s,ver,st,false,C.muted,'bottom','top');
}
// 14 — Guard and transaction boundary.
{
const s=base(14);bullets(s,content[13].bullets,64,210,350,27,120);
const ins=['Permission','Proposal + review','Expected old state'].map((v,i)=>node(s,v,470+i*250,215,230,76,C.white,C.ink));
const gate=node(s,'Application checks',680,370,310,78);for(const n of ins)link(s,n,gate,false,C.muted,'bottom','top');
const pass=node(s,'Pass: save state + history together',470,545,400,76);const fail=node(s,'Reject: unchanged state',920,545,290,76,C.warm,C.amber);link(s,gate,pass,false,C.teal,'bottom','top');link(s,gate,fail,true,C.amber,'bottom','top');
}
// 15 — Durable execution/restart diagram.
{
const s=base(15);bullets(s,content[14].bullets,64,210,350,27,120);
const stages=['Saved input','Completed stage','Interrupted','Resume next stage'];
const sn=stages.map((v,i)=>node(s,v,660,215+i*103,430,68,i===2?C.warm:C.light,i===2?C.amber:C.teal));
for(let i=0;i<3;i++)link(s,sn[i],sn[i+1],i===1,i===1?C.amber:C.teal,'bottom','top');
// The vertical rail is an ordered stage history; no repeated HTTP call is implied.
label(s,'Completed artifacts are reused; failed raw attempts remain inspectable.',470,640,740,C.muted,22);
}
// 16 — Actual negative outcomes have equal visual weight.
{
const s=base(16);
const rows=[['O1','Actual calls on supplied tests','2 cases · 4 calls','Wrong unchanged-content edit blocked'],['Q2','Actual real-input call','180-second timeout · 0 response bytes','Verification and control not dispatched'],['C2','Actual cloud connection attempt','HTTP 401','Authentication failed; no model answer']];
rows.forEach((r,i)=>{const y=210+i*139;text(s,r[0],64,y,110,62,48,i===0?C.teal:C.amber,true);text(s,r[1],210,y,1000,40,28,C.ink,true);text(s,r[2],210,y+44,1000,36,25);text(s,r[3],210,y+83,1000,36,23,C.muted);if(i<2)rule(s,210,y+126,1000);});
label(s,'Operational evidence only · no model accuracy or completed study claim',64,643,1152,C.amber,22);
}
// 17 — Strategies as a native editable comparison table.
{
const s=base(17);
table(s,[['Strategy','Behavior'],['Preserve all','Keep the existing catalog'],['Metadata only','Compare selected source fields'],['Direct','Ask for an update directly'],['Structured','Require a typed proposal and checks'],['Aggressive replace all','Replace in an isolated offline comparison only']],64,220,1152,360,[330,822],28);
label(s,'20 authored family/method combinations · 8 fixture updates applied · no LLM study',64,613,1152,C.amber,23);
}
// 18 — Readable questions and authentic scorecard evidence.
{
const s=base(18);bullets(s,content[17].bullets,64,225,340,29,112);
await image(s,'scoped_scorecard.jpg',450,211,766,431);
label(s,'Actual application · supplied outcomes · structural agreement, not model accuracy',450,641,766,C.muted,19);
}
// 19 — Timed demo route; failure screenshot is not presented as success.
{
const s=base(19,'Demonstration: comparison, scoring and failure history');
const steps=[['0:00–0:50','Saved real-source comparison'],['0:50–1:45','Supplied-outcome scorecard'],['1:45–2:40','Retained real-input failure']];
steps.forEach((r,i)=>{text(s,r[0],64,223+i*118,340,42,30,C.teal,true);text(s,r[1],64,267+i*118,340,62,26);});
await image(s,'q2_failure.jpg',450,210,766,431);
label(s,'Actual application · saved Q2 failure · no new inference during the demo',450,641,766,C.muted,19);
}
// 20 — Root cause, change and protection, with no invented performance claim.
{
const s=base(20);
table(s,[['Problem','Correction','Protection'],['Registry changed after screening','Pin state; compare-and-swap at commit','Reject stale writes'],['Compressed output grew before cap check','Bound output during decoding','Stop excessive expansion'],['Compressed stream ended too early','Check EOF, checksum and trailer','Reject incomplete content']],64,230,1152,323,[360,430,362],26);
label(s,'Saved reproductions and regressions · current decoder is v2',64,600,1152,C.teal,24);
}
// 21 — Engineering practice and actual dated checks.
{
const s=base(21);
const steps=['Requirement','Bounded change','Regression + UI','Saved evidence','Checkpoint'];
const ns=steps.map((v,i)=>node(s,v,64+i*234,220,214,83,C.white,C.ink));for(let i=0;i<4;i++)link(s,ns[i],ns[i+1]);
text(s,'1,264',64,385,450,110,88,C.teal,true);text(s,'tests passed',64,504,450,54,33,C.ink,true);
text(s,'1 Linux-only skip · 21 subtests',610,391,590,50,30);
text(s,'Ruff passed · strict Mypy: 112 files',610,457,590,68,28);
label(s,'Latest saved product checks · October 24 snapshot · not a fresh rerun',64,621,1152,C.muted,23);
}
// 22 — Status categories with useful distinctions.
{
const s=base(22);
const rows=[['Working',C.teal,'Source inspection · bounded real comparison · supplied-test scoring'],['Needs proof',C.amber,'Real-model integration · final evaluation · repeatable server runs'],['Available, unused',C.ink,'Iowa State University Linux servers and Nova GPU access']];
rows.forEach((r,i)=>{const y=228+i*126;text(s,r[0],64,y,330,60,31,r[1],true);text(s,r[2],440,y,760,85,29);rule(s,64,y+105,1152);});
label(s,'An available GPU is not a qualified runtime or measured speed improvement.',64,632,1152,C.amber,23);
}
// 23 — Four conditional windows; not a replacement deadline.
{
const s=base(23);
const rows=[['Oct 28–Nov 10','Qualify server and model','Exit: target runtime proof'],['Nov 11–24','Connect workflow; freeze evaluation','Exit: real stage history + pinned setup'],['Nov 25–Dec 8','Compare methods; close data gaps','Exit: fixed results + coverage evidence'],['Dec 9–22','Reproduce results; review readiness','Exit: reproducible handoff + closure review']];
rows.forEach((r,i)=>{const y=217+i*99;text(s,r[0],64,y,315,44,29,C.teal,true);text(s,r[1],420,y,780,43,29,C.ink,true);text(s,r[2],420,y+44,780,36,23,C.muted);rule(s,64,y+85,1152);});
label(s,'Proposed windows depend on prior gates and the confirmed final course deadline.',64,633,1152,C.amber,22);
}
// 24 — Required close before the technical appendix.
{
const s=base(24,'Thank You / Questions',true);text(s,'Questions and feedback',64,300,1100,80,44,'#BDCFD7');text(s,'SC_CC_1',64,485,1100,45,30,'#80D3C3',true);text(s,'Sai Ujwal  ·  Aravind Adari',64,542,1100,55,30,C.white);
}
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
label(s,'Full trigger, correction, regression and limitations are in this slide’s notes.',64,625,1152,C.muted,22);
}
// 32 — All 26 feature IDs visible; code/evidence links stay in native notes.
{
const s=base(32,'Feature-to-slide implementation trace');
const names=['Typed proposal','Atomic executor','NWS ingest','SQLite run history','Explicit demo fallback','Four-source workspace','Single-alert analysis','Bounded capture','Registry safeguards','Reference graph','Ancestry grouping','Source-policy adapters','Chain diagnostics','Protocol inspection UI','Scoped claim contract','Scoped comparison UI','Selected-feature proof','Real four-field report','Two model stages','Attempt/runtime guard','Atomic research store','Recovery/history UI','Silver pilots/contracts','Five comparison methods','Scoped scorecard','ISU setup bundle'];
const refs=['03','03,14','03,06','03,15','03','05','05–06','06','06,10','07–08','07–08','05,07','07','07','09','09,12','10–11','11–12,19','13,16','16,22','14–15','15,19','18','17','18–19','22–23'];
const rows=names.map((name,i)=>[`F${String(i+1).padStart(2,'0')}`,name,refs[i]]);
table(s,[['ID','Capability','Slide'],...rows.slice(0,13)],64,210,548,427,[69,376,103],19);
table(s,[['ID','Capability','Slide'],...rows.slice(13)],668,210,548,427,[69,376,103],19);
}
// 33 — Complete risk register, with acceptance details in notes.
{
const s=base(33,'Acceptance gates and remaining risks');
const risks=[['R01','Unqualified server/model workload'],['R02','Incomplete real-model integration'],['R03','C2 rejection accounting unresolved'],['R04','Study and isolated references unrun'],['R05','Source/context/sequence gaps'],['R06','Correlated model judgments'],['R07','Target reproduction unverified'],['R08','Source availability; unknown active time']];
table(s,[['Risk','Outstanding issue'],...risks],64,220,1152,389,[135,1017],25);
label(s,'W1–W7 acceptance details in notes · original research closure remains open',64,637,1152,C.amber,22);
}
// 34 — Actual server-readiness distinctions.
{
const s=base(34,'Reproduction, persistence and ISU/Nova setup');
table(s,[['Available / demonstrated','Still unverified'],['Local Mac and clean-source checks','Fresh target install + inference'],['Python 3.9-compatible ISU bundle','Linux isolation + GPU behavior'],['Pinned runtime; separated outputs','Nova scheduler/container/GPU route'],['Lossless registry snapshots','Complete real-workflow reproduction']],64,225,1152,331,[576,576],26);
label(s,'Available access is not measured throughput. Qualification precedes the study.',64,604,1152,C.amber,24);
}
// 35 — Historical emphasis does not imply exclusive component ownership.
{
const s=base(35,'Contribution credits and client communication');
text(s,'Aravind Adari',64,225,525,48,34,C.teal,true);text(s,'Sai Ujwal',670,225,546,48,34,C.teal,true);
bullets(s,['Source history and provenance','Dataset validation and preparation','Grouping and exposure safeguards'],64,300,525,27,65);
bullets(s,['Research interface and replay','Model stages and pipeline controls','Methods and regression validation'],670,300,546,27,65);
rule(s,64,528,1152);text(s,'Shared review, testing and documentation',64,554,1152,47,29,C.ink,true);
label(s,'Week 6/8 reports support these emphases. Client approval and current GitLab updates are unverified.',64,624,1152,C.muted,21);
}
// 36 — Evidence fallback, rather than another dense production checklist.
{
const s=base(36,'Demo contingency');
const ns=['Saved real-source table','Supplied scorecard','Actual Q2 failure'].map((v,i)=>node(s,v,64+i*394,235,362,98,i===2?C.warm:C.light,i===2?C.amber:C.teal));for(let i=0;i<2;i++)link(s,ns[i],ns[i+1]);
text(s,'2:40 target · 3:00 hard stop',64,405,1152,80,45,C.teal,true);
bullets(s,['Use retained evidence when live inspection is unavailable.','Name the evidence type before explaining its result.','Do not start a fresh model attempt during the demonstration.'],64,507,1152,27,48);
}

await fs.mkdir(path.join(BUILD,'renders'),{recursive:true});await fs.mkdir(FINAL,{recursive:true});
const proto=P.toProto();
await fs.writeFile(path.join(BUILD,'presentation.json'),JSON.stringify(proto));
for(let i=0;i<P.slides.items.length;i++){
 if(process.env.RENDER_ONLY && Number(process.env.RENDER_ONLY)!==i+1)continue;
 const s=P.slides.items[i];const stem=`slide-${String(i+1).padStart(2,'0')}`;
 const png=await P.export({slide:s,format:'png',scale:1.5});
 await fs.writeFile(path.join(BUILD,'renders',stem+'.png'),new Uint8Array(await png.arrayBuffer()));
 const layout=await s.export({format:'layout'});await fs.writeFile(path.join(BUILD,'renders',stem+'.layout.json'),await layout.text());
 console.log(`Rendered ${i+1}/36`);
}
// PDF is assembled from the reviewed full-resolution render set by export_pdf.py.
// The bundled renderer currently lacks its #standard-fonts/Helvetica PDF module.
const candidate=path.join(BUILD,'candidate.pptx');await (await PresentationFile.exportPptx(P)).save(candidate);
const receipt=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:path.join(FINAL,'SC_CC_1_demo2_slides.pptx'),pythonExecutable:PY,integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...tableOwners.flatMap(n=>['--require-native-table-slide',String(n)])],explicitTotalSlideCount:36,requiredNativeTableOwnerSlides:tableOwners,requiredNativeChartOwnerSlides:chartOwners,materializeLiteralChartWorkbooks:true,fontPolicy:{basis:'design',families:[FONT]},verifyArtifactToolImport:true,receiptPath:path.join(BUILD,'validation.json')});
await fs.writeFile(path.join(BUILD,'requirements.json'),JSON.stringify({explicitTotalSlideCount:36,tableOwners,chartOwners,fontPolicy:{basis:'design',families:[FONT]}},null,2));
console.log(JSON.stringify(receipt));
