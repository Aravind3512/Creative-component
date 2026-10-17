"""Build the independent, evidence-scoped Version 2 design draft."""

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
    Flowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/pdf/Creative_Component_Design_Draft_V2.pdf"
SRC = ROOT / "outputs/design_v2"
FONT = Path("/System/Library/Fonts/Supplemental")
for name, filename in [
    ("Arial", "Arial.ttf"),
    ("Arial-Bold", "Arial Bold.ttf"),
    ("Arial-Italic", "Arial Italic.ttf"),
    ("CourierMono", "Courier New.ttf"),
]:
    pdfmetrics.registerFont(TTFont(name, str(FONT / filename)))
pdfmetrics.registerFontFamily(
    "Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic", boldItalic="Arial-Bold"
)
NAVY = colors.HexColor("#163348")
TEAL = colors.HexColor("#087E8B")
INK = colors.HexColor("#263746")
LIGHT = colors.HexColor("#EDF4F6")
GREY = colors.HexColor("#5B6C78")
STYLES = {
    "title": ParagraphStyle(
        "title", fontName="Arial-Bold", fontSize=22, leading=26, textColor=NAVY, spaceAfter=13
    ),
    "h1": ParagraphStyle(
        "h1", fontName="Arial-Bold", fontSize=17, leading=21, textColor=NAVY, spaceAfter=12
    ),
    "h2": ParagraphStyle(
        "h2",
        fontName="Arial-Bold",
        fontSize=11,
        leading=15,
        textColor=TEAL,
        spaceBefore=10,
        spaceAfter=5,
        keepWithNext=True,
    ),
    "p": ParagraphStyle(
        "p", fontName="Arial", fontSize=9.5, leading=13.2, textColor=INK, spaceAfter=7
    ),
    "small": ParagraphStyle(
        "small", fontName="Arial", fontSize=8.5, leading=11.5, textColor=GREY, spaceAfter=6
    ),
    "cell": ParagraphStyle("cell", fontName="Arial", fontSize=8.7, leading=11.5, textColor=INK),
    "head": ParagraphStyle(
        "head", fontName="Arial-Bold", fontSize=8.7, leading=11.5, textColor=colors.white
    ),
    "bullet": ParagraphStyle(
        "bullet",
        fontName="Arial",
        fontSize=9.5,
        leading=13.2,
        textColor=INK,
        leftIndent=11,
        firstLineIndent=-9,
        spaceAfter=6,
    ),
    "code": ParagraphStyle(
        "code", fontName="CourierMono", fontSize=8.1, leading=11, textColor=INK, spaceAfter=8
    ),
}
pages = []


def page(title, subtitle=None):
    p = {"title": title, "blocks": []}
    pages.append(p)
    if subtitle:
        p["blocks"].append(("small", subtitle))
    return p


def add(p, kind, value):
    p["blocks"].append((kind, value))


def para(p, t):
    add(p, "p", t)


def h(p, t):
    add(p, "h2", t)


def bullets(p, items):
    for t in items:
        add(p, "bullet", t)


def table(p, headers, rows, widths):
    add(p, "table", {"headers": headers, "rows": rows, "widths": widths})


