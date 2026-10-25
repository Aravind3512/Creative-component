"""Extract reviewed slide content; no research inputs or model calls."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
source = ROOT / 'outputs/presentations/SC_CC_1_demo2_outline.md'
text = source.read_text()
matches = list(re.finditer(r'^## (Slide|Backup) (\d+): (.+)$', text, re.M))
slides = []
for i, match in enumerate(matches):
    body = text[match.end(): matches[i+1].start() if i+1 < len(matches) else text.index('# Editorial coverage')]
    sections = {}
    for part in re.split(r'^### ', body, flags=re.M)[1:]:
        heading, _, value = part.partition('\n')
        sections[heading.strip()] = value.strip().rstrip('-\n ')
    bullets = re.findall(r'^- (.+)$', sections.get('On-slide bullets', ''), re.M)
    bullets = [re.sub(r'\*\*|`', '', b) for b in bullets]
    notes = []
    for name, value in sections.items():
        if name not in {'On-slide bullets','Visual placeholder','Production note','Assets to create later — not claimed as complete','Prepared assets — October 25, 2026','Rehearsal and publication checks'}:
            notes.append(name.upper()+'\n'+value)
    if match.group(1) == 'Backup' and int(match.group(2)) == 12:
        notes.append('DEMO FALLBACK\nUse the saved real-source field table, supplied-outcome scorecard and actual Q2 failure screenshot. Keep the 2:40 sequence and stop by 3:00. Do not start a new model attempt or source capture during the talk.')
    notes_text = '\n\n'.join(notes)
    def absolute_ref(m):
        label, target = m.group(1), m.group(2).strip('<>')
        if not target.startswith(('http:', 'https:', '/', '#')):
            target = str((source.parent / target).resolve())
        return f'{label}: {target}'
    notes_text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', absolute_ref, notes_text)
    notes_text = re.sub(r'\*\*|`', '', notes_text)
    num = int(match.group(2))
    route = 'Technical backup; outside timed talk' if match.group(1)=='Backup' else ('Sai Ujwal' if num<=12 else 'Aravind Adari')
    duration = re.search(r'\*\*Duration:\*\* (.+)', body)
    slides.append({'index': i+1, 'kind':match.group(1), 'number':num, 'title':match.group(3), 'bullets':bullets, 'notes':f'{route}\n'+(duration.group(1)+'\n' if duration else '')+'Evidence snapshot: October 24, 2026.\n\n'+notes_text, 'visual':sections.get('Visual placeholder','')})
assert len(slides)==36
(source.parent/'build/content.json').write_text(json.dumps(slides,indent=2,ensure_ascii=False))
print(json.dumps([{'i':s['index'],'title':s['title'],'bullets':s['bullets'],'visual':s['visual']} for s in slides[:24]],indent=2))
