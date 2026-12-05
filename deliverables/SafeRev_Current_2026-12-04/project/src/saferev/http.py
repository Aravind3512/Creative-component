"""Small bounded HTTP boundary shared by source adapters."""

import httpx


def read_response(
    client: httpx.Client,
    method: str,
    url: str,
    *,
    max_bytes: int,
    timeout: float = 20.0,
    headers: dict[str, str] | None = None,
    params: dict[str, str] | None = None,
    json_body: object = None,
) -> bytes:
    """Stop oversized responses during download, including decoded compression."""
    with client.stream(
        method,
        url,
        headers=headers,
        params=params,
        json=json_body,
        timeout=timeout,
        follow_redirects=False,
    ) as response:
        response.raise_for_status()
        result = bytearray()
        for chunk in response.iter_bytes(chunk_size=65_536):
            if len(result) + len(chunk) > max_bytes:
                raise ValueError(f"Response exceeds the {max_bytes:,}-byte limit")
            result.extend(chunk)
        return bytes(result)
