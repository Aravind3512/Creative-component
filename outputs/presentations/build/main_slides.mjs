// White editorial layouts revised against the user's annotated deck.
export async function renderMain(ctx){
const {P,C,content,base,text,label,rule,node,link,rect,table,image,applyPresentationChartFont,chartOwners}=ctx;
const rows=(s,items,x,y,w,step=92)=>items.forEach((r,i)=>{text(s,r[0],x,y+i*step,270,42,27,C.teal,true);text(s,r[1],x+310,y+i*step,w-310,68,27);if(i<items.length-1)rule(s,x,y+i*step+step-15,w);});
// Cover: clear application title, meaningful scope, white throughout.
{
const s=base(1,'');
text(s,'SafeRev',64,72,1152,44,28,C.teal,true);
text(s,'Can LLMs Understand\nWhat an Update Changes?',64,195,1152,166,64,C.ink,true);
text(s,'Demo 2 · Source history, guarded revision and outcome evaluation',64,407,1115,82,31,C.muted);
rule(s,64,532,1152);
text(s,'SC_CC_1',64,561,260,42,28,C.teal,true);
text(s,'Sai Ujwal  ·  Aravind Adari',370,561,846,42,28);
text(s,'October 27, 2026',64,620,1152,36,24,C.muted);
}
// 02 — One concrete illustration; all four decisions are shown here once.
{
const s=base(2);label(s,'Illustrative road-work message',64,195,1152,C.teal,23);
text(s,'“Work now ends at 20:00. A new detour is open.”',64,237,1152,52,35,C.ink,true);
const values=[['ADD','New detour: open'],['REVISE','Scheduled end: 18:00 → 20:00'],['PRESERVE','Bridge A · eastbound location'],['DEFER','Actual reopening: not established']];
values.forEach((r,i)=>{const y=325+i*76;text(s,r[0],64,y,250,39,28,i===3?C.amber:C.teal,true);text(s,r[1],390,y,826,44,29);if(i<3)rule(s,64,y+60,1152);});
}
// 03 — Replace the Zone A-D toy grid with the actual transaction boundaries.
{
const s=base(3);
const steps=[['01','Input','Message + stored claims'],['02','Proposal','Action + target + quote'],['03','Validation','Check the complete operation'],['04','Receipt','Before/after values in SQLite']];
steps.forEach((r,i)=>{const x=64+i*294;text(s,r[0],x,220,250,80,58,C.teal,true);text(s,r[1],x,322,252,47,32,C.ink,true);text(s,r[2],x,391,252,111,27);rule(s,x,530,252);});
text(s,'The model proposed a change; application code controlled the write.',64,585,1152,70,31,C.ink,true);
}
// 04 — The missing feature overview is now explicit and concrete.
{
const s=base(4);
const f=[['Four-source workspace','Inspect weather, emergency, transit and road-work feeds'],['History inspection','Connect related versions and expose missing context'],['Scoped claim model','Keep place, time and source evidence attached to a fact'],['Durable pipeline','Store proposal/review stages and recover interrupted jobs'],['Outcome evaluation','Compare methods and track missed or unwanted changes']];
f.forEach((r,i)=>{const y=211+i*84;text(s,String(i+1).padStart(2,'0'),64,y,82,44,29,C.teal,true);text(s,r[0],173,y,364,64,29,C.ink,true);text(s,r[1],592,y,624,65,26);if(i<4)rule(s,173,y+70,1043);});
}
// 05 — Source context belongs in the source description, not a disclaimer footer.
{
const s=base(5);
const f=[['Weather','NWS','CAP identity and references'],['Emergency','FEMA IPAWS archive','Alert updates and cancellations'],['Transit','GTFS-Realtime','Routes, stops and active periods'],['Road work','WZDx','Event, location, direction and time']];
f.forEach((r,i)=>{const x=64+(i%2)*605,y=228+Math.floor(i/2)*218;text(s,r[0],x,y,548,42,30,C.teal,true);text(s,r[1],x,y+58,548,46,34,C.ink,true);text(s,r[2],x,y+120,548,75,27);});
}
// 06 — Traceability is a distinct implemented artifact chain.
{
const s=base(6);
const names=['Original file','Digital fingerprint','Normalized record','Analysis result'];
const ns=names.map((v,i)=>node(s,v,64+i*294,246,255,96,C.white,C.teal));
for(let i=0;i<3;i++)link(s,ns[i],ns[i+1]);
const rail=node(s,'Collection receipt + version history + retained failures',205,463,870,76,C.white,C.ink);
link(s,ns[0],rail,false,C.muted,'bottom','top');link(s,ns[3],rail,false,C.muted,'bottom','top');
text(s,'A reviewer can trace a result back to the exact saved source.',64,602,1152,63,31,C.ink,true);
}
// 07 — The actual new chain/graph logic, not another claim-update example.
{
const s=base(7);
const a=node(s,'Notice 1',140,300,220,92);const b=node(s,'Update 2',530,300,220,92);const c=node(s,'Update 3a',940,232,260,92);const d=node(s,'Update 3b',940,465,260,92,C.white,C.ink);
link(s,a,b);link(s,b,c,false,C.teal,'right','left');link(s,b,d,false,C.teal,'right','left');
const missing=node(s,'Earlier message\nnot collected',105,482,290,95,C.warm,C.amber);link(s,missing,a,true,C.amber,'top','bottom');
label(s,'Message-linking example',64,199,1152,C.muted,24);
text(s,'Identity checks',485,476,370,40,27,C.teal,true);text(s,'Missing-parent and\nbranch diagnostics',485,526,370,85,27);
}
// 08 — Explain why the audit happened, what we did and what changed.
{
const s=base(8);
text(s,'Problem',64,217,276,42,29,C.teal,true);text(s,'A later alert may refer to an earlier message we did not receive.',400,217,816,83,30);
rule(s,64,327,1152);
const metrics=[['113','saved alerts inspected'],['15','candidate version links'],['7','pairs with missing history']];
metrics.forEach((r,i)=>{const x=64+i*394;text(s,r[0],x,363,350,93,72,C.ink,true);text(s,r[1],x,471,350,89,28);});
text(s,'Result: incomplete history is flagged before a comparison is prepared.',64,594,1152,66,31,C.teal,true);
}
// 09 — A data-model addition, with a practical matching benefit.
{
const s=base(9);
text(s,'Earlier prototype',64,222,410,45,30,C.muted,true);text(s,'Claim ID\nStatus value',64,301,350,135,36);
const arrow=node(s,'Expanded\nrepresentation',425,330,247,100,C.white,C.teal);
table(s,[['Stored context','Purpose'],['Event + reported fact','Identify what the claim concerns'],['Location + direction','Separate affected road sections'],['Active time periods','Retain distinct validity windows'],['Source version + citations','Show where the fact came from']],730,218,486,354,[211,275],23);
text(s,'Different places and time windows stay distinct.',64,580,1152,66,34,C.teal,true);
}
// 10 — Selection, rather than opening protected sibling records.
{
const s=base(10);
text(s,'Saved feed',64,220,320,48,32,C.ink,true);
const selected=node(s,'Development record',64,305,330,85);
node(s,'Reserved record',64,432,330,73,C.warm,C.amber);node(s,'Reserved record',64,535,330,73,C.warm,C.amber);
const view=node(s,'Permitted selected view',815,305,401,85);link(s,selected,view);
text(s,'Original capture + feature identity\n+ current permission check',810,455,406,125,28);
}
// 11 — Real source values; schedule qualifications remain beside the dates.
{
const s=base(11);label(s,'Iowa DOT · IA-92 eastbound · two retained source versions',64,196,1152,C.teal,24);
table(s,[['Field','Earlier version','Later version'],['Estimated start · UTC','Oct 19, 2026 · 13:00','Oct 14, 2026 · 13:00'],['Estimated end · UTC','Oct 22, 2026 · 23:00','Oct 16, 2026 · 23:00'],['Vehicle impact','all-lanes-open','all-lanes-open'],['Event status','Not supplied','Unresolved']],64,262,1152,323,[306,423,423],27);
}
// 12 — Product evidence, with native cropping and the source image bytes intact.
{
const s=base(12);label(s,'Controlled WZDx example',64,198,1152,C.teal,24);
await image(s,'scoped_comparison.jpg',64,252,1152,292,{left:0.285,top:0.50,right:0.035,bottom:0.14});
['Compare','Inspect','Export'].forEach((v,i)=>text(s,v,64+i*394,586,350,74,28,C.ink,true));
}
// 13 — Inputs, outputs and separation of the two model stages.
{
const s=base(13);
const source=node(s,'Source evidence',64,234,1152,67,C.white,C.ink);
const proposer=node(s,'Stage 1 · Propose',150,390,396,87,C.light,C.teal);const verifier=node(s,'Stage 2 · Verify',734,390,396,87,C.light,C.teal);
link(s,source,proposer,false,C.muted,'bottom','top');link(s,source,verifier,false,C.muted,'bottom','top');link(s,proposer,verifier);
text(s,'Output: candidate operations',150,512,396,74,28);text(s,'Output: support or disagreement',734,512,396,74,28);
text(s,'Both responses are saved before parsing.',64,613,1152,48,30,C.ink,true);
}
// 14 — O1 makes the host-control value observable.
{
const s=base(14);
const protections=[['Permission','Allow only the admitted operation'],['Expected state','Match the stored old values'],['Atomic commit','Save the edit and history together']];
rows(s,protections,64,218,1152,87);
rule(s,64,490,1152);
text(s,'Observed in O1',64,526,300,45,29,C.teal,true);
text(s,'Unchanged content → proposed REPLACE → verifier support',400,526,816,73,28);
text(s,'Host rejected the non-executable edit',400,612,816,48,30,C.teal,true);
}
// 15 — Durable stage execution, an optional deepening slide.
{
const s=base(15);
const ns=[node(s,'Input saved',64,255,250,85),node(s,'Proposal saved',435,255,300,85),node(s,'Review resumes',865,255,351,85)];
link(s,ns[0],ns[1]);link(s,ns[1],ns[2],true,C.amber);
text(s,'Interruption',770,388,400,45,30,C.amber,true);
text(s,'The saved proposal is reused; its model call is not repeated.',64,489,1152,90,35,C.ink,true);
label(s,'Job history retains raw attempts, completed stages and transition receipts.',64,614,1152,C.muted,25);
}
// 16 — Clear blockers plus a concrete response, without pretending completion.
{
const s=base(16);
text(s,'Real-input call',64,217,410,45,31,C.ink,true);
text(s,'6,085 + 512 = 6,597 tokens',64,290,600,53,35,C.teal,true);
text(s,'Within the 8,192-token context',64,355,600,52,29);
text(s,'180-second timeout · no returned answer',64,430,600,77,29,C.amber,true);
rule(s,64,536,600);
text(s,'Cloud connection: HTTP 401',64,569,600,55,29,C.amber,true);
text(s,'Our response',776,217,440,45,31,C.teal,true);
text(s,'Prepared isolated ISU bundle\n\nSecured Linux / Nova access\n\nNext: workload qualification\nand connection accounting',776,290,440,320,29);
}
// 17 — Five methods, one purpose each; no duplicate outcome taxonomy.
{
const s=base(17);
const m=[['Preserve all','Keep existing information'],['Metadata only','Compare selected source fields'],['Direct prompt','Ask for a revision directly'],['Structured proposal','Require a typed operation and checks'],['Replace all','Offline stress comparison only']];
rows(s,m,64,216,1152,84);
}
// 18 — Meaningful, editable evidence chart from supplied development outcomes.
{
const s=base(18);label(s,'Supplied WZDx test outcomes',64,195,1152,C.teal,24);
const ch=s.charts.add('bar',{position:{left:65,top:252,width:1150,height:320},categories:['Required changes (out of 1)','Unrelated claims preserved (out of 5)'],series:[{name:'Expected outcome',values:[1,5],fill:C.teal},{name:'Preserve everything',values:[0,5],fill:'#50738F'},{name:'Change unrelated fact',values:[1,4],fill:C.amber}],barOptions:{direction:'column',grouping:'clustered',gapWidth:80},hasLegend:true,legend:{position:'bottom',textStyle:{fontSize:21,typeface:'Arial',color:C.ink}},dataLabels:{showValue:false,position:'outEnd',textStyle:{fontSize:24,typeface:'Arial',color:C.ink}},yAxis:{minimumScale:0,maximumScale:6,majorUnit:1,textStyle:{fontSize:20,typeface:'Arial'}},xAxis:{textStyle:{fontSize:22,typeface:'Arial'}},chartFill:'none',plotAreaFill:'none'});
applyPresentationChartFont(ch,{fontFamily:'Arial'});chartOwners.push(18);
text(s,'A useful update changes the right fact and preserves the others.',64,603,1152,64,31,C.ink,true);
}
// 19 — The current implementation demonstration has a prepared inspection route.
{
const s=base(19);
const steps=[['0:00–0:50','Saved real comparison'],['0:50–1:45','Outcome scorecard'],['1:45–2:40','Timeout history']];
steps.forEach((r,i)=>{const y=224+i*137;text(s,r[0],64,y,330,43,30,C.teal,true);text(s,r[1],64,y+52,330,74,29);});
await image(s,'scoped_scorecard.jpg',430,224,786,405,{left:0.29,top:0.40,right:0.045,bottom:0});
}
// 20 — Core: concrete triggers, corrections and practical consequences.
{
const s=base(20);
table(s,[['Bug','Correction','Practical benefit'],['Reference matched the wrong source','Include source in the identity','Correct message history'],['Valid cancellation lacked a body','Normalize cancellation headers','Retain the notice history'],['Registry changed after screening','Recheck its version before commit','Reject stale dataset writes'],['Compressed input grew or ended early','Bound decoding; verify completion','Control memory and input integrity']],64,224,1152,373,[378,398,376],25);
}
// 21 — Explain the meaning of tests through faults, not a decorative pass count.
{
const s=base(21);
table(s,[['Failure simulated','What the check protects'],['One invalid operation in a batch','No partial catalog update'],['Restart after a completed stage','No duplicate model call or edit'],['Inputs changed after an analysis','No stale result or export'],['Rejected, failed or unrun case','No missing case in the scorecard']],64,223,1152,345,[575,577],28);
text(s,'Saved suite: 1,264 tests passed',64,613,1152,48,30,C.teal,true);
}
// 22 — Constructive milestone framing while retaining accurate delivery scope.
{
const s=base(22);
const items=[['Delivered','Source inspection, controlled guarded workflows and scoring'],['Integration focus','Connect both model stages to the real-data assessment route'],['Compute next','Qualify the secured ISU Linux and Nova GPU access']];
items.forEach((r,i)=>{const y=238+i*128;text(s,r[0],64,y,310,52,32,C.teal,true);text(s,r[1],425,y,791,88,31);if(i<2)rule(s,64,y+105,1152);});
}
// 23 — Proposed biweekly milestones, each with a tangible exit artifact.
{
const s=base(23);
const plan=[['Oct 28–Nov 10','Qualify workload','Target runtime record'],['Nov 11–24','Connect and freeze','Real stage history + pinned setup'],['Nov 25–Dec 8','Compare methods','Results + coverage report'],['Dec 9–22','Reproduce and review','Reproducible final handoff']];
plan.forEach((r,i)=>{const x=64+i*294;text(s,r[0],x,227,260,65,26,C.teal,true);text(s,r[1],x,340,260,111,35,C.ink,true);rule(s,x,485,252);text(s,r[2],x,525,260,112,27,C.muted);});
}
// 24 — White close, followed only by technical backups.
{
const s=base(24,'Thank You');text(s,'Questions and feedback',64,282,1152,84,47,C.ink,true);text(s,'SC_CC_1',64,493,1152,47,30,C.teal,true);text(s,'Sai Ujwal  ·  Aravind Adari',64,554,1152,51,31);
}
}
