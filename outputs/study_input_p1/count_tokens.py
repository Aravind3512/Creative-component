"""P1 local token counting only, using installed assets; no generation endpoint."""

import hashlib
import json
import os
import socket
import subprocess
import time
from contextlib import suppress
from pathlib import Path

import httpx

from saferev.model_runtime.study_input import INSTRUCTIONS

OUT = Path(__file__).resolve().parent
SERVER = Path("/Applications/Ollama.app/Contents/Resources/llama-server")
SERVER_SHA = "c8bbfac5e73a6f04f0dd2d91dde8f9934c0f1526b862f6129703be8d158a25db"
MODEL_SHA = "3e4cb14174460404e7a233e531675303b2fbf7749c02f91864fe311ab6344e4f"
MODEL = Path.home() / ".ollama/models/blobs" / ("sha256-" + MODEL_SHA)
BASE = "http://127.0.0.1:18081"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def main():
    report = OUT / "token_counts.json"
    if report.exists() or (OUT / "tokenizer_server.log").exists():
        raise RuntimeError("Retained token-count attempt exists; no silent repeat")
    assert sha(SERVER) == SERVER_SHA and sha(MODEL) == MODEL_SHA
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 18081))  # Refuse an already occupied endpoint.
    command = [
        str(SERVER), "--model", str(MODEL), "--host", "127.0.0.1", "--port", "18081",
        "--ctx-size", "512", "--parallel", "1", "--threads", "1", "--gpu-layers", "0",
        "--predict", "0", "--no-warmup", "--no-webui", "--no-slots",
    ]
    started = time.monotonic()
    result = {
        "purpose": "OFFLINE_TOKENIZER_COUNTS_NOT_INFERENCE_OR_RUNTIME_QUALIFICATION",
        "server_sha256": SERVER_SHA, "model_blob_sha256": MODEL_SHA,
        "command": command, "model_calls": 0, "generated_tokens": 0,
        "installations": 0, "requests": [], "counts": {},
        "context_4096_status": "UNMEASURED_FULL_PROMPT",
    }
    environment = {"PATH": os.defpath, "HOME": str(Path.home())}
    with (OUT / "tokenizer_server.log").open("wb") as log:
        process = subprocess.Popen(command, stdout=log, stderr=log, env=environment)
        try:
            with httpx.Client(trust_env=False, follow_redirects=False, timeout=3) as client:
                ready = False
                for _ in range(12):
                    if process.poll() is not None:
                        raise RuntimeError("Installed tokenizer server exited before readiness")
                    result["requests"].append("GET /health")
                    with suppress(httpx.TransportError):
                        ready = client.get(BASE + "/health").status_code == 200
                    if ready:
                        break
                    time.sleep(2)
                if not ready:
                    raise TimeoutError("Bounded tokenizer startup exhausted; no inference")
                texts = {
                    p.name: p.read_text().removesuffix("\n")
                    for p in sorted((OUT / "revision_2").glob("*_compact.json"))
                }
                assert len(texts) == 6
                texts["decoding_instructions"] = INSTRUCTIONS
                for name, text in texts.items():
                    if time.monotonic() - started > 75 or len(text) > 20000:
                        raise TimeoutError("Token-count time/input bound exceeded")
                    result["requests"].append("POST /tokenize")
                    with client.stream("POST", BASE + "/tokenize", json={
                        "content": text, "add_special": False, "parse_special": True,
                        "with_pieces": False,
                    }) as response:
                        response.raise_for_status()
                        raw = b""
                        for chunk in response.iter_bytes():
                            raw += chunk
                            if len(raw) > 1_000_000:
                                raise ValueError("Token-count response bound exceeded")
                    (OUT / f"tokens_{name}.json").write_bytes(raw + b"\n")
                    tokens = json.loads(raw)["tokens"]
                    assert isinstance(tokens, list) and all(type(t) is int for t in tokens)
                    result["counts"][name] = len(tokens)
                real = {k: v for k, v in result["counts"].items() if k.startswith("real_")}
                if any(n > 4096 for n in real.values()):
                    result["context_4096_status"] = "REAL_PAYLOAD_ALONE_EXCEEDS_CONTEXT"
                result["status"] = "TOKEN_COUNTS_RETAINED"
        except BaseException as error:
            result.update(
                status="FAILED_STOPPED", error_type=type(error).__name__, reason=str(error)
            )
            raise
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=5)
            result["server_exit_code"] = process.returncode
            result["owned_process_stopped"] = process.poll() is not None
            result["elapsed_seconds"] = time.monotonic() - started
            report.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
