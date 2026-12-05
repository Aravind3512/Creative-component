"""Compression boundary regressions: authored bytes and mock HTTP only."""

import gzip
import zlib

import httpx
import httpx._decoders
import pytest

from saferev.bounded_http import decode_chunks, read_response


@pytest.mark.parametrize("encoding,compress", [("gzip", gzip.compress), ("deflate", zlib.compress)])
def test_encoding_boundary_checks_across_chunks_and_at_exact_limit(encoding, compress):
    body = b"authored fixture" * 100
    wire = compress(body)
    assert b"".join(decode_chunks((bytes([b]) for b in wire), encoding, len(body))) == body
    with pytest.raises(httpx.DecodingError, match="incomplete"):
        b"".join(decode_chunks([wire[:-1]], encoding, len(body)))
    with pytest.raises(httpx.DecodingError, match="trailing"):
        b"".join(decode_chunks([wire + b"extra"], encoding, len(body)))


def test_decoder_allocation_is_capped_before_httpx_can_expand(monkeypatch):
    raw = b"x" * 2_000_000
    wire = gzip.compress(raw)
    output_sizes = []
    original = zlib.decompressobj

    class Tracked:
        def __init__(self, *args):
            self.decoder = original(*args)

        def decompress(self, data, max_length):
            assert 0 < max_length <= 101
            result = self.decoder.decompress(data, max_length)
            output_sizes.append(len(result))
            return result

        def __getattr__(self, name):
            return getattr(self.decoder, name)

    monkeypatch.setattr(zlib, "decompressobj", Tracked)
    monkeypatch.setattr(
        httpx._decoders.GZipDecoder,
        "decode",
        lambda *args: pytest.fail("HTTPX automatic decompression must not run"),
    )
    with (
        httpx.Client(
            transport=httpx.MockTransport(
                lambda r: httpx.Response(
                    200, headers={"content-encoding": "gzip"}, stream=httpx.ByteStream(wire)
                )
            )
        ) as client,
        pytest.raises(httpx.DecodingError, match="byte limit"),
    ):
        read_response(client, "GET", "https://example.test", max_bytes=100)
    assert output_sizes and max(output_sizes) <= 101


@pytest.mark.parametrize("encoding", ["br", "gzip, deflate", "zstd"])
def test_unknown_or_chained_encodings_are_explicit_failures(encoding):
    with pytest.raises(httpx.DecodingError, match="Unsupported"):
        b"".join(decode_chunks([b"authored"], encoding, 100))


def test_shared_http_rejects_gzip_trailer_loss_but_accepts_complete_representation():
    wire = gzip.compress(b'{"fixture":true}')
    for payload, valid in [(wire, True), (wire[:-8], False)]:
        with httpx.Client(
            transport=httpx.MockTransport(
                lambda r, payload=payload: httpx.Response(
                    200, headers={"content-encoding": "gzip"}, stream=httpx.ByteStream(payload)
                )
            )
        ) as client:
            if valid:
                assert read_response(client, "GET", "https://example.test", max_bytes=100) == (
                    b'{"fixture":true}'
                )
            else:
                with pytest.raises(httpx.DecodingError, match="incomplete"):
                    read_response(client, "GET", "https://example.test", max_bytes=100)
