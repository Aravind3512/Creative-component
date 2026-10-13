# SafeRev alert workspace

A Streamlit application for inspecting public-safety messages from NWS, FEMA IPAWS,
GTFS-Realtime transit and WZDx road-work feeds. It supports bounded manual capture,
evidence-backed single-alert analysis, local analysis history and controlled revision
research views. Model output is research material, not official safety guidance.

## Setup

Requires Python 3.11 or later.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install .
streamlit run app.py
```

Open the URL printed by Streamlit, normally http://localhost:8501. On Windows,
activate the environment with `.venv\Scripts\Activate.ps1` instead.

The application creates runtime capture files and its SQLite history under `data/`
as needed. This repository does not include saved datasets, databases, annotations,
reports, tests, agent configuration or historical experiment artifacts.

## Model service

Source inspection can be used without an inference service. To analyze alerts,
Ollama must be reachable at `http://localhost:11434` from the environment running the
application. The existing default model is `qwen3:4b`.

```sh
ollama pull qwen3:4b
ollama serve
```

Run these in the application environment when compatible resources are available.
A cloud environment's localhost refers to that cloud environment, not your laptop.
This repository upload does not install Ollama, provide hosted inference, choose a
new provider or deploy a running service. Model failures are displayed explicitly.

## Source and storage limits

Feed refresh is manual and bounded; no continuous monitoring runs automatically.
IPAWS is a delayed archive. Feed URLs determine geographic coverage. Source-declared
references are candidate links, and exact quotations do not prove semantic correctness
or authenticated complete chains. Historical records remain local to the running
application environment and should be stored on persistent storage if needed.
