import {readFile} from 'node:fs/promises';
export const items=JSON.parse(await readFile(new URL('content.json',import.meta.url),'utf8'));
const ink='#183247',teal='#08786E',muted='#405868',soft='#EAF5F2',gray='#F1F5F7';
function box(s,name,x,y,w,h,color){return s.shapes.add({name,geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:color,line:{fill:'none',width:0}});}
function text(s,name,value,x,y,w,h,size,bold=false,color=ink){let sh=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});sh.text=value;sh.text.style={typeface:'Arial',fontSize:size+'pt',bold,color,insets:0,wrap:'square',verticalAlignment:'top'};return sh;}
function header(s,title,sub){s.background.fill='#FFFFFF';box(s,'Accent',64,44,78,5,teal);text(s,'Title',title,64,65,1152,85,30,true);text(s,'Subtitle',sub,64,154,1152,59,17,false,muted);}
export function insert(p,start,end){for(let i=start;i<end;i++){let x=items[i];if(!x.after)continue;let s=p.slides.add({width:1280,height:720});s.moveTo(i);header(s,x.title,x.subtitle);
if([2,5,9,13].includes(x.after)){x.rows.forEach((r,j)=>{let [h,d]=r.split('|'),y=225+j*116;box(s,'Row',64,y,1152,104,j%2?gray:soft);text(s,'Label',h,82,y+16,313,83,20,true,teal);text(s,'Evidence',d,410,y+16,788,88,20);});}
else{x.rows.forEach((r,j)=>{let [h,d]=r.split('|'),left=64+j*391;box(s,'Panel',left,245,366,321,j%2?gray:soft);text(s,'Heading',h,left+17,270,330,85,22,true,teal);text(s,'Explanation',d,left+17,370,330,178,19);});}
text(s,'Page',String(i+1),1166,670,50,26,11,false,muted);s.speakerNotes.text=x.notes;}}
export function finish(p){let slides=p.slides.items;if(slides.length!==items.length)throw Error('Unexpected count '+slides.length);
for(let i=0;i<items.length;i++){let x=items[i],s=slides[i];if(i===items.length-1){for(let sh of [...s.shapes.items])sh.delete();header(s,'Future work','');['Confirm the Nova runtime and model.','Qualify the model, then run the retained Iowa pair.','Review the saved result and public snapshot.','Submit finalization changes for GitLab review.','Complete reference coverage and freeze the benchmark.'].forEach((v,j)=>{let y=190+j*84;box(s,'Bullet',70,y+12,9,9,teal);text(s,'Next step',v,105,y,1100,70,23);});text(s,'Page','26',1166,670,50,26,11,false,muted);}
const title=s.shapes.items.find(z=>z.name==='Title')?.text.toString();if(title!==x.title)throw Error('Unexpected slide '+(i+1)+': '+title);let page=s.shapes.items.find(z=>z.name==='Page');if(page)page.text=String(i+1);s.speakerNotes.text=x.notes;}}
