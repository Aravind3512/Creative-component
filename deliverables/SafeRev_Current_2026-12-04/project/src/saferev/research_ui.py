"""Compatibility exports for the offline research presentation module."""

from saferev.ui.research import (
    DECISIONS,
    MAX_RESEARCH_MESSAGES,
    MAX_UPLOAD_BYTES,
    RELATIONS,
    _annotation_state_key,
    _case_options,
    _display_text,
    _invalidate_annotation,
    _parse_uploaded_messages,
    _render_annotation,
    _render_reference_inspector,
    _render_replay,
    _render_scorecard,
    render_research,
)

__all__ = [
    "DECISIONS",
    "MAX_RESEARCH_MESSAGES",
    "MAX_UPLOAD_BYTES",
    "RELATIONS",
    "_display_text",
    "_parse_uploaded_messages",
    "_render_reference_inspector",
    "_annotation_state_key",
    "_invalidate_annotation",
    "_render_annotation",
    "_case_options",
    "_render_replay",
    "_render_scorecard",
    "render_research",
]
