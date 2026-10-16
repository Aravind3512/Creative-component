"""Registry boundary that persists exact bytes after each public write operation."""

from collections.abc import Sequence

from saferev.group_registry import (
    Access,
    GroupRegistry,
    LinkEvidence,
    RegistryCommit,
    VersionRecord,
)
from saferev.registry_snapshot import create_registry_snapshot


class CheckpointRegistry(GroupRegistry):
    """Snapshot outside the inherited lock, including denied access log writes."""

    def record_access(
        self,
        access: Access,
        *,
        actor: str,
        role: str,
        session: str,
        expected_registry_sha256: str | None = None,
    ) -> str:
        try:
            return super().record_access(
                access,
                actor=actor,
                role=role,
                session=session,
                expected_registry_sha256=expected_registry_sha256,
            )
        finally:
            if self.path.exists():
                create_registry_snapshot(self.path)

    def ingest_with_receipt(
        self,
        versions: Sequence[VersionRecord],
        links: Sequence[LinkEvidence],
        *,
        actor: str,
        role: str,
        session: str,
        expected_registry_sha256: str | None = None,
    ) -> RegistryCommit:
        try:
            return super().ingest_with_receipt(
                versions,
                links,
                actor=actor,
                role=role,
                session=session,
                expected_registry_sha256=expected_registry_sha256,
            )
        finally:
            if self.path.exists():
                create_registry_snapshot(self.path)
