"""Offline P1 lossless input preparation; no gateway or dispatch authority."""

import hashlib
from collections import Counter
from pathlib import Path

from saferev import research_contract, research_native
from saferev.claim_contract import SourceIdentity
from saferev.research_contract import canonical, digest
from saferev.research_native import compact_sources

VERSION = "lossless-study-object-tables-p1"
SOURCE_VERSION = "source-identity-table-v1"
KINDS = ("claim", "scope", "time", "citation")
PREFIX = "$study_"
MAX_DEPTH = 64
MAX_NODES = 100_000
MAX_BYTES = 1_000_000
MAX_ENTRIES = 1024
INSTRUCTIONS = (
    "Decode references before assessing evidence. Each one-key {$study_KIND:INDEX} "
    "object denotes tables[KIND][INDEX], recursively; KIND is claim, scope, time or citation. "
    "Each {$source:INDEX} denotes sources[INDEX]. Indices are zero-based integers. "
    "Strings, including source fields and quotations containing reference-like text, are opaque. "
    "The decoded payload contains every original field; tables do not add evidence. "
    "original_sha256 binds canonical decoded payload bytes. "
    "References grant no execution authority."
)


class _Limit:
    def __init__(self) -> None:
        self.nodes = 0
        self.bytes = 0

    def charge(self, value: object, depth: int) -> None:
        self.nodes += 1
        if depth > MAX_DEPTH or self.nodes > MAX_NODES:
            raise ValueError("Study input nesting/node bound exceeded")
        if isinstance(value, (dict, list)):
            self.bytes += 2
        elif value is None or type(value) in (str, int, float, bool):
            self.bytes += len(canonical(value)) + 1
        else:
            raise ValueError("Study input must contain JSON values only")
        if self.bytes > MAX_BYTES:
            raise ValueError("Study input byte bound exceeded")


def _validate(value: object, *, original: bool = False) -> None:
    limit = _Limit()

    def walk(item: object, depth: int) -> None:
        limit.charge(item, depth)
        if isinstance(item, list):
            for child in item:
                walk(child, depth + 1)
        elif isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise ValueError("Study input object keys must be strings")
                limit.charge(key, depth)
                if original and (key.startswith(PREFIX) or key == "$source"):
                    raise ValueError("Reserved study/source key in original input")
                walk(child, depth + 1)

    walk(value, 0)
    if len(canonical(value)) > MAX_BYTES:
        raise ValueError("Study input byte bound exceeded")


def _eligible(kind: str, key: str, value: object) -> bool:
    if kind == "claim":
        return isinstance(value, dict) and value.get("contract_version") == "scoped-claim-v1"
    if kind == "scope":
        return key in ("geography", "affected_scope") and isinstance(value, dict)
    if kind == "time":
        return key == "validity_periods" and isinstance(value, list)
    return isinstance(value, dict) and set(value) == {
        "source", "field_path", "field_index", "start", "end", "quote"
    }


def _intern(kind: str, roots: dict[str, object]) -> tuple[dict[str, object], list[object]]:
    counts: Counter[bytes] = Counter()

    def count(value: object, key: str = "") -> None:
        if _eligible(kind, key, value):
            counts[canonical(value)] += 1
            return
        if isinstance(value, list):
            for child in value:
                count(child)
        elif isinstance(value, dict):
            for name in sorted(value):
                count(value[name], name)

    count(roots)
    indices: dict[bytes, int] = {}
    table: list[object] = []

    def replace(value: object, key: str = "") -> object:
        if _eligible(kind, key, value):
            raw = canonical(value)
            if counts[raw] >= 2:
                if raw not in indices:
                    indices[raw] = len(table)
                    table.append(value)
                return {PREFIX + kind: indices[raw]}
            return value
        if isinstance(value, list):
            return [replace(child) for child in value]
        if isinstance(value, dict):
            return {name: replace(value[name], name) for name in sorted(value)}
        return value

    transformed = {key: replace(value, key) for key, value in roots.items()}
    return transformed, table


