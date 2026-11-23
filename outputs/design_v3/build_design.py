"""Author the standalone requirements/design draft with vector workflows."""

import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/pdf/Design_SC_CC_1_v2.pdf"
SRC = Path(__file__).resolve().parent
FONT = Path("/System/Library/Fonts/Supplemental")
for name, file in [("Arial", "Arial.ttf"), ("Arial-Bold", "Arial Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / file)))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold")
NAVY = colors.HexColor("#15374B")
TEAL = colors.HexColor("#087F83")
INK = colors.HexColor("#263B49")
MUTED = colors.HexColor("#526777")
LINE = colors.HexColor("#C9D9E2")
LIGHT = colors.HexColor("#EEF4F7")
PALE = colors.HexColor("#EAF5F3")
WHITE = colors.white
WIDTH = 524
STYLES = {
    "title": ParagraphStyle(
        "title", fontName="Arial-Bold", fontSize=24, leading=28, textColor=NAVY, spaceAfter=5
    ),
    "h1": ParagraphStyle(
        "h1", fontName="Arial-Bold", fontSize=19, leading=24, textColor=NAVY, spaceAfter=8
    ),
    "h2": ParagraphStyle(
        "h2",
        fontName="Arial-Bold",
        fontSize=11.3,
        leading=15,
        textColor=TEAL,
        spaceBefore=11,
        spaceAfter=5,
        keepWithNext=True,
    ),
    "p": ParagraphStyle(
        "p", fontName="Arial", fontSize=10, leading=14, textColor=INK, spaceAfter=7
    ),
    "small": ParagraphStyle(
        "small", fontName="Arial", fontSize=9, leading=12.2, textColor=MUTED, spaceAfter=6
    ),
    "cell": ParagraphStyle("cell", fontName="Arial", fontSize=9.3, leading=12.6, textColor=INK),
    "head": ParagraphStyle(
        "head", fontName="Arial-Bold", fontSize=9.3, leading=12.6, textColor=WHITE
    ),
    "topic": ParagraphStyle(
        "topic",
        fontName="Arial-Bold",
        fontSize=12.2,
        leading=16,
        textColor=NAVY,
        spaceBefore=9,
        spaceAfter=7,
    ),
}
PAGES = json.loads((SRC / "content.json").read_text())


class Diagram(Flowable):
    def __init__(self, kind):
        super().__init__()
        self.kind = kind
        self.width = WIDTH
        self.height = {"architecture": 238, "processing": 198, "interface": 142}[kind]
        self.text_bounds = []

    def arrow(self, points, dashed=False):
        c = self.canv
        c.saveState()
        c.setStrokeColor(TEAL)
        c.setLineWidth(1)
        if dashed:
            c.setDash(4, 3)
        path = c.beginPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        c.drawPath(path)
        c.setDash()
        x, y = points[-1]
        px, py = points[-2]
        dx, dy = x - px, y - py
        length = (dx * dx + dy * dy) ** 0.5
        ux, uy = dx / length, dy / length
        tip = c.beginPath()
        tip.moveTo(x, y)
        tip.lineTo(x - 5 * ux + 2.1 * uy, y - 5 * uy - 2.1 * ux)
        tip.lineTo(x - 5 * ux - 2.1 * uy, y - 5 * uy + 2.1 * ux)
        tip.close()
        c.setFillColor(TEAL)
        c.drawPath(tip, fill=1, stroke=0)
        c.restoreState()

    def box(self, x, y, w, h, title, body="", fill=LIGHT):
        c = self.canv
        c.setFillColor(fill)
        c.setStrokeColor(LINE)
        c.setLineWidth(0.75)
        c.roundRect(x, y, w, h, 5, fill=1, stroke=1)
        style = ParagraphStyle(
            "diagram", fontName="Arial", fontSize=9.2, leading=12.2, textColor=INK
        )
        text = f"<b>{escape(title)}</b>" + ("<br/>" + body if body else "")
        paragraph = Paragraph(text, style)
        _, height = paragraph.wrap(w - 16, h)
        if height > h - 12:
            raise ValueError(f"Diagram text overflow: {title}")
        paragraph.drawOn(c, x + 8, y + h - 7 - height)
        self.text_bounds.append(
            {"kind": self.kind, "title": title, "available": h - 12, "text_height": height}
        )

    def draw(self):
        c = self.canv
        if self.kind == "architecture":
            self.box(0, 194, 244, 38, "Four source families", "NWS / IPAWS / GTFS-Realtime / WZDx")
            self.box(280, 194, 244, 38, "Operator access", "SSH setup and finite job submission")
            self.box(0, 142, 244, 38, "Bounded collectors", "GitHub Actions / source admission")
            self.box(280, 142, 244, 38, "Nova Slurm", "Queue jobs; allocate an eligible GPU", PALE)
            self.box(
                0,
                76,
                244,
                50,
                "Supabase - private",
                "Raw objects; queue + stage ledger<br/>Catalog + before/after history",
            )
            self.box(
                280,
                76,
                244,
                50,
                "Nova compute worker",
                "Local annotation + verification<br/>Host checks; HTTPS data access",
                PALE,
            )
            self.box(
                0,
                8,
                244,
                50,
                "Sanitized public projection",
                "Validated facts, status and evidence<br/>Only guarded outcomes are published",
            )
            self.box(
                280,
                8,
                244,
                50,
                "Streamlit public website",
                "Read-only views and source links<br/>Separate from GPU availability",
            )
            self.arrow([(122, 194), (122, 180)])
            self.arrow([(122, 142), (122, 126)])
            self.arrow([(402, 194), (402, 180)], True)
            self.arrow([(402, 142), (402, 126)], True)
            self.arrow([(244, 111), (280, 111)])
            self.arrow([(280, 91), (244, 91)])
            self.arrow([(402, 76), (402, 67), (122, 67), (122, 58)])
            self.arrow([(244, 33), (280, 33)])
        elif self.kind == "processing":
            entries = [
                (0, 140, "1  Admit source", "Verify bytes, identity,<br/>scope and context"),
                (
                    182,
                    140,
                    "2  Claim work",
                    "Deduplicate; bind prior state;<br/>reserve the permitted stage",
                ),
                (
                    364,
                    140,
                    "3  LLM annotation",
                    "Minimal field judgments;<br/>retain raw before parsing",
                ),
                (
                    364,
                    66,
                    "4  LLM verification",
                    "Original evidence + candidate;<br/>retain separate verdict",
                ),
                (
                    182,
                    66,
                    "5  Host validation",
                    "Permission + source bindings<br/>+ exact expected state",
                ),
                (
                    0,
                    66,
                    "6  Atomic commit",
                    "Values + transition history<br/>+ terminal processing outcome",
                ),
            ]
            for x, y, title, body in entries:
                self.box(x, y, 160, 50, title, body)
            self.box(
                0,
                0,
                244,
                40,
                "Publish supported outcomes",
                "Current values, history and provenance",
                PALE,
            )
            self.box(
                280,
                0,
                244,
                40,
                "Defer, reject or fail explicitly",
                "Preserve state; retain reason and attempts",
            )
            self.arrow([(160, 165), (182, 165)])
            self.arrow([(342, 165), (364, 165)])
            self.arrow([(444, 140), (444, 116)])
            self.arrow([(364, 91), (342, 91)])
            self.arrow([(182, 91), (160, 91)])
            self.arrow([(80, 66), (80, 40)])
            self.arrow([(262, 66), (262, 53), (402, 53), (402, 40)])
        else:
            c.setStrokeColor(LINE)
            c.setLineWidth(0.8)
            c.roundRect(0, 3, WIDTH, 132, 5, stroke=1, fill=0)
            c.setFillColor(NAVY)
            c.roundRect(0, 111, WIDTH, 24, 5, stroke=0, fill=1)
            c.rect(0, 111, WIDTH, 12, stroke=0, fill=1)
            c.setFillColor(WHITE)
            c.setFont("Arial-Bold", 10)
            c.drawString(12, 119, "SafeRev  |  Understand what an update changes")
            c.setFillColor(LIGHT)
            c.rect(0.5, 3.5, 123, 107, stroke=0, fill=1)
            c.setFont("Arial", 9.1)
            for index, label in enumerate(
                [
                    "Overview",
                    "Alert explorer",
                    "Change details",
                    "Methods and results",
                    "Processing status",
                ]
            ):
                c.setFillColor(TEAL if index == 2 else INK)
                c.drawString(10, 98 - index * 18, label)
            c.setFillColor(NAVY)
            c.setFont("Arial-Bold", 11)
            c.drawString(137, 94, "What changed?")
            c.setFont("Arial", 9)
            c.setFillColor(MUTED)
            c.drawString(137, 80, "Source / scope / lifecycle / processing outcome")
            column_x = [137, 234, 329, 424]
            for x, text in zip(
                column_x, ["Field", "Before", "Source now", "Recorded"], strict=True
            ):
                c.setFillColor(TEAL)
                c.setFont("Arial-Bold", 8.7)
                c.drawString(x, 62, text)
            c.setStrokeColor(LINE)
            c.line(137, 56, 510, 56)
            for x, text in zip(
                column_x, ["Core field", "Prior value", "New value", "Validated value"], strict=True
            ):
                c.setFillColor(INK)
                c.setFont("Arial", 8.7)
                c.drawString(x, 43, text)
            c.setFillColor(MUTED)
            c.setFont("Arial", 9)
            c.drawString(137, 26, "Separate verification  |  Evidence  |  Retained history")
            c.drawString(137, 12, "Source time  /  Collection time  /  Analysis time")


def make_table(data):
    rows = [[Paragraph(escape(cell), STYLES["head"]) for cell in data["headers"]]]
    rows += [[Paragraph(escape(cell), STYLES["cell"]) for cell in row] for row in data["rows"]]
    result = Table(rows, colWidths=data["widths"], repeatRows=1, hAlign="LEFT")
    result.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, WHITE]),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ("LINEBELOW", (0, -1), (-1, -1), 0.6, LINE),
            ]
        )
    )
    return result


