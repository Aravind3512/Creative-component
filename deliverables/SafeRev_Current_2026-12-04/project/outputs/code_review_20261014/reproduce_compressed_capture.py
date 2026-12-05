"""Synthetic mock HTTP only: decoding before byte-limit enforcement and missing gzip trailer."""

import gzip
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import httpx
import httpx._decoders as decoders

sys.path.insert(0, str(Path("tests").resolve()))
from test_capture_worker import NOW, config

from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureWorker

with tempfile.TemporaryDirectory(prefix="saferev-review-compression-") as temporary:
    folder = Path(temporary)
    cfg = config(max_response_bytes=100, max_requests=1)
    cfg.live_enabled = True
    worker = CaptureWorker(cfg, folder / "expansion")
    plain = b"x" * 2_000_000
    compressed = gzip.compress(plain)
    decoded_sizes = []
    original = decoders.GZipDecoder.decode

    def tracked(self, data):
        result = original(self, data)
        decoded_sizes.append(len(result))
        return result

    with (
        patch.object(decoders.GZipDecoder, "decode", tracked),
        httpx.Client(
            transport=httpx.MockTransport(
                lambda req: httpx.Response(
                    200, headers={"Content-Encoding": "gzip"}, stream=httpx.ByteStream(compressed)
                )
            )
        ) as client,
    ):
        expansion = worker.cycle(client, clock=lambda: NOW)
    cfg2 = config(max_requests=1)
    cfg2.live_enabled = True
    second = CaptureWorker(cfg2, folder / "truncated")
    incomplete = gzip.compress(b'{"synthetic":true}')[:-8]
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda req: httpx.Response(
                200, headers={"Content-Encoding": "gzip"}, stream=httpx.ByteStream(incomplete)
            )
        )
    ) as client:
        truncated = second.cycle(client, clock=lambda: NOW)
    bound = bind_capture(
        second.folder,
        truncated[0]["attempt"],
        expected_config_sha256=hashlib.sha256(
            (second.folder / "config.json").read_bytes()
        ).hexdigest(),
    )
    print(
        json.dumps(
            {
                "compressed_input_bytes": len(compressed),
                "configured_decoded_response_limit": 100,
                "largest_decoder_allocation_observed": max(decoded_sizes),
                "expansion_final_status": expansion[0]["status"],
                "truncated_gzip_final_status": truncated[0]["status"],
                "truncated_gzip_capture_usable": bound.capture_usable,
                "truncated_gzip_binding_issues": bound.binding_issues,
                "truncated_gzip_capture_issues": bound.capture_issues,
            },
            indent=2,
        )
    )
