import fs from 'node:fs/promises';
import path from 'node:path';
import { makeSpeakerNotesParagraphs } from '/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1207.11428/skills/presentations/container_tools/artifact_tool_utils.mjs';
const ROOT='/Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/presentations/demo3_2026-12-08';
const C={navy:'#152B40',teal:'#0F766E',muted:'#536575',line:'#CDD8DC',pale:'#E6F2EF',white:'#FFFFFF',bg:'#F8FAFA',amber:'#956015',lightamber:'#FAF0DA'};
const FONT='Arial';
function text(s,name,value,x,y,w,h,size=20,color=C.navy,bold=false){
 const sh=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{style:'solid',fill:'none',width:0}});
 sh.text=value;sh.text.style={typeface:FONT,fontSize:`${size}pt`,color,bold,verticalAlignment:'top',alignment:'left',wrap:'square',autoFit:'none',insets:0};return sh;
}
function rect(s,name,x,y,w,h,fill,stroke=fill){return s.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{style:'solid',fill:stroke,width:stroke===fill?0:1}});}
function rule(s,x,y,w,color=C.line){return rect(s,'Exhibit rule',x,y,w,2,color);}
function arrow(s,a,b,dashed=false){return s.shapes.connect(a,b,{kind:'straight',fromSide:'right',toSide:'left',line:{style:dashed?'dashed':'solid',fill:C.teal,width:2},tail:{type:'triangle',width:'med',length:'med'}});}
function base(p,item,n){
 const s=n===1?p.slides.getItem(0):p.slides.add({width:1280,height:720});s.background.fill=C.bg;
 text(s,'Section',n<13?'THE EVIDENCE PATH':n<20?'COMPUTE AND RESULTS':n<25?'BUGS, LIMITATIONS AND LESSONS':'DISCUSSION AND EVIDENCE',64,26,1120,24,11,C.teal,true);
 text(s,'Title',item.title,64,66,1152,58,32,C.navy,true);
 text(s,'Subtitle',item.subtitle,64,135,1152,50,17,C.muted);
 text(s,'Source footnote','Source: '+(item.sources[0].startsWith('Supplied')?'December 8 presentation brief and cited project evidence':'Project records and December 8 presentation brief'),64,678,1070,20,10.5,C.muted);
 text(s,'Slide number',String(n).padStart(2,'0'),1160,678,52,20,10.5,C.muted);
 return s;
}
function headings(s,a,b){text(s,'Panel heading',a,64,223,535,42,24,C.navy,true);text(s,'Panel heading',b,667,223,545,42,24,C.navy,true);rule(s,64,278,535);rule(s,667,278,545);}
function panelLines(s,arr,x,y,w,color=C.navy,size=23,step=83){arr.forEach((v,i)=>{text(s,'Body',v,x,y+i*step,w,70,size,color);});}
function table(s,values,x,y,w,h,widths,size=18){
 const t=s.tables.add({rows:values.length,columns:values[0].length,left:x,top:y,width:w,height:h,values,columnWidths:widths});
 t.borders.assign({style:'solid',fill:C.line,width:1});
 for(let r=0;r<values.length;r++)for(let c=0;c<values[0].length;c++){
 const q=t.getCell(r,c);q.fill=r===0?C.navy:r%2?C.white:C.pale;q.text.style={typeface:FONT,fontSize:`${size}pt`,color:r===0?C.white:C.navy,bold:r===0,verticalAlignment:'middle',insets:12};}
 return t;
}
function image(s,num,x,y,w,h,ext='jpg'){return s.images.add({path:path.join(ROOT,'assets',`figure-${String(num).padStart(2,'0')}.${ext}`),alt:`Supplied presentation brief Figure ${num}`,fit:'contain',position:{left:x,top:y,width:w,height:h}});}
function ribbon(s,label,y=613,color=C.teal){rect(s,'Status background',64,y,1152,44,color===C.amber?C.lightamber:C.pale);text(s,'Status disclosure',label,80,y+10,1120,28,14,color,true);}
function flow(s,arr,y=280,h=170){const gap=26,w=(1152-gap*(arr.length-1))/arr.length;const nodes=[];arr.forEach((a,i)=>{const x=64+i*(w+gap);const n=rect(s,'Workflow step',x,y,w,h,C.white,C.line);nodes.push(n);rect(s,'Step accent',x,y,w,6,C.teal);text(s,'Panel heading',a[0],x+15,y+22,w-30,48,17,C.navy,true);text(s,'Body',a[1],x+15,y+77,w-30,h-88,17,C.muted);if(i)arrow(s,nodes[i-1],n);});return nodes;}
function notes(s,it,n){const m=Math.floor(it.seconds/60),sec=it.seconds%60;const timing=it.main?`${it.presenter}. Target ${m}:${String(sec).padStart(2,'0')}. Main presentation slide ${n} of 24.`:'Optional discussion or evidence backup. Does not count toward the 27-minute main talk.';
 const cues=[timing,it.script];
 if(it.layout==='monitor')cues.push('Demonstration cue: point first to the retained snapshot time and stale warning. Then identify source filters, an identity, source time and observation time. Spend at least 20 seconds letting the audience inspect the screenshot.');
 if(it.layout==='compare')cues.push('Demonstration cue: left is the supplied hosted capture; right is the tested PR preview. Do not describe both as live. Use these saved images if the network is unavailable.');
 s.speakerNotes.text=makeSpeakerNotesParagraphs({cues,sources:it.sources});}