def encode_study_input(payload: dict[str, object]) -> dict[str, object]:
    """Intern exact repeated objects only when the complete envelope shrinks."""
    _validate(payload, original=True)
    # Source-table indices and object-table indices must not depend on insertion order.
    from saferev.research_model import parse_json

    normalized = parse_json(canonical(payload).decode())
    if not isinstance(normalized, dict):
        raise ValueError("Study payload must be an object")
    baseline = compact_sources(normalized)
    best = baseline
    tables: dict[str, object] = {}
    current = baseline["payload"]
    # A later saving can pay header overhead for an earlier rejected table.
    for _ in range(2):
        for kind in KINDS:
            if kind in tables:
                continue
            roots, table = _intern(kind, {"payload": current, "tables": tables})
            if not table or len(table) > MAX_ENTRIES:
                continue
            old_tables = roots["tables"]
            if not isinstance(old_tables, dict):
                raise ValueError("Invalid interned tables")
            candidate_tables = {**old_tables, kind: table}
            candidate: dict[str, object] = {
                "encoding": VERSION,
                "sources": baseline["sources"],
                "tables": candidate_tables,
                "payload": roots["payload"],
                "original_sha256": digest(payload),
            }
            if len(canonical(candidate)) < len(canonical(best)):
                best, tables, current = candidate, candidate_tables, roots["payload"]
    if canonical(decode_study_input(best)) != canonical(payload):
        raise ValueError("Study input failed exact canonical round trip")
    return best


def decode_study_input(envelope: dict[str, object]) -> dict[str, object]:
    """Bounded inverse; fail on ambiguity, invalid references, cycles or tampering."""
    _validate(envelope)
    version = envelope.get("encoding")
    expected = {"encoding", "sources", "payload"}
    if version == VERSION:
        expected |= {"tables", "original_sha256"}
    elif version != SOURCE_VERSION:
        raise ValueError("Unknown study input encoding")
    if set(envelope) != expected:
        raise ValueError("Invalid study input envelope fields")
    sources = envelope["sources"]
    if not isinstance(sources, list) or len(sources) > MAX_ENTRIES:
        raise ValueError("Invalid or excessive source table")
    for source in sources:
        checked = SourceIdentity.model_validate(source).model_dump(mode="json")
        if canonical(checked) != canonical(source):
            raise ValueError("Source table would change on decoding")
    tables = envelope.get("tables", {})
    if not isinstance(tables, dict) or set(tables) - set(KINDS):
        raise ValueError("Unknown study object table")
    entries = 0
    for table in tables.values():
        if not isinstance(table, list):
            raise ValueError("Invalid study object table")
        entries += len(table)
    if entries > MAX_ENTRIES:
        raise ValueError("Excessive study object table entries")
    limit = _Limit()

    def expand(value: object, depth: int, active: frozenset[tuple[str, int]]) -> object:
        limit.charge(value, depth)
        if isinstance(value, list):
            return [expand(child, depth + 1, active) for child in value]
        if not isinstance(value, dict):
            return value
        markers = [key for key in value if key.startswith(PREFIX) or key == "$source"]
        if markers:
            marker = markers[0]
            if len(value) != 1:
                raise ValueError("Reference must be a one-key object")
            kind = marker.removeprefix(PREFIX)
            table = sources if marker == "$source" else tables.get(kind)
            index = value[marker]
            if not isinstance(table, list) or type(index) is not int or not 0 <= index < len(table):
                raise ValueError("Unknown or invalid study/source reference")
            token = (marker, index)
            if token in active:
                raise ValueError("Cyclic study input reference")
            return expand(table[index], depth + 1, active | {token})
        result: dict[str, object] = {}
        for key, child in value.items():
            limit.charge(key, depth)
            result[key] = expand(child, depth + 1, active)
        return result

    # Check unused entries too; malformed dormant content must not be accepted.
    for kind, table in tables.items():
        if isinstance(table, list):
            for index in range(len(table)):
                expand({PREFIX + kind: index}, 0, frozenset())
    result = expand(envelope["payload"], 0, frozenset())
    if not isinstance(result, dict):
        raise ValueError("Decoded study payload must be an object")
    _validate(result, original=True)
    if version == VERSION and digest(result) != envelope["original_sha256"]:
        raise ValueError("Decoded study input hash mismatch")
    return result


def preparation_configuration() -> dict[str, object]:
    """Pin offline bytes/instructions, without qualifying or changing a live runtime."""
    return {
        "version": VERSION,
        "implementation_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "source_table_sha256": hashlib.sha256(
            Path(research_native.__file__).read_bytes()
        ).hexdigest(),
        "canonical_contract_sha256": hashlib.sha256(
            Path(research_contract.__file__).read_bytes()
        ).hexdigest(),
        "instructions": INSTRUCTIONS,
        "max_depth": MAX_DEPTH,
        "max_nodes": MAX_NODES,
        "max_bytes": MAX_BYTES,
        "max_table_entries": MAX_ENTRIES,
        "fallback_encoding": SOURCE_VERSION,
        "model_dispatch_authorized": False,
        "token_fit": "UNMEASURED",
    }