p = page("Requirements and Design\nVersion 2", "October 16, 2026 | Design draft")
para(
    p,
    (
        "<b>Can Language Models Understand What an Update Actually "
        "Changes?</b><br/>Aravind Adari and Sai Ujwal | Team SC CC "
        "1<br/>Client: Mobina Kashaniyan | Iowa State University"
    ),
)
h(p, "1. Purpose and scope")
para(
    p,
    (
        "Build a research prototype that identifies the smallest supported "
        "change in an updated public-safety message, preserves unaffected "
        "claims and history, and defers ambiguous cases. The system records "
        "what sources assert and makes every proposed revision traceable to its"
        " evidence."
    ),
)
para(
    p,
    (
        "The scope covers U.S. NWS weather alerts, FEMA IPAWS emergency "
        "messages, GTFS-Realtime transit alerts and WZDx road events. "
        "Production emergency dispatch, multilingual processing and "
        "cross-source conflict resolution are outside this design."
    ),
)
h(p, "Functional requirements")
table(
    p,
    ["ID", "Requirement"],
    [
        [
            "FR1",
            (
                "Ingest or replay all four source families; retain original payloads, "
                "source metadata, timestamps and failures."
            ),
        ],
        [
            "FR2",
            (
                "Link source-specific updates conservatively; expose missing "
                "predecessors, ambiguous identities and conflicting chronology."
            ),
        ],
        [
            "FR3",
            (
                "Extract scoped claims and propose evidence-supported additions, "
                "replacements, retractions or confirmations."
            ),
        ],
        [
            "FR4",
            (
                "Validate proposals against source evidence and exact prior state; "
                "apply a permitted batch atomically or preserve prior state."
            ),
        ],
        [
            "FR5",
            (
                "Display sources, proposals, reviews, current state, history and "
                "failure reasons through the research dashboard."
            ),
        ],
        [
            "FR6",
            (
                "Compare five revision methods on a frozen benchmark, reporting "
                "semantic outcomes and operational failures."
            ),
        ],
    ],
    [40, 482],
)
h(p, "Design principles")
bullets(
    p,
    [
        (
            "<b>Evidence and scope:</b> a claim binds entity, value, geography, "
            "affected scope, validity and source citations. A quotation proves text"
            " presence, not semantic correctness."
        ),
        (
            "<b>Controlled mutation:</b> models propose changes; validated "
            "application code owns execution. Unknown context is explicit, and "
            "cancellation alone does not imply an all-clear."
        ),
        (
            "<b>Reproducibility:</b> retain original inputs, configurations, raw "
            "model attempts and failures. Reserve evaluation groups before semantic"
            " inspection."
        ),
    ],
)
para(
    p,
    (
        "<b>Version 2 direction:</b> retain the implemented Python, Streamlit "
        "and SQLite prototype, and qualify a private research server with "
        "GPU-backed inference. Cloud access is optional. Resource allocation "
        "and server deployment are pending."
    ),
)

p = page(
    "2. Architecture and data",
    "A modular Python application with a bounded worker and explicit trust boundaries",
)
add(p, "diagram", None)
add(
    p,
    "small",
    (
        "The dashed boundary shows the planned server/GPU placement. The "
        "application, worker and storage already exist locally; remote access "
        "and GPU execution require qualification."
    ),
)
table(
    p,
    ["Component", "Responsibility"],
    [
        [
            "Source and admission layer",
            (
                "Bounded capture, decoding and source-policy checks; conservative "
                "grouping, exposure tracking and protected-data admission."
            ),
        ],
        [
            "Research application",
            (
                "Streamlit inspection and job controls; a persistent queue and bounded "
                "worker coordinate extraction, proposal and review."
            ),
        ],
        [
            "Model gateway",
            (
                "Schema-constrained open-weight inference, explicit resource limits and"
                " retention of raw responses before validation."
            ),
        ],
        [
            "Guarded state engine",
            (
                "Check source bindings, scope, external execution permission and "
                "expected prior state before producing an atomic update."
            ),
        ],
        [
            "Persistence",
            (
                "SQLite jobs, attempts, artifacts, catalogs and before/after history; "
                "separate immutable raw files and exposure registry."
            ),
        ],
    ],
    [135, 387],
)
h(p, "Core data contracts")
para(
    p,
    (
        "<b>Source document:</b> source/version identity, raw hash and indexed "
        "fields. <b>Scoped claim:</b> stable ID, entity, predicate, value, "
        "geography, affected scope, validity periods and citations. <b>Research"
        " packet:</b> current/predecessor evidence, prior claims and "
        "completeness status. <b>Assessment:</b> decision, lifecycle and "
        "proposed operations. <b>Review:</b> verdict bound to the exact "
        "assessment. <b>Execution permit:</b> authorized method/catalog, packet"
        " hash and expected-state hash."
    ),
)
para(
    p,
    (
        "Claim validity describes when an assertion applies; processing "
        "timestamps describe when the system recorded it. Keep SQLite on "
        "verified local server storage. Consider PostgreSQL only if shared or "
        "multi-host access creates a demonstrated need; a migration is not "
        "required for the next milestone."
    ),
)

