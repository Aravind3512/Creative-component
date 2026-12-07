import fs from 'node:fs/promises';
import path from 'node:path';
import { Presentation, PresentationFile } from '@oai/artifact-tool';
import { finalizePresentation } from '/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1205.12249/skills/presentations/container_tools/artifact_tool_utils.mjs';

const ROOT = '/Users/aravindadari/Documents/Codex/2026-09-20/i-a';
const SOURCE = path.join(ROOT, 'outputs/presentations/final_2026-12-08/content.json');
const BUILD = path.join(ROOT, 'outputs/presentations/build_2026-12-08');
const FINAL = path.join(ROOT, 'outputs/presentations/final_2026-12-08');
const SKILL = '/Users/aravindadari/.codex/plugins/cache/openai-primary-runtime/presentations/26.1205.12249/skills/presentations';
const PYTHON = '/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3';
process.env.RUNTIME_NODE_MODULES = '/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules';
const C = { ink: '#152B40', teal: '#0F766E', muted: '#516476', line: '#C9D1D5', pale: '#DDF3EF', amber: '#9C6417', white: '#FFFFFF' };
const FONT = 'Arial';
const slides = JSON.parse(await fs.readFile(SOURCE, 'utf8'));
if (slides.length !== 18) throw new Error('Exactly 18 slides required');
for (const name of ['Sai', 'Aravind']) {
  const seconds = slides.filter(s => s.presenter === name).reduce((a, s) => a + s.seconds, 0);
  if (seconds !== 600) throw new Error(`${name} section must be 600 seconds, got ${seconds}`);
}
await fs.mkdir(BUILD, { recursive: true });
await fs.mkdir(FINAL, { recursive: true });
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });

function box(slide, name, value, x, y, w, h, size, color, bold = false) {
  const shape = slide.shapes.add({ name, geometry: 'textbox', position: { left: x, top: y, width: w, height: h }, fill: 'none', line: { style: 'solid', fill: 'none', width: 0 } });
  shape.text = value;
  shape.text.style = { typeface: FONT, fontSize: `${size}pt`, color, bold, verticalAlignment: 'middle', alignment: 'left', wrap: 'square', autoFit: 'none', insets: 0 };
  return shape;
}
function rect(slide, x, y, w, h, fill, stroke = fill) {
  return slide.shapes.add({ geometry: 'rect', position: { left: x, top: y, width: w, height: h }, fill, line: { style: 'solid', fill: stroke, width: 0 } });
}
function line(slide, x, y, w, color = C.line) { rect(slide, x, y, w, 2, color); }
function body(slide, item, number) {
  rect(slide, 0, 0, 12, 720, C.teal);
  box(slide, 'Deck label', 'SAFEREV  /  FINAL PRESENTATION', 64, 25, 700, 28, 13, C.teal, true);
  const titleSize = item.title.length > 56 ? 29 : 32;
  box(slide, 'Title', item.title, 64, 64, 1152, 115, titleSize, C.ink, true);
  box(slide, 'Subtitle', item.subtitle, 64, 172, 1130, 58, 18, C.muted);
  const count = item.points.length;
  const top = count === 2 ? 284 : 270;
  const step = count === 2 ? 145 : 116;
  const pointSize = item.points.some(p => p.length > 75) ? 22 : 24;
  item.points.forEach((point, i) => {
    const y = top + step * i;
    rect(slide, 66, y + 13, 8, 52, C.teal);
    box(slide, `Point ${i + 1}`, point, 99, y, 1080, 76, pointSize, C.ink);
  });
  line(slide, 64, 654, 1152);
  box(slide, 'Footer', `${item.presenter}  /  ${item.seconds}s  /  SafeRev`, 64, 668, 800, 26, 13, C.muted);
  box(slide, 'Slide number', String(number).padStart(2, '0'), 1153, 668, 62, 26, 13, C.muted, false);
  slide.speakerNotes.text = `${item.presenter} • ${item.seconds} seconds\n\n${item.notes}`;
}

slides.forEach((item, index) => {
  const slide = deck.slides.add();
  slide.background.fill = C.white;
  if (index === 0) {
    rect(slide, 0, 0, 18, 720, C.teal);
    box(slide, 'Deck label', 'SC_CC_1  /  SAFE REV', 80, 82, 880, 48, 20, C.teal, true);
    box(slide, 'Title', item.title, 80, 180, 1080, 195, 42, C.ink, true);
    line(slide, 80, 404, 260, C.teal);
    box(slide, 'Subtitle', item.subtitle.replaceAll('  |  ', ', '), 80, 445, 1050, 57, 20, C.muted);
    box(slide, 'Presenters', item.points.join('   /   '), 80, 535, 1000, 60, 24, C.ink);
    slide.speakerNotes.text = `${item.presenter} • ${item.seconds} seconds\n\n${item.notes}`;
  } else body(slide, item, index + 1);
});

for (let i = 0; i < deck.slides.items.length; i++) {
  const slide = deck.slides.items[i];
  const stem = `slide-${String(i + 1).padStart(2, '0')}`;
  const image = await deck.export({ slide, format: 'png', scale: 1.25 });
  await fs.writeFile(path.join(BUILD, stem + '.png'), new Uint8Array(await image.arrayBuffer()));
  const layout = await slide.export({ format: 'layout' });
  await fs.writeFile(path.join(BUILD, stem + '.layout.json'), await layout.text());
  console.log(`Rendered ${i + 1}/18`);
}
const candidate = path.join(BUILD, 'candidate.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidate);
const finalPath = path.join(FINAL, 'SafeRev_Final_Presentation_2026-12-08.pptx');
const receipt = await finalizePresentation({
  workspaceDir: ROOT, candidatePath: candidate, finalPath, pythonExecutable: PYTHON,
  integrityValidatorPath: path.join(SKILL, 'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath: path.join(SKILL, 'container_tools/inspect_presentation_layout_geometry.py'),
  layoutArgs: ['--expected-slide-size-emu', '12192000,6858000', '--cover-role', 'cover'],
  explicitTotalSlideCount: 18,
  requiredNativeTableOwnerSlides: [], requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: 'design', families: [FONT] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD, 'validation.json'),
});
console.log(JSON.stringify({ finalPath, receipt }));
