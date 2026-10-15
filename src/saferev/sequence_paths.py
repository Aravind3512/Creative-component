"""Frozen protocol §2 path selection, not real-source eligibility verification.

Chronology comes exclusively from supplied successor edges. Lexical source-version
keys break equal-length path ties, never establish version order. One path per
source/component; no sliding windows, transitive pairs or independent-trial claim.
"""

import hashlib
import heapq
import json
from collections import defaultdict
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

Family = Literal["NWS", "IPAWS", "GTFS_RT", "WZDX"]
ComponentKey = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=1,
        max_length=256,
        pattern=r"\S",
    ),
]
VersionKey = Annotated[
    str,
    StringConstraints(
        strict=True,
        min_length=2,
        max_length=8192,
        pattern=r"^(?:[0-9a-f]{2})+$",
    ),
]


class SuccessorEdge(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    family: Family
    component: ComponentKey
    parent_key: VersionKey
    child_key: VersionKey

    @model_validator(mode="after")
    def no_self_edge(self) -> "SuccessorEdge":
        if self.parent_key == self.child_key:
            raise ValueError("Self relationships cannot form a sequence")
        return self


class StructuralSequence(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    family: Family
    component: ComponentKey
    ordered_version_keys: list[VersionKey] = Field(min_length=3, max_length=10_000)
    path_sha256: str
    eligibility: Literal["REQUIRES_RECEIPT_POLICY_MEMBERSHIP_BINDING"] = (
        "REQUIRES_RECEIPT_POLICY_MEMBERSHIP_BINDING"
    )
    real_sequence_quota_credit: Literal[0] = 0

    @model_validator(mode="after")
    def exact_path_digest(self) -> "StructuralSequence":
        expected = hashlib.sha256(
            json.dumps(
                [self.family, self.component, self.ordered_version_keys],
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode()
        ).hexdigest()
        if len(set(self.ordered_version_keys)) != len(self.ordered_version_keys):
            raise ValueError("Sequence path must contain distinct source-version keys")
        if self.path_sha256 != expected:
            raise ValueError("Sequence path digest differs")
        return self


def select_structural_sequences(edges: list[SuccessorEdge]) -> list[StructuralSequence]:
    """Select longest nonbranching paths, then lexicographically smallest key lists.

    CAP callers supply immediate declared edges only; snapshot callers supply
    adjacent eligible changed observations only. This algorithm cannot establish
    those facts from caller assertions, so its result never grants quota credit.
    Revalidate edited models; reject cross-component identities or any cycle.
    """
    if len(edges) > 30_000:
        raise ValueError("Sequence input edge bound exceeded")
    grouped: dict[tuple[Family, str], set[tuple[str, str]]] = defaultdict(set)
    membership: dict[tuple[Family, str], str] = {}
    for raw in edges:
        edge = SuccessorEdge.model_validate(raw.model_dump())
        for key in (edge.parent_key, edge.child_key):
            identity = (edge.family, key)
            if identity in membership and membership[identity] != edge.component:
                raise ValueError("A source version appears in different components")
            membership[identity] = edge.component
        grouped[(edge.family, edge.component)].add((edge.parent_key, edge.child_key))
    if len(membership) > 10_000:
        raise ValueError("Sequence input version bound exceeded")
    answer = []
    for (family, component), relationships in sorted(grouped.items()):
        children: dict[str, set[str]] = defaultdict(set)
        indegree: dict[str, int] = {}
        for parent, child in relationships:
            children[parent].add(child)
            indegree.setdefault(parent, 0)
            indegree[child] = indegree.get(child, 0) + 1
        ready = [key for key, count in indegree.items() if count == 0]
        heapq.heapify(ready)
        order = []
        while ready:
            key = heapq.heappop(ready)
            order.append(key)
            for child in children[key]:
                indegree[child] -= 1
                if indegree[child] == 0:
                    heapq.heappush(ready, child)
        if len(order) != len(indegree):
            raise ValueError("Cyclic successor graph cannot establish a sequence")
        length: dict[str, int] = {}
        successor: dict[str, str] = {}
        for key in reversed(order):
            if children[key]:
                best = min(children[key], key=lambda child: (-length[child], child))
                successor[key] = best
                length[key] = 1 + length[best]
            else:
                length[key] = 1
        start = min(order, key=lambda key: (-length[key], key))
        if length[start] < 3:
            continue
        path = [start]
        while path[-1] in successor:
            path.append(successor[path[-1]])
        digest = hashlib.sha256(
            json.dumps(
                [family, component, path],
                separators=(",", ":"),
                ensure_ascii=False,
            ).encode()
        ).hexdigest()
        answer.append(
            StructuralSequence(
                family=family,
                component=component,
                ordered_version_keys=path,
                path_sha256=digest,
            )
        )
    return answer