p = page("3. Processing and interfaces", "The model has no direct database-write authority")
h(p, "Revision workflow")
bullets(
    p,
    [
        (
            "<b>1. Admit input.</b> Verify source provenance, eligible development "
            "access and predecessor context. Shared envelopes containing protected "
            "records are blocked before delivery."
        ),
        (
            "<b>2. Extract and propose.</b> Identify scoped claims and the minimal "
            "supported operations. Record the exact request, model configuration "
            "and raw response before parsing."
        ),
        (
            "<b>3. Review.</b> Check the proposal against original source fields "
            "and prior claims. Bind the verdict to the exact proposal; a separate "
            "call is still fallible model review."
        ),
        (
            "<b>4. Validate.</b> Require an external execution permit, complete "
            "required context, correct citations, known scope/time and an exact "
            "expected-state match."
        ),
        (
            "<b>5. Commit.</b> Atomically save the catalog update, before/after "
            "history and terminal job outcome. Reject stale or invalid batches "
            "without partial mutation."
        ),
    ],
)
h(p, "Decisions and operations")
para(
    p,
    (
        "Operations are <b>ADD, REPLACE, RETRACT and CONFIRM</b>. Claim "
        "decisions distinguish <b>APPLY</b>, supported named <b>PRESERVE</b>, "
        "uncertainty-driven <b>DEFER</b> and <b>NOT_ASSESSED</b>. Alert "
        "cancellation/supersession is tracked separately from physical-world "
        "claim changes. The preserve-all baseline records <b>INACTION</b>, not "
        "a supported preservation judgment."
    ),
)
table(
    p,
    ["Interface", "Contract"],
    [
        [
            "Admission -> queue",
            (
                "A typed ResearchPacket plus external ResearchPermit. Validate "
                "packet/prior-state bindings and return a stable job ID."
            ),
        ],
        [
            "Worker -> model gateway",
            (
                "Stage, source/prior context, response schema, timeout and raw-response"
                " sink; return a validated value or retained failure."
            ),
        ],
        [
            "Proposal -> guard -> store",
            (
                "Assessment and source-bound review; produce a copied after-state and "
                "commit only if the saved state still matches."
            ),
        ],
        [
            "Dashboard -> history/control",
            (
                "Read sources, jobs, attempts, state and transitions; queue work, "
                "refresh results and request a bounded stop."
            ),
        ],
    ],
    [147, 375],
)
h(p, "Failure and recovery")
para(
    p,
    (
        "Malformed output, unsupported proposals, missing context, timeouts and"
        " stale state remain distinct outcomes. Preserve prior state and retain"
        " the failure evidence. Duplicate admission does not repeat "
        "application; failed stages are not silently resampled. Worker recovery"
        " records interruptions, and stop controls prevent the next job from "
        "being claimed."
    ),
)
para(
    p,
    (
        "Interfaces are currently internal typed Python calls. The compact "
        "model-output interface names supplied targets while the host binds "
        "full provenance; it remains experimental. General real-source "
        "extraction and target mapping are unfinished. No public REST API is "
        "required for this draft."
    ),
)