export async function build({presentation,input}){
 const all=JSON.parse(await fs.readFile(path.join(ROOT,'content.json'),'utf8'));
 for(let idx=input.start;idx<input.end;idx++){
 const it=all[idx],n=idx+1;let s;
 if(n===1){s=presentation.slides.getItem(0);s.background.fill=C.navy;rect(s,'Cover accent',64,90,9,510,C.teal);text(s,'Cover kicker','CREATIVE COMPONENT DEMO 3',100,91,1080,34,17,'#9FD3CB',true);text(s,'Title',it.title,100,184,1080,236,42,C.white,true);text(s,'Subtitle','SafeRev: progress after Demo 2',100,445,1050,56,24,'#9FD3CB');text(s,'Presenters','Sai Ujwal and Aravind Adari\nTeam SC_CC_1, Iowa State University',100,539,1050,72,19,C.white);const d=text(s,'Date','December 8, 2026',100,640,900,30,15,'#C9D9E0');d.text.italic=true;notes(s,it,n);continue;}
 s=base(presentation,it,n);
 switch(it.layout){
 case 'example':{
 const colors=[C.teal,C.navy,C.amber];it.body.forEach((r,i)=>{let y=224+i*122;rect(s,'Meaning cue',64,y,10,92,colors[i]);text(s,'Panel heading',r[0],94,y+4,230,38,19,colors[i],true);text(s,'Body',r[1],350,y+4,370,45,24,C.navy,true);text(s,'Body',r[2],752,y+4,450,70,24,C.muted);});break;}
 case 'balance':case 'verification':{
 headings(s,it.body[0][0],it.body[1][0]);panelLines(s,it.body[0].slice(1),64,310,535,C.navy,22);panelLines(s,it.body[1].slice(1),667,310,545,C.muted,22);ribbon(s,it.layout==='verification'?'Software regression evidence does not measure model meaning':'Implemented mechanisms and operational research results have separate acceptance gates',609);break;}
 case 'baseline':{
 headings(s,'Demo 1','Demo 2');for(let j=0;j<2;j++){const x=j?667:64;text(s,'Large number',j?'02':'01',x,310,150,100,62,C.teal,true);panelLines(s,it.body[j].slice(1),x,425,540,C.navy,23,86);}ribbon(s,'Historical baseline: these capabilities already existed before the latest increment');break;}
 case 'timeline':{
 it.body.forEach((a,i)=>{let y=226+i*132;text(s,'Timeline date',a[0],64,y,245,38,16,C.teal,true);rule(s,312,y+14,900);text(s,'Panel heading',a[1],333,y+34,865,46,24,C.navy,true);text(s,'Body',a[2],333,y+82,865,32,17,C.muted);});break;}
 case 'workflow':{
 flow(s,it.body,259,194);text(s,'Panel heading','Private processing evidence',64,503,570,36,21,C.navy,true);text(s,'Body','Retain source bytes, model stages, failed attempts and state history',64,549,550,70,18,C.muted);text(s,'Panel heading','Public read-only result',700,503,512,36,21,C.navy,true);text(s,'Body','Show reviewed saved information with clear status and provenance',700,549,512,70,18,C.muted);break;}
 case 'clocks':{
 const xs=[64,462,860];it.body.forEach((a,i)=>{let x=xs[i];text(s,'Panel heading',a[0],x,233,350,44,22,C.navy,true);rect(s,'Clock face',x+106,308,120,120,C.pale);text(s,'Clock symbol',String(i+1),x+145,326,70,80,45,C.teal,true);text(s,'Body',a[1],x,455,350,80,23,C.navy);text(s,'Evidence level',a[2],x,550,350,52,16,i===1?C.amber:C.teal);});ribbon(s,'Solid blocks: implemented boundaries. Complete model-operation connection: pending evidence');break;}
 case 'handoff':case 'acquisition':{
 flow(s,it.body,276,184);text(s,'Panel heading',it.layout==='handoff'?'A failed or ambiguous attempt keeps its own record':'Linked alert-body retrieval is additional bounded work',64,504,1152,50,24,C.navy,true);text(s,'Body',it.layout==='handoff'?'Known outcomes support recovery. Unknown outcomes need inspection before further dispatch.':'Root response, child receipt and prepared bundle remain bound to the exact source evidence.',64,563,1152,60,19,C.muted);ribbon(s,'Integrated offline controls exercise this path; actual managed-service operation remains a separate gate');break;}
 case 'coverage':{
 table(s,[['Source','Observation','Coverage note'],...it.body],64,218,1152,320,[350,330,472],18);
 text(s,'Metric','1,561',64,565,245,65,38,C.teal,true);text(s,'Body','retained versions',300,580,295,35,20,C.navy);text(s,'Metric','1,390',670,565,245,65,38,C.teal,true);text(s,'Body','distinct identities',902,580,310,35,20,C.navy);break;}
 case 'monitor':{
 image(s,5,107,204,800,450);panelLines(s,['Read the timestamp','Keep stale visible','Follow one identity'],978,250,234,C.navy,18,115);break;}
 case 'iowa':{
 table(s,[['Field','Earlier version','Later version'],...it.body],64,228,1152,350,[440,356,356],19);ribbon(s,'Iowa DOT IA-92 eastbound, October 2026. Declared estimates do not confirm reopening',611);break;}
 case 'compute':{
 flow(s,it.body,280,180);text(s,'Metric','≤ 6 hours',64,521,360,85,40,C.teal,true);text(s,'Body','Our project operating window\nActual queue/account rules still apply',454,532,758,82,23,C.navy);break;}
 case 'finite':{
 it.body.forEach((r,i)=>{let x=64+i*398;text(s,'Metric',r[0],x,232,350,80,38,C.teal,true);text(s,'Body',r[1],x,319,350,70,20,C.navy);});
 flow(s,[['PIN','Runtime and exact inputs'],['QUALIFY','Four authored cases'],['REAL PAIR','Only if qualification passes'],['HOST CHECK','Only admitted changes']],437,145);ribbon(s,'Local controlled-transport test passed. Real Nova qualification remains unverified',613,C.amber);break;}
 case 'frontend':{
 image(s,4,64,215,830,440);it.body.forEach((a,i)=>{let y=240+i*123;text(s,'Panel heading',a[0],932,y,280,35,18,C.teal,true);text(s,'Body',a[1],932,y+40,280,78,18,C.navy);});break;}
 case 'compare':{
 headings(s,'Hosted capture','Tested preview');image(s,1,64,303,535,301);image(s,4,667,303,545,307);text(s,'Body','Older shell, zero published records',64,620,535,35,17,C.navy);text(s,'Body','PR #4, dated retained snapshot',667,620,545,35,17,C.navy);break;}
 case 'statement':{
 rect(s,'Public question background',64,224,1152,170,C.navy);text(s,'Panel heading','Public research question',88,242,1080,35,16,'#9FD3CB',true);text(s,'Body','Can language models understand what an update actually changes?',88,288,1080,96,26,C.white,true);
 it.body.slice(1).forEach((r,i)=>{let x=64+i*398;text(s,'Panel heading',r[0],x,421,350,45,18,C.navy,true);text(s,'Status',r[1],x,482,350,80,34,i<2?C.amber:C.teal,true);});ribbon(s,'Supplied hosted capture: research status and publication status, not current hazard counts');break;}
 case 'cases':{
 headings(s,'Case 1: unchanged content','Case 2: changed instruction');it.body.forEach((a,i)=>{let x=i?667:64;text(s,'Panel heading',a[1],x,308,545,55,27,C.teal,true);panelLines(s,a.slice(2),x,388,545,C.navy,20,54);});ribbon(s,'Historical model run on authored inputs. Recorded catalogs unchanged. Semantic accuracy unmeasured');break;}
 case 'bug':{
 it.body.forEach((a,i)=>{const y=220+i*105;const col=i===1||i===3?C.amber:C.teal;text(s,'Panel heading',a[0],64,y,280,40,17,col,true);text(s,'Body',a[1],365,y,847,80,23,C.navy);if(i<3)rule(s,365,y+88,847);});break;}
 case 'sourcebugs':{
 table(s,it.body,64,224,1152,380,[370,410,372],18);ribbon(s,'Corrections improve interpretation. They do not establish complete real-world event state');break;}
 case 'unresolved':{
 it.body.forEach((a,i)=>{let y=223+i*105;text(s,'Panel heading',a[0],64,y,310,50,21,C.navy,true);text(s,'Body',a[1],415,y,797,83,21,C.muted);if(i<3)rule(s,415,y+91,797);});break;}
 case 'limitations':{
 table(s,it.body,64,222,1152,395,[350,430,372],17.5);ribbon(s,'Mechanism implemented does not mean operational validation is complete',626,C.amber);break;}
 case 'close':{
 s.background.fill=C.navy;for(const sh of s.shapes.items){if(sh.name==='Title'||sh.name==='Subtitle'||sh.name==='Section'||sh.name==='Source footnote'||sh.name==='Slide number')sh.text.color=C.white;}
 text(s,'Closing question','Change the right facts.\nPreserve the rest.',64,235,1152,170,45,C.white,true);text(s,'Body','Delivered: connected workflows and clearer research evidence',64,460,1152,60,24,'#9FD3CB');text(s,'Body','Next: verify hosting, qualify the finite runtime, finish study gates',64,552,1152,76,24,C.white);break;}
 case 'questions':{
 text(s,'Large question','What would count as a correct revision?',64,245,1152,78,31,C.teal,true);panelLines(s,['How should the system behave without compute?','Which evidence would justify a stronger result claim?'],64,387,1152,C.navy,26,110);break;}
 case 'backup_status':image(s,3,166,194,948,474);break;
 case 'backup_model':image(s,7,166,194,948,474);break;
 case 'bugledger':table(s,[['Trigger','Observed issue','Correction or next gate'],['Container launch','Client and listener ports differed','Explicit container settings, verify retry'],['Message expiration','Could imply unsupported resolution','Source-specific lifecycle labels'],['Out-of-order source time','Could replace a newer observation','Reject stale ordering'],['Representation change','Could look like semantic revision','Label noncomparable'],['Historical Q2 attempt','Timeout, zero response bytes','Preserve failure, verification not dispatched']],64,210,1152,442,[305,382,465],16.5);break;
 case 'sources':{
 const refs=[['Presentation brief','December 8, 2026, pages 2–31 and Figures 1–13'],['Frontend and CI','Draft PR #4, b5289ac7; Actions run 48106348745'],['Monitoring snapshot','December 8, 15:52:54 UTC; immutable commit 6b963dea'],['Historical model evidence','October 20 O1: two authored cases, four calls, zero changes'],['Nova and Slurm','ISU Research IT guides; project-specific finite plan']];
 table(s,[['Evidence','Scope'],...refs],64,220,1152,385,[340,812],18);text(s,'Body','CAP: alert protocol     WZDx: road-work data     GTFS-Realtime: transit alerts',64,630,1152,32,16,C.muted);break;}
 default:throw new Error('Unknown layout '+it.layout);
 }
 notes(s,it,n);
 }
 return {slides:presentation.slides.items.length,added:[input.start+1,input.end]};
}
