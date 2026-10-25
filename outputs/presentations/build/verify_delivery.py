"""Verify presentation packaging, language inventory and retained file hashes."""
import hashlib
import json
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from pypdf import PdfReader

BASE=Path(__file__).resolve().parents[1]
NS={'a':'http://schemas.openxmlformats.org/drawingml/2006/main'}
cjk=re.compile('[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]')
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def text_from(xml):
    return '\n'.join(x.text or '' for x in ET.fromstring(xml).findall('.//a:t',NS))

pptx=BASE/'final/SC_CC_1_demo2_slides.pptx'
pdf=BASE/'final/SC_CC_1_demo2_slides.pdf'
content=json.loads((BASE/'build/content.json').read_text())
receipt=json.loads((BASE/'build/validation.json').read_text())
assert receipt['finalSha256']==digest(pptx)
assert receipt['presentationLayout']['warning_count']==0
assert receipt['presentationLayout']['finding_count']==0
with zipfile.ZipFile(pptx) as z:
    slide_names=[f'ppt/slides/slide{i}.xml' for i in range(1,37)]
    note_names=[f'ppt/notesSlides/notesSlide{i}.xml' for i in range(1,37)]
    slides=[text_from(z.read(n)) for n in slide_names]
    notes=[text_from(z.read(n)) for n in note_names]
    assert all('Evidence snapshot' in t for t in notes)
    assert all(not cjk.search(t) for t in slides+notes)
    assert 'Thank You / Questions' in slides[23]
    assert all(f'F{i:02}' in slides[31] for i in range(1,27))
    assert all(f'B{i:02}' in slides[30] for i in range(1,15))
    assert all(f'R{i:02}' in slides[32] for i in range(1,9))
    assert len([n for n in z.namelist() if re.fullmatch(r'ppt/slides/slide\d+\.xml',n)])==36
reader=PdfReader(pdf)
assert len(reader.pages)==36 and len(reader.outline)==36
assert all(not cjk.search(p.extract_text()) for p in reader.pages)
assert 'F26' in reader.pages[31].extract_text()
assert 'SC_CC_1_demo2_speaker_notes.md' in reader.attachments
skill=Path('/Users/aravindadari/.codex/plugins/cache/codex-slides/codex-slides/0.1.0+codex.20260713/skills/codex-slides/SKILL.md')
skill_text=skill.read_text()
assert skill_text.startswith('---\nname: codex-slides\n')
assert '## User language preference' in skill_text
assert 'reference labels and descriptions' in skill_text
assert 'Default to English' in skill_text
manifest={
    'date':'2026-10-25',
    'research_evidence_through':'2026-10-24',
    'slide_count':36,'main_slides':24,'technical_backups':12,
    'preparation_seconds':1500,'required_route_seconds':1200,
    'omit_for_required_route':[8,10,17,20],
    'demo_seconds':160,'handoff_after_slide':12,
    'speakers':['Sai Ujwal','Aravind Adari'],
    'english_checks':{'slide_xml_parts':36,'speaker_note_xml_parts':36,
       'unintended_CJK_matches':0,'manual_visible_slide_review_count':36,
       'manual_screenshot_review_count':3,'pdf_bookmarks':36,
       'reference_descriptions':'English; exact identifiers and source paths retained'},
    'native_checks':{'package_findings':0,'layout_findings':0,'layout_warnings':0,
       'first_party_import':True,'native_tables':16,'native_charts':1,
       'embedded_chart_workbooks':1,'native_powerpoint_application_opened':False},
    'coverage':{'feature_ids':26,'bug_or_instrumentation_ids':14,'risk_ids':8},
    'codex_slides':{'project_id':'ba657680-7e19-4dfe-a3de-b3a037ea7273',
       'url':'http://127.0.0.1:4311/project/ba657680-7e19-4dfe-a3de-b3a037ea7273',
       'status':'ready','rendered_pages':36,'page_images_with_native_notes':True,
       'automatic_generation_issue':'Unsupported hard-coded gpt-5.4; recovered through supported outline, notes and image upload tools',
       'cached_finalization_run':'run-6c240dda-5dd8-427d-8831-978a31037ed0'},
    'skill_preference':{'path':str(skill),'sha256':digest(skill),
       'official_validator':'Unavailable: PyYAML absent; narrow frontmatter/preference manually checked',
       'update_risk':'Versioned plugin cache may be overwritten by plugin updates'},
    'scope':{'new_research_model_calls':0,'new_source_fetches':0,
       'reserved_capture_access':False,'temporary_app_server_stopped':True,
       'target_ISU_Nova_used':False},
    'files':[{'path':str(p.relative_to(BASE)),'bytes':p.stat().st_size,'sha256':digest(p)}
       for p in [BASE/'SC_CC_1_demo2_outline.md',*sorted((BASE/'final').glob('*')),
                 *sorted((BASE/'assets').glob('*.jpg')),
                 *sorted((BASE/'build/renders').glob('*.png'))]],
}
(BASE/'build/delivery_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({k:manifest[k] for k in ['slide_count','english_checks','native_checks','coverage']},indent=2))