p = page(
    "4. Infrastructure and operation",
    "Planned research server and GPU access; optional cloud resources",
)
h(p, "Resource plan")
para(
    p,
    (
        "Request server and GPU access from the client first. If suitable "
        "resources are unavailable, approach Dr. Mitra. Prefer a private "
        "research host with the application, worker, durable storage and GPU "
        "inference runtime. If a scheduled GPU cluster is provided, adapt "
        "bounded jobs to that environment. Use cloud resources only when a "
        "specific workload requires them."
    ),
)
table(
    p,
    ["Resource", "Purpose and decisions needed"],
    [
        [
            "Research server",
            (
                "Stable experiments and private demonstrations. Confirm operating "
                "system, account/access method, session policy and durable storage."
            ),
        ],
        [
            "GPU compute",
            (
                "Run open-weight inference and measure capacity. Confirm GPU/VRAM, "
                "runtime compatibility, allocation hours and permitted model use."
            ),
        ],
        [
            "Storage and backup",
            (
                "Retain approved source bytes, registry snapshots, model attempts and "
                "run artifacts. Set quotas and verify backup/restore."
            ),
        ],
        [
            "Optional cloud",
            (
                "Additional or fallback compute. Agree provider, data location, access "
                "rules, spending limit and shutdown responsibility before use."
            ),
        ],
    ],
    [120, 402],
)
h(p, "Qualification before evaluation")
bullets(
    p,
    [
        (
            "<b>Establish the environment:</b> record hardware, drivers, "
            "Python/dependency versions, model/quantization and exact "
            "configuration. Verify private access and storage permissions."
        ),
        (
            "<b>Run a bounded pilot:</b> use authored or explicitly admitted "
            "development data; measure cold/warm completion, per-stage latency, "
            "peak memory where observable and failures."
        ),
        (
            "<b>Select the runtime:</b> retain qwen3:4b as the current development "
            "baseline. Evaluate any approved alternative using development "
            "evidence; freeze the chosen model and limits before reserved "
            "evaluation."
        ),
        (
            "<b>Start conservatively:</b> one inference request at a time, explicit"
            " job/time/input/output limits, no hidden retries or fallback. Increase"
            " concurrency only after measurement."
        ),
    ],
)
h(p, "Access and data boundaries")
para(
    p,
    (
        "Use an institution-approved private access method. Keep model and "
        "database services off public interfaces; if inference runs on another "
        "host, define authenticated internal communication first. Transfer only"
        " approved data, keep development and sealed evaluation material "
        "separate, and verify source hashes and registry snapshots after "
        "restore."
    ),
)
para(
    p,
    (
        "Latency, throughput and memory targets will be set after hardware "
        "allocation and the capacity pilot. Additional compute can address "
        "runtime limits; it does not resolve missing source context, incorrect "
        "interpretations or benchmark leakage. This draft specifies the target "
        "environment without claiming that access or deployment is complete."
    ),
)

p = page(
    "5. Evaluation and delivery",
    "Software functionality and research readiness are assessed separately",
)
table(
    p,
    ["Method", "Comparison purpose"],
    [
        [
            "Preserve-all",
            "Leave prior state unchanged to measure preservation and missed required revisions.",
        ],
        [
            "Metadata-only",
            (
                "Compare predeclared typed fields; defer changes requiring unmapped "
                "language or context."
            ),
        ],
        [
            "Direct prompting",
            "Request a scoped revision in one fixed task and apply the common validation boundary.",
        ],
        [
            "Structured guarded revision",
            "Use staged extraction, proposal and separate review before guarded replay.",
        ],
        [
            "Replace-all, offline",
            (
                "Replace the current catalog aggressively in an isolated comparison to "
                "expose over-revision."
            ),
        ],
    ],
    [145, 377],
)
h(p, "Benchmark and measures")
para(
    p,
    (
        "Retain the original per-source targets: <b>50 eligible pairs, 10 "
        "development groups, 10 reserved groups and 3 sequences of at least 3 "
        "versions</b>. Keep correlated/mirrored records in conservative groups."
        " Freeze inputs, methods and runtime before producing two isolated "
        "source-only silver-reference passes; preserve disagreements and "
        "disclose unresolved exclusions."
    ),
)
para(
    p,
    (
        "Measure decision/operation agreement, intended and applied state "
        "agreement, unaffected-claim preservation, unsupported changes, "
        "required-change misses, latency and failure rates. Report local update"
        " tasks separately from sequential replay. Disclose denominators and "
        "undefined metrics; timeouts are failures, not semantic deferrals. "
        "Silver references do not establish human-gold accuracy."
    ),
)
h(p, "Current status")
para(
    p,
    (
        "The local application, persistent guarded workflow and five "
        "development method paths are implemented. An authored walkthrough "
        "exercises 20 source/method combinations, including eight guarded "
        "updates. The integrated checkpoint records 875 passing tests plus Ruff"
        " and strict Mypy checks; these are software results, not semantic "
        "accuracy. Real model attempts have encountered rejected output and "
        "review timeouts. Real-source extraction, safe-view/target mapping, "
        "benchmark coverage, final references and evaluation remain incomplete."
    ),
)
h(p, "Next delivery gates")
bullets(
    p,
    [
        (
            "Obtain resource access and qualify the server/GPU runtime with a "
            "reproducible development pilot."
        ),
        "Complete a source-bound real development workflow and verify rejection/recovery behavior.",
        (
            "Verify current eligible coverage, freeze the study and produce "
            "independent source-only reference passes."
        ),
        (
            "Run the declared comparisons and deliver the prototype, results, "
            "failure analysis and reproducible handoff."
        ),
    ],
)


