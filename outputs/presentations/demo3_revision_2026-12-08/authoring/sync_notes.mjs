import {cases} from './cases.mjs';
import fs from 'node:fs/promises';
const root=new URL('../',import.meta.url);
export const items=JSON.parse(await fs.readFile(new URL('content.json',root)));
for(const [n,title,sub,...v] of cases){let x=items[n-1];Object.assign(x,{title,subtitle:sub,body:[[v[0],v[1]],[v[2],v[3]],[v[4],v[5]]],script:[v[6],v[1],v[3],v[5]].join(' ')});}
export const notes=i=>[items[i].presenter+' · '+items[i].seconds+' seconds',items[i].script,...items[i].sources].join('\n\n');
export async function save(){await fs.writeFile(new URL('CASE_STUDY_SPEAKER_GUIDE.md',root),items.map((x,i)=>'## '+(i+1)+'. '+x.title+'\n\n'+notes(i)).join('\n\n'));}
