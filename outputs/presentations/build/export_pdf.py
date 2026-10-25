"""Package reviewed page renders into a bookmarked presentation PDF.

No visual asset is drawn here. Original slide renders provide the visible pages.
An invisible text layer preserves searchability; editable objects live in the PPTX.
"""
import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter

BASE=Path(__file__).resolve().parents[1]
content=json.loads((BASE/'build/content.json').read_text())
out=BASE/'final/SC_CC_1_demo2_slides.pdf'
pdfmetrics.registerFont(TTFont('SlideArial','/System/Library/Fonts/Supplemental/Arial.ttf'))
c=canvas.Canvas(str(out),pagesize=(960,540),pageCompression=1)
c.setTitle('SC_CC_1 — Demo 2')
c.setAuthor('Sai Ujwal and Aravind Adari')
c.setSubject('English presentation; evidence snapshot October 24, 2026')
for i,slide in enumerate(content,1):
    c.drawImage(str(BASE/f'build/renders/slide-{i:02}.png'),0,0,width=960,height=540)
    title=(f'Backup {slide["number"]:02}: ' if i>24 else '')+slide['title']
    key=f'slide-{i:02}'
    c.bookmarkPage(key)
    c.addOutlineEntry(f'{i:02} · {title}',key,level=0,closed=False)
    # Searchable English title/body; does not change the visible page image.
    layout=json.loads((BASE/f'build/renders/slide-{i:02}.layout.json').read_text())
    visible_text='\n'.join(e.get('text','') for e in layout['elements'] if e.get('text'))
    layer=c.beginText(48,500)
    layer.setFont('SlideArial',12)
    layer.setTextRenderMode(3)
    for line in visible_text.splitlines():
        layer.textLine(line)
    c.drawText(layer)
    c.showPage()
c.save()
notes='\n\n'.join(f'# Slide {s["index"]:02} — {s["title"]}\n\n{s["notes"]}' for s in content)
notes_path=BASE/'final/SC_CC_1_demo2_speaker_notes.md'
notes_path.write_text(notes)
reader=PdfReader(out)
writer=PdfWriter()
writer.clone_document_from_reader(reader)
writer.add_attachment('SC_CC_1_demo2_speaker_notes.md',notes.encode())
with out.open('wb') as dest:
    writer.write(dest)
r=PdfReader(out)
assert len(r.pages)==36
assert len(r.outline)==36
assert all(p.extract_text().strip() for p in r.pages)
assert 'F26' in r.pages[31].extract_text()
assert 'B14' in r.pages[30].extract_text()
print(f'{out}: 36 pages, 36 English bookmarks, searchable English text')
