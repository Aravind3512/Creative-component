"""Exact installed-asset token preflight for Q2; no generation endpoints."""

import hashlib
import json
import os
import socket
import subprocess
import time
from contextlib import suppress
from pathlib import Path

import httpx

from saferev.bounded_http import read_response
from saferev.model_runtime.context_input import GGUF_SHA, TOKENIZER_SHA, TokenProof
from saferev.research_contract import canonical, digest

SERVER = Path("/Applications/Ollama.app/Contents/Resources/llama-server")
MODEL = Path.home() / ".ollama/models/blobs" / ("sha256-" + GGUF_SHA)
BASE = "http://127.0.0.1:18081"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


class InstalledTokenizer:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(exist_ok=True)

    def __call__(self, prompt):
        key = digest(prompt)
        out = self.directory / key
        proof_path = out / "proof.json"
        if proof_path.exists():
            proof = TokenProof.model_validate_json(proof_path.read_bytes())
            raw = json.loads((out / "tokens.json").read_bytes())
            assert proof.prompt_sha256 == key and proof.token_ids_sha256 == digest(raw["tokens"])
            assert len(raw["tokens"]) == proof.tokens
            assert sha(SERVER) == TOKENIZER_SHA and sha(MODEL) == GGUF_SHA
            return proof
        if out.exists():
            raise RuntimeError("Interrupted/failed preflight retained; no silent repeat")
        assert sha(SERVER) == TOKENIZER_SHA and sha(MODEL) == GGUF_SHA
        out.mkdir()
        (out / "prompt.txt").write_text(prompt)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 18081))
        command = [
            str(SERVER), "--model", str(MODEL), "--host", "127.0.0.1", "--port", "18081",
            "--ctx-size", "512", "--parallel", "1", "--threads", "1", "--gpu-layers", "0",
            "--predict", "0", "--no-warmup", "--no-webui", "--no-slots",
        ]
        started = time.monotonic()
        report = {"command": command, "model_calls": 0, "requests": [], "status": "RUNNING"}
        with (out / "server.log").open("wb") as log:
            process = subprocess.Popen(
                command, stdout=log, stderr=log, env={"PATH": os.defpath, "HOME": str(Path.home())}
            )
            try:
                with httpx.Client(trust_env=False, follow_redirects=False) as client:
                    ready = False
                    for _ in range(12):
                        if process.poll() is not None:
                            raise RuntimeError("Installed tokenizer exited before readiness")
                        report["requests"].append("GET /health")
                        with suppress(httpx.HTTPError):
                            ready = json.loads(read_response(
                                client, "GET", BASE + "/health", max_bytes=10000, timeout=3
                            ))["status"] == "ok"
                        if ready:
                            break
                        time.sleep(2)
                    if not ready or time.monotonic() - started > 65:
                        raise TimeoutError("Bounded tokenizer startup exhausted")
                    report["requests"].append("POST /tokenize")
                    raw = read_response(
                        client, "POST", BASE + "/tokenize", max_bytes=1_000_000, timeout=10,
                        json_body={"content": prompt, "add_special": True,
                                   "parse_special": True, "with_pieces": False},
                    )
                (out / "tokens.json").write_bytes(raw + b"\n")
                tokens = json.loads(raw)["tokens"]
                assert tokens and all(type(t) is int for t in tokens)
                proof = TokenProof(
                    prompt_sha256=key, tokenizer_sha256=TOKENIZER_SHA, gguf_sha256=GGUF_SHA,
                    tokens=len(tokens), token_ids_sha256=digest(tokens),
                )
                proof_path.write_bytes(canonical(proof.model_dump(mode="json")) + b"\n")
                report["status"] = "TOKENIZED_NO_INFERENCE"
                return proof
            except BaseException as failure:
                report.update(
                    status="FAILED_STOPPED", failure=f"{type(failure).__name__}: {failure}"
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
                report.update(elapsed_seconds=time.monotonic() - started,
                              server_exit_code=process.returncode, owned_process_stopped=True)
                (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