def furniture(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(MUTED)
    canvas.setFont("Arial", 8)
    canvas.drawString(44, 760, "SC CC 1  /  REQUIREMENTS AND DESIGN")
    canvas.drawRightString(568, 760, "DRAFT VERSION 3")
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.6)
    canvas.line(44, 750, 568, 750)
    canvas.line(44, 37, 568, 37)
    canvas.setFont("Arial", 8)
    canvas.drawString(44, 23, "Can Language Models Understand What an Update Actually Changes?")
    canvas.drawRightString(568, 23, f"{doc.page} / 5")
    canvas.restoreState()


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    document = BaseDocTemplate(
        str(OUT),
        pagesize=letter,
        rightMargin=44,
        leftMargin=44,
        topMargin=54,
        bottomMargin=49,
        title="Requirements and Design - Draft Version 3",
        author="Aravind Adari and Sai Ujwal | Team SC CC 1",
        subject="Public-safety update understanding: requirements, architecture and delivery gates",
    )
    document.addPageTemplates(
        PageTemplate(
            id="design",
            frames=[
                Frame(
                    44, 49, WIDTH, 689, leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0
                )
            ],
            onPage=furniture,
        )
    )
    story = []
    diagrams = []
    for index, item in enumerate(PAGES):
        if index:
            story.append(PageBreak())
        story.append(Paragraph(item["title"], STYLES["title" if index == 0 else "h1"]))
        for kind, value in item["blocks"]:
            if kind == "table":
                story.append(make_table(value))
            elif kind == "diagram":
                drawing = Diagram(value)
                diagrams.append(drawing)
                story.extend([drawing, Spacer(1, 6)])
            else:
                story.append(Paragraph(value, STYLES[kind]))
    document.build(story)
    markdown = []
    for item in PAGES:
        markdown.append("# " + item["title"])
        for kind, value in item["blocks"]:
            if kind == "table":
                markdown.append(" | ".join(value["headers"]))
                markdown.extend(" | ".join(row) for row in value["rows"])
            elif kind == "diagram":
                markdown.append("[Vector " + value + " diagram embedded in the PDF.]")
            else:
                markdown.append(value)
    (SRC / "Requirements_Design_Draft_V3.md").write_text("\n\n".join(markdown) + "\n")
    (SRC / "build.json").write_text(
        json.dumps(
            {
                "output": str(OUT.relative_to(ROOT)),
                "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
                "intended_pages": 5,
                "content_version": 3,
                "filename_suffix_requested": "v2",
                "diagrams": [d.kind for d in diagrams],
                "diagram_text_bounds": [row for d in diagrams for row in d.text_bounds],
            },
            indent=2,
        )
        + "\n"
    )


if __name__ == "__main__":
    build()
