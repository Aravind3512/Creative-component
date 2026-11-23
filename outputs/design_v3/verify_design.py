"""Check complete PDF content, page geometry and the requested standalone scope."""

import hashlib
import html
import json
import re
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PDF = ROOT / "output/pdf/Design_SC_CC_1_v2.pdf"


def normalize(value):
    return re.sub(r"\s+", "", html.unescape(re.sub(r"<[^>]+>", " ", value)))


content = json.loads((HERE / "content.json").read_text())
reader = PdfReader(PDF)
assert len(reader.pages) == len(content) == 5
checks = []
all_text = ""
with pdfplumber.open(PDF) as document:
    for number, (page, source, geometry) in enumerate(
        zip(reader.pages, content, document.pages, strict=True), start=1
    ):
        text = page.extract_text()
        flat = normalize(text)
        expected = [source["title"]]
        for kind, value in source["blocks"]:
            if kind == "table":
                expected.extend(value["headers"])
                expected.extend(cell for row in value["rows"] for cell in row)
            elif kind != "diagram":
                expected.append(value)
        missing = [part for part in expected if normalize(part) not in flat]
        assert not missing, (number, missing)
        assert f"{number}/5" in flat
        assert float(page.mediabox.width) == 612 and float(page.mediabox.height) == 792
        assert not page.get("/Annots"), "Standalone PDF must not depend on external links"
        assert all(43.5 <= char["x0"] < char["x1"] <= 568.5 for char in geometry.chars)
        assert all(20 <= char["top"] < char["bottom"] <= 775 for char in geometry.chars)
        assert "\ufffd" not in text and "\u25a0" not in text
        checks.append(
            {
                "page": number,
                "content_blocks_checked": len(expected),
                "words": len(text.split()),
                "text_bounds": "PASS",
                "vector_paths": len(geometry.curves) + len(geometry.lines),
            }
        )
        all_text += text + "\n"
forbidden = re.findall(
    r"(?i)https?://|\b(?:timeline|timelines|deadline|deadlines|week|weeks|days|hours|minutes)\b"
    r"|\b(?:November|October|September)\b|\b\d{1,2}:\d{2}\b",
    all_text,
)
assert not forbidden, forbidden
assert "Draft Version 3" in all_text
assert "Version 2" not in all_text
for name in ["NWS", "IPAWS", "GTFS", "WZDx", "Slurm", "Streamlit", "Supabase"]:
    assert name in all_text
assert "No human annotation pipeline is required" in all_text
assert "remain unfinished" in all_text
assert "1. Durable execution" in all_text and "6. Evaluation" in all_text
V2_HASH = "b08df1d2a77bb70c3f932329f9134e99e2e7e2828df2cb4bedb2d7d67aa7d4b0"
originals = {
    Path(
        "/Users/aravindadari/Documents/Codex/2026-09-20/Design doc/Creative_Component_Draft.pdf"
    ): "115d67ee83b02c0e9a76bb8b9f3a28f366994f17b7cf84a8710279a93fdc3a7a",
    Path(
        "/Users/aravindadari/Documents/Codex/2026-09-20/Design doc/Design_SC_CC_1_V2.pdf"
    ): V2_HASH,
    ROOT / "output/pdf/Creative_Component_Design_Draft_V2.pdf": V2_HASH,
}
for path, expected_hash in originals.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
receipt = {
    "status": "PASS",
    "pages": 5,
    "words_including_running_furniture": len(all_text.split()),
    "page_checks": checks,
    "no_visible_timelines_dates_or_reference_links": True,
    "originals_preserved": True,
    "content_version": 3,
    "requested_filename_suffix": "v2",
    "pdf_sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
    "pdf_bytes": PDF.stat().st_size,
    "visual_review": "PENDING_FINAL_RENDER_INSPECTION",
    "application_checks": "NOT_RUN_DOCUMENTATION_ONLY",
}
(HERE / "verification.json").write_text(json.dumps(receipt, indent=2) + "\n")
(HERE / "extracted_text.txt").write_text(all_text.rstrip() + "\n")
print(json.dumps(receipt, indent=2))
