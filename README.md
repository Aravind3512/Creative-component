# SafeRev Demo-1

SafeRev Demo-1 is a local research prototype for safe revision of evolving
public-safety information. Its invariant is:

> A claim not explicitly targeted by a validated revision operation must remain unchanged.

The language model can only propose a typed `RevisionProposal`. It never writes application
state or SQLite. Pydantic validates the proposal, deterministic Python checks its evidence and
targets, and only then can deterministic code apply and persist the revision.

## Architecture

```text
Seeded state + update
  -> Ollama / qwen3:4b
  -> Pydantic RevisionProposal
  -> deterministic validation
  -> apply_revision() on a deep copy
  -> SQLite successful-run record
  -> Streamlit Session State

NWS active-alert index
  -> one individual CAP 1.2 alert
  -> exact immutable XML under data/raw/
  -> NormalizedMessage
  -> Streamlit
```

The NWS pipeline is intentionally independent from the seeded revision scenario. Demo-1 does
not reconstruct alert chains or treat a random live alert as a revision update.

## Prerequisites

- macOS or another local environment with Python 3.11 or newer
- [Ollama](https://ollama.com/) installed
- Internet access for the one-time model pull and live NWS demonstration

This project was developed with Python 3.14.3. Ruff and mypy target Python 3.11 syntax and
types, but a Python 3.11 runtime was not available for a separate execution check.

## Setup

From this repository:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
```

The shell activation lasts only for the current Terminal window. In a new window, return to the
repository and run `source .venv/bin/activate` again.

## Start Ollama and install the model

First check whether Ollama is already serving:

```bash
curl -sS http://localhost:11434/api/tags
```

If that command cannot connect, leave this command running in a separate Terminal window:

```bash
ollama serve
```

In the project Terminal, pull and verify the required model:

```bash
ollama pull qwen3:4b
ollama list
```

The model is approximately 2.5 GB. Initial structured inference can take roughly a minute on
local hardware. The client has a 180-second timeout and fails closed if the service, model,
response JSON, or proposal schema is invalid.

## Launch the application

```bash
source .venv/bin/activate
streamlit run app.py
```

Open the local URL printed by Streamlit, normally <http://localhost:8501>.

### Revision scenario

1. Inspect the four seeded `CLOSED` claims.
2. Leave the source update as `Zone A has reopened.`.
3. Select **Generate LLM revision**. This does not mutate state.
4. Inspect the proposal JSON, target ID, operation, and exact evidence span.
5. Select **Validate and apply**.
6. Confirm Zone A is `OPEN` and the B/C/D preservation check is `True`.

After a successful apply, another update can be generated against the current session state.
Reset restores the original four claims. A successful `APPLY` is written to SQLite before
Session State advances. `NOOP` and `DEFER` return an equivalent deep copy and are not stored as
mutation runs.

If Ollama fails, the page displays the error and then reveals a separate, clearly labeled
deterministic fallback button. The fallback is never automatic and accepts only the exact seeded
Zone A sentence while that claim is active.

### Live CAP ingest

The optional filter must be blank or a two-letter state code such as `TX`. Select **Fetch live
CAP** to retrieve one active alert. The app saves the exact XML bytes before normalization and
then displays the normalized record, raw path, and SHA-256 checksum. Network, HTTP, XML, and
validation errors are displayed without stopping the application.

## Data locations

- `data/fixtures/sample_cap.xml`: deterministic offline CAP fixture
- `data/raw/*.xml`: fetched immutable CAP bytes; ignored by Git
- `data/saferev.db`: successful revision runs; ignored by Git

SQLite contains one `demo_run` table with `created_at`, `source_message_id`, `decision`, proposal
JSON, and before/after state JSON. Raw API data and the runtime database are local artifacts.

## Tests and quality gates

Run the required checks from the activated environment:

```bash
python -m compileall -q src app.py
ruff check .
mypy src
pytest -q
```

The tests cover scoped replacement, input immutability, unknown and inactive targets, exact
evidence matching, atomic multi-operation rejection, `ADD`/`REPLACE`/`RETRACT`/`CONFIRM`,
`NOOP`/`DEFER`, deterministic fallback restrictions, Ollama boundary failures, SQLite, CAP 1.2
normalization, immutable bytes, and mocked NWS request behavior.

External smoke checks are separate from offline tests:

```bash
curl -sS http://localhost:11434/api/tags
```

Use the Streamlit buttons to verify real model inference and the live NWS service. Never infer
external-service success from the unit tests alone.

## Three-minute demonstration

1. **0:00–0:25:** State the invariant and show Zones A–D as `CLOSED`.
2. **0:25–1:10:** Generate the default update with Qwen; explain that it is only a proposal.
3. **1:10–1:40:** Point out `REPLACE`, `zone-a-status`, `OPEN`, and the exact evidence span.
4. **1:40–2:05:** Validate/apply; show A=`OPEN`, B/C/D=`CLOSED`, and the preservation result.
5. **2:05–2:25:** Explain chaining, Reset, and the explicit fallback-after-failure behavior.
6. **2:25–2:55:** Fetch a state-filtered NWS CAP alert and show normalized data and raw checksum.
7. **2:55–3:00:** Reiterate that model output cannot directly mutate or persist state.

## Troubleshooting

- **Cannot connect to Ollama:** run `ollama serve` in another Terminal and recheck `/api/tags`.
- **Model missing:** run `ollama pull qwen3:4b` and confirm it appears in `ollama list`.
- **Model timeout or invalid proposal:** state remains unchanged; retry or use the visibly labeled
  fallback for the exact seeded scenario.
- **No NWS alert:** try a blank filter or another two-letter state; active-alert availability
  changes continuously.
- **Port 8501 is busy:** launch with `streamlit run app.py --server.port 8502`.

## Demo-1 limits

This is not a production alerting system. It has no authentication, deployment configuration,
temporal claim activation, alert-chain reconstruction, background workers, or autonomous agents.
