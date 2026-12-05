"""Small SQL-result boundary shared by the local and private PostgreSQL ledgers."""

from collections.abc import Iterator, Sequence
from typing import Any, Protocol


class Row(Protocol):
    # DB rows are heterogeneous; callers validate JSON/models at their boundaries.
    def __getitem__(self, key: int | str) -> Any: ...


class Cursor(Protocol):
    @property
    def rowcount(self) -> int: ...

    def fetchone(self) -> Row | None: ...

    def fetchall(self) -> Sequence[Row]: ...

    def __iter__(self) -> Iterator[Row]: ...


class Connection(Protocol):
    def execute(self, query: str, parameters: Sequence[object] = ()) -> Cursor: ...