class Diagram(Flowable):
    def __init__(self):
        super().__init__()
        self.width = 522
        self.height = 240

    def draw(self):
        c = self.canv

        def box(x, y, w, h, title, sub, fill=LIGHT):
            c.setFillColor(fill)
            c.setStrokeColor(colors.HexColor("#B7C9D3"))
            c.roundRect(x, y, w, h, 5, fill=1, stroke=1)
            c.setFillColor(NAVY)
            c.setFont("Arial-Bold", 9)
            c.drawString(x + 9, y + h - 16, title)
            c.setFont("Arial", 8)
            c.setFillColor(INK)
            for j, line in enumerate(sub):
                c.drawString(x + 9, y + h - 30 - j * 11, line)

        def arrow(x1, y1, x2, y2):
            c.setStrokeColor(TEAL)
            c.setLineWidth(1.2)
            c.line(x1, y1, x2, y2)
            import math

            a = math.atan2(y2 - y1, x2 - x1)
            z = 5
            path = c.beginPath()
            path.moveTo(x2, y2)
            path.lineTo(x2 - z * math.cos(a - 0.5), y2 - z * math.sin(a - 0.5))
            path.lineTo(x2 - z * math.cos(a + 0.5), y2 - z * math.sin(a + 0.5))
            path.close()
            c.setFillColor(TEAL)
            c.drawPath(path, fill=1, stroke=0)

        box(
            0,
            182,
            154,
            55,
            "Sources / retained files",
            ["NWS, IPAWS, GTFS-RT, WZDx", "Finite approved collection"],
        )
        box(
            184,
            182,
            338,
            55,
            "Researcher browser",
            ["Private server access planned; local UI implemented"],
        )
        c.setDash(4, 3)
        c.setStrokeColor(TEAL)
        c.roundRect(0, 0, 522, 163, 7, stroke=1, fill=0)
        c.setDash()
        c.setFillColor(TEAL)
        c.setFont("Arial-Bold", 8)
        c.drawString(363, 149, "PLANNED SERVER + GPU")
        box(
            10,
            77,
            147,
            59,
            "Evidence and admission",
            ["Bounded decode / policy", "Registry / protected splits"],
        )
        box(
            184,
            77,
            152,
            59,
            "Application + worker",
            ["Streamlit / durable queue", "Extraction / proposal / review"],
        )
        box(
            363,
            77,
            149,
            59,
            "GPU model runtime",
            ["Open-weight inference", "Local gateway / limits"],
        )
        box(184, 10, 152, 46, "Guarded state engine", ["Permit + exact prior state"])
        box(363, 10, 149, 46, "Persistence", ["SQLite + raw evidence"])
        arrow(77, 182, 77, 136)
        arrow(353, 182, 260, 136)
        arrow(157, 106, 184, 106)
        arrow(336, 106, 363, 106)
        arrow(260, 77, 260, 56)
        arrow(336, 33, 363, 33)


