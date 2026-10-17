"""New lossless-input development version, with separately retained bounded preload."""

import json
from pathlib import Path

import httpx

from saferev.bounded_http import response_chunks
from saferev.research_demo import fixture_packet, make_permit
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_store import ResearchStore
from saferev.research_worker import _wall_limit, run_worker

OUT = Path("outputs/compact_native_v2/lossless_input_v4")


def main() -> None:
    config = ModelConfig.model_validate_json(
        Path("data/research_pipeline/model_config.json").read_bytes()
    )
    gateway = LocalOllama(config)
    packet = fixture_packet("WZDX")
    store = ResearchStore(OUT / "research.sqlite")
    store.create_catalog("lossless-input-v4", packet.prior_claims)
    permit = make_permit(packet, "lossless-input-v4", "structured", gateway.configuration())
    job = store.enqueue(packet, permit)
    with (OUT / "request_manifest.json").open("x") as handle:
        json.dump(
            {
                "purpose": "NEW_LOSSLESS_INPUT_ENCODING_DEVELOPMENT_VERSION",
                "change": "Repeated source identities interned by index; exact expansion is checked "
                "against the complete original JSON. No field, citation, scope or time "
                "is dropped. Earlier raw attempts and executed code remain.",
                "configuration": gateway.configuration(),
                "permit": permit.model_dump(mode="json"),
                "packet": packet.model_dump(mode="json"),
                "max_generation_calls": 2,
                "max_preload_requests": 1,
                "max_preload_seconds": 90,
                "max_worker_seconds": 180,
                "max_total_seconds": 270,
                "retries": 0,
            },
            handle,
            indent=2,
        )
    try:
        with _wall_limit(90), httpx.Client(trust_env=False) as client:
            request = {
                "model": config.model,
                "stream": False,
                "keep_alive": "5m",
                "options": {"num_ctx": config.num_ctx},
            }
            (OUT / "preload_request.json").write_text(json.dumps(request) + "\n")
            with (
                (OUT / "preload_response.raw").open("xb") as handle,
                client.stream(
                    "POST", "http://127.0.0.1:11434/api/generate", json=request, timeout=90
                ) as response,
            ):
                for chunk in response_chunks(response, 100000):
                    handle.write(chunk)
                    handle.flush()
                response.raise_for_status()
            if json.loads((OUT / "preload_response.raw").read_bytes()).get("done") is not True:
                raise ValueError("Preload not complete; no proposal is attempted")
    except Exception as error:
        (OUT / "preload_failure.json").write_text(
            json.dumps({"type": type(error).__name__, "reason": str(error)}) + "\n"
        )
        raise
    run_worker(store, gateway, max_jobs=1, max_seconds=180)
    record = store.job(job)
    with (OUT / "result.json").open("x") as handle:
        json.dump(
            {
                "job": record.model_dump(mode="json"),
                "attempts": store.attempts(job),
                "catalog": [c.model_dump(mode="json") for c in store.catalog("lossless-input-v4")],
            },
            handle,
            indent=2,
        )
    print(
        json.dumps(
            {
                "status": record.status,
                "attempts": len(store.attempts(job)),
                "reason": record.outcome.get("reason"),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
