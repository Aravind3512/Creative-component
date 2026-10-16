"""One bounded empty-request cold-start diagnostic; no source or claim generation."""

import fcntl
import hashlib
import json
import os
import signal
import tempfile
import time
from pathlib import Path

import httpx

from saferev.bounded_http import read_response, response_chunks
from saferev.research_model import ModelConfig

OUT = Path("outputs/integrated_delivery_v1/runtime_preload_v1")


def main() -> None:
    config = ModelConfig.model_validate_json(
        Path("data/research_pipeline/model_config.json").read_bytes()
    )
    request = {
        "model": config.model,
        "stream": False,
        "keep_alive": "5m",
        "options": {"num_ctx": config.num_ctx},
    }
    with (OUT / "request.json").open("x") as handle:
        json.dump(
            {
                "request": request,
                "max_wall_seconds": 180,
                "max_response_bytes": 100000,
                "max_load_requests": 1,
                "source_bearing_prompts": 0,
                "retries": 0,
                "purpose": "Cold-start diagnostic, separate from failed authored proposal pilot",
                "official_preload_documentation": "https://docs.ollama.com/faq#how-can-i-preload-a-model-into-ollama-to-get-faster-response-times",
            },
            handle,
            indent=2,
        )
    lock_path = Path(tempfile.gettempdir()) / (
        "saferev-model-" + hashlib.sha256(str(Path.cwd()).encode()).hexdigest()[:16] + ".lock"
    )
    started = time.monotonic()
    previous = signal.getsignal(signal.SIGALRM)

    def expired(signum: int, frame: object) -> None:
        raise TimeoutError("Preload diagnostic reached its 180-second wall bound")

    result: dict[str, object] = {}
    try:
        with lock_path.open("a+b") as lock, httpx.Client(trust_env=False) as client:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            raw = read_response(
                client, "GET", "http://127.0.0.1:11434/api/tags", max_bytes=100000, timeout=5
            )
            (OUT / "inventory.raw").write_bytes(raw)
            models = json.loads(raw)["models"]
            if not any(
                m.get("name") == config.model and m.get("digest") == config.digest for m in models
            ):
                raise ValueError("Pinned model not installed; no download/substitution")
            signal.signal(signal.SIGALRM, expired)
            signal.setitimer(signal.ITIMER_REAL, 180)
            with (
                (OUT / "response.raw").open("xb") as response_file,
                client.stream(
                    "POST", "http://127.0.0.1:11434/api/generate", json=request, timeout=180
                ) as response,
            ):
                for chunk in response_chunks(response, 100000):
                    response_file.write(chunk)
                    response_file.flush()
                    os.fsync(response_file.fileno())
                response.raise_for_status()
            payload = json.loads((OUT / "response.raw").read_bytes())
            if payload.get("done") is not True or payload.get("response"):
                raise ValueError("Unexpected preload response; original retained")
            result = {"status": "PRELOADED_NO_SOURCE_GENERATION", "response": payload}
    except Exception as error:
        result = {
            "status": "PRELOAD_FAILED_RETAINED",
            "error_type": type(error).__name__,
            "reason": str(error),
        }
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        result.update(elapsed_seconds=time.monotonic() - started, source_prompts=0)
        with (OUT / "result.json").open("x") as handle:
            json.dump(result, handle, indent=2)
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