story = []
for i, p in enumerate(pages):
    if i:
        story.append(PageBreak())
    story.append(
        Paragraph(escape(p["title"]).replace("\n", "<br/>"), STYLES["title" if i == 0 else "h1"])
    )
    for kind, v in p["blocks"]:
        if kind == "table":
            rows = [[Paragraph(escape(x), STYLES["head"]) for x in v["headers"]]]
            rows += [[Paragraph(escape(str(x)), STYLES["cell"]) for x in row] for row in v["rows"]]
            t = Table(rows, colWidths=v["widths"], hAlign="LEFT", repeatRows=1)
            t.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT, colors.white]),
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                        ("LINEBELOW", (0, -1), (-1, -1), 0.5, colors.HexColor("#C5D4DD")),
                    ]
                )
            )
            story.extend([t, Spacer(1, 8)])
        elif kind == "diagram":
            story.extend([Diagram(), Spacer(1, 7)])
        else:
            story.append(Paragraph(("- " + v) if kind == "bullet" else v, STYLES[kind]))


def furniture(c, doc):
    c.saveState()
    w, h = letter
    c.setStrokeColor(colors.HexColor("#D3E0E6"))
    c.setLineWidth(0.6)
    c.line(45, h - 39, w - 45, h - 39)
    c.setFont("Arial", 8)
    c.setFillColor(GREY)
    c.drawString(45, h - 30, "CREATIVE COMPONENT  /  DESIGN DRAFT V2")
    c.drawRightString(w - 45, h - 30, "OCTOBER 16, 2026")
    c.line(45, 40, w - 45, 40)
    c.setFont("Arial", 8)
    c.drawString(45, 27, "SC CC 1  |  Requirements and Design - Version 2")
    c.drawRightString(w - 45, 27, f"{doc.page} / {len(pages)}")
    c.restoreState()


OUT.parent.mkdir(parents=True, exist_ok=True)
doc = SimpleDocTemplate(
    str(OUT),
    pagesize=letter,
    rightMargin=45,
    leftMargin=45,
    topMargin=56,
    bottomMargin=54,
    title=(
        "Can Language Models Understand What an Update Actually Changes? - Design Draft Version 2"
    ),
    author="Aravind Adari and Sai Ujwal",
    subject=(
        "Independent requirements, architecture, interfaces, GPU/server plan and evaluation design"
    ),
)
doc.build(story, onFirstPage=furniture, onLaterPages=furniture)
(SRC / "content.json").write_text(json.dumps(pages, indent=2) + "\n")
md = ["# Creative Component - Design Draft Version 2\n", "Date: October 16, 2026\n"]
for p in pages:
    md.append("\n## " + p["title"].replace("\n", " - ") + "\n")
    for k, v in p["blocks"]:
        if k == "table":
            md += [" | ".join(v["headers"]), " | ".join(["---"] * len(v["headers"]))] + [
                " | ".join(row) for row in v["rows"]
            ]
        elif k == "diagram":
            md.append("[Vector architecture diagram is authored in build_design.py.]")
        else:
            md.append(("- " if k == "bullet" else "") + v + "\n")
(SRC / "Creative_Component_Design_Draft_V2.md").write_text("\n".join(md) + "\n")
original = Path("/Users/aravindadari/Downloads/Creative_Component_Draft.pdf")
(SRC / "BUILD_RECEIPT.json").write_text(
    json.dumps(
        {
            "output": str(OUT.relative_to(ROOT)),
            "sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
            "original_v1_path": str(original),
            "original_v1_sha256": hashlib.sha256(original.read_bytes()).hexdigest(),
            "intended_pages": len(pages),
            "status": "GENERATED_PENDING_VISUAL_QA",
            "source_baseline": "b8d9675 plus explicitly identified working changes",
            "new_application_checks": "NOT_RUN_DOCUMENTATION_ONLY",
            "infrastructure_status": "PLANNED_ACCESS_PENDING",
        },
        indent=2,
    )
    + "\n"
)
print(OUT)
