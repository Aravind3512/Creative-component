"""Finite root-only collection plans; no approval, scheduling or network on import."""

import hashlib
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal, Self

from pydantic import AwareDatetime, Field, StrictInt, model_validator

from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.contracts import FAMILIES, Family
from saferev.research_contract import digest
from saferev.sources import SOURCES

PIN_FILES = (
    "operations/campaign.py",
    "operations/campaign_store.py",
    "operations/campaign_capture.py",
    "capture_guard.py",
    "capture_worker.py",
    "bounded_http.py",
)


def implementation_pins() -> dict[str, str]:
    root = Path(__file__).resolve().parents[1]
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in PIN_FILES}


class RootFeed(ContractModel):
    family: Family
    endpoint: str
    params: dict[str, str] = Field(default_factory=dict, max_length=2)

    @model_validator(mode="after")
    def fixed_stream(self) -> Self:
        expected = next(source.endpoint for source in SOURCES if source.key == self.family)
        if self.endpoint != expected:
            raise ValueError("Campaign requires the exact configured public root")
        if self.family == "NWS":
            if self.params and (
                set(self.params) != {"area"} or not re.fullmatch(r"[A-Z]{2}", self.params["area"])
            ):
                raise ValueError("Only an explicit two-letter NWS area filter is supported")
        elif self.family == "IPAWS":
            if self.params != {"$top": "20", "$orderby": "sent desc"}:
                raise ValueError("Explicit bounded IPAWS query required")
        elif self.params:
            raise ValueError("Unexpected transit/road query parameters")
        return self


class CampaignPlan(ContractModel):
    version: Literal["operational-root-campaign-v1"] = "operational-root-campaign-v1"
    campaign_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    status: Literal["PROPOSED"] = "PROPOSED"
    project_url: str | None = None
    capture_root: str | None = None
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    feeds: list[RootFeed] = Field(min_length=4, max_length=4)
    fast_seconds: Literal[900] = 900
    archive_seconds: Literal[21600] = 21600
    max_requests: StrictInt = Field(ge=3, le=2044)
    max_transport_response_bytes: StrictInt = Field(ge=1, le=20_000_000)
    max_decoded_response_bytes: StrictInt = Field(ge=1, le=20_000_000)
    max_transport_total_bytes: StrictInt = Field(ge=1, le=100_000_000_000)
    max_decoded_total_bytes: StrictInt = Field(ge=1, le=100_000_000_000)
    max_wall_seconds: StrictInt = Field(ge=1, le=120)
    timeout_seconds: StrictInt = Field(ge=1, le=20)
    implementation: dict[str, Checksum]
    retries: Literal[0] = 0
    redirects: Literal[False] = False
    model_calls: Literal[0] = 0
    storage_requests: Literal[0] = 0
    automatic_renewal: Literal[False] = False
    scope: Literal["FOUR_PUBLIC_ROOTS_ONLY_NO_CAP_BODY_OR_STORAGE_TRANSFER"] = (
        "FOUR_PUBLIC_ROOTS_ONLY_NO_CAP_BODY_OR_STORAGE_TRANSFER"
    )

    @model_validator(mode="after")
    def finite(self) -> Self:
        duration = (self.ends_at - self.starts_at).total_seconds()
        if (
            self.starts_at.utcoffset() != timedelta(0)
            or self.ends_at.utcoffset() != timedelta(0)
            or self.starts_at.second
            or self.starts_at.microsecond
            or self.starts_at.minute % 15
            or not 0 < duration <= 7 * 86400
            or duration % 900
        ):
            raise ValueError(
                "Explicit UTC quarter-hour windows, positive and at most seven days required"
            )
        if [feed.family for feed in self.feeds] != list(FAMILIES):
            raise ValueError("Exactly one root in NWS/IPAWS/GTFS/WZDx order required")
        if set(self.implementation) != set(PIN_FILES):
            raise ValueError("Complete controller/guard/worker/decoder pins required")
        if self.project_url is not None and not re.fullmatch(
            r"https://[a-z0-9]{10,40}\.supabase\.co", self.project_url
        ):
            raise ValueError("Canonical operator Supabase project URL required")
        slots = int(duration) // 900
        planned = slots * 3 + (slots + 23) // 24
        if self.capture_root is not None and not Path(self.capture_root).is_absolute():
            raise ValueError("Explicit absolute persistent capture destination required")
        if self.max_requests > planned or self.timeout_seconds > self.max_wall_seconds:
            raise ValueError("Request/time bounds exceed the finite plan")
        return self


def campaign_sha(plan: CampaignPlan) -> str:
    plan = CampaignPlan.model_validate(plan)
    return hashlib.sha256(plan.model_dump_json(indent=2).encode()).hexdigest()


class Cycle(ContractModel):
    id: Checksum
    index: StrictInt = Field(ge=0, le=671)
    due_at: AwareDatetime
    ends_at: AwareDatetime
    families: list[Family] = Field(min_length=3, max_length=4)


def cycles(plan: CampaignPlan) -> list[Cycle]:
    plan = CampaignPlan.model_validate(plan)
    sha = campaign_sha(plan)
    count = int((plan.ends_at - plan.starts_at).total_seconds()) // 900
    return [
        Cycle(
            id=digest([sha, index]),
            index=index,
            due_at=plan.starts_at + timedelta(seconds=900 * index),
            ends_at=plan.starts_at + timedelta(seconds=900 * (index + 1)),
            families=list(FAMILIES) if index % 24 == 0 else ["NWS", "GTFS", "WZDX"],
        )
        for index in range(count)
    ]


class CampaignApproval(ContractModel):
    version: Literal["operational-campaign-approval-v1"] = "operational-campaign-approval-v1"
    campaign_sha256: Checksum
    mode: Literal["AUTHORED_OFFLINE", "USER_APPROVED_FINITE_CAPTURE"]
    scope: Literal["ROOT_CAPTURE_ONLY_NO_MODELS_NO_STORAGE_TRANSFER"] = (
        "ROOT_CAPTURE_ONLY_NO_MODELS_NO_STORAGE_TRANSFER"
    )


def proposed_plan(
    identifier: str,
    starts_at: datetime,
    *,
    hours: int,
    response_bytes: int,
    transport_total: int,
    decoded_total: int,
    project_url: str | None = None,
    area: str | None = None,
    capture_root: Path | None = None,
) -> CampaignPlan:
    if isinstance(hours, bool) or not 1 <= hours <= 168:
        raise ValueError("Plan one to168whole hours")
    starts_at = starts_at.astimezone(UTC) if starts_at.tzinfo else starts_at
    feeds = [
        RootFeed(
            family=family,
            endpoint=next(s.endpoint for s in SOURCES if s.key == family),
            params=({"area": area} if area else {})
            if family == "NWS"
            else {"$top": "20", "$orderby": "sent desc"}
            if family == "IPAWS"
            else {},
        )
        for family in FAMILIES
    ]
    slots = hours * 4
    return CampaignPlan(
        campaign_id=identifier,
        project_url=project_url,
        capture_root=str(capture_root) if capture_root is not None else None,
        starts_at=starts_at.astimezone(UTC) if starts_at.tzinfo else starts_at,
        ends_at=starts_at + timedelta(hours=hours),
        feeds=feeds,
        max_requests=slots * 3 + (slots + 23) // 24,
        max_transport_response_bytes=response_bytes,
        max_decoded_response_bytes=response_bytes,
        max_transport_total_bytes=transport_total,
        max_decoded_total_bytes=decoded_total,
        max_wall_seconds=120,
        timeout_seconds=20,
        implementation=implementation_pins(),
    )
