# Backend

FastAPI backend for RentRadar AI by Hermes.

Hermes attribution: Hermes refers to the real Hermes identity associated with Nous Research / NousResearch. The backend supports an optional OpenAI Responses API layer with web search and structured source citations, plus deterministic fallback based on RentRadar scoring and benchmark context.

## Run Locally

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Health check:

```bash
curl http://localhost:8000/health
```

Ask Hermes:

```bash
curl -X POST http://localhost:8000/ask-text \
  -H "Content-Type: application/json" \
  -d '{"message":"Is 45k for 2BHK in HSR fair?"}'
```

Seed Elastic or sample mode:

```bash
python scripts/seed_elastic.py
```

## Endpoints

- `GET /health`
- `POST /ask-text`
- `POST /ask-voice`
- `POST /seed`
- `POST /verify` (synchronous verification)
- `POST /verify/jobs` (create asynchronous verification job)
- `GET /verify/jobs/{job_id}` (poll job status/result)

`/ask-voice` expects multipart form data with a `transcript` string. The frontend gets that transcript from browser speech recognition, so no cloud transcription provider is required.

## Environment

Copy `.env.example` to `.env`.

Elastic Cloud is enabled when both values are present:

```bash
ELASTIC_CLOUD_ID=
ELASTIC_API_KEY=
```

LLM web-search generation is enabled when these values are present:

```bash
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=
LLM_BASE_URL=https://api.openai.com/v1
```

Without Elastic credentials, the backend uses bundled Bengaluru sample data. Without LLM credentials or if the LLM call fails, the backend falls back to deterministic response generation.

## Response Sources

`POST /ask-text` and `POST /ask-voice` responses include:

- `sources`: array of `{ title, url, snippet }`

When OpenAI web search returns citations, `sources` is populated. In fallback mode, `sources` is an empty array.

## Verification Modes

`/verify` supports `target_type`:

- `url_fact_check`
- `text_claim_check`
- `listing_authenticity`
- `price_validation`

For deep checks, use async jobs:

1. `POST /verify/jobs` with the same payload (`mode` forced to async)
2. Poll `GET /verify/jobs/{job_id}` until status is `completed` or `failed`

Verification responses include:

- claim-level verdicts (`supported`, `contradicted`, `insufficient_evidence`)
- source evidence with provenance
- execution trace for debugging

## MCP Server

The MVP API does not currently call the MCP server over protocol. FastAPI imports local rental tool functions in-process for reliability and speed. The MCP server below is an optional wrapper around those same tools for a future MCP client.

Run locally:

```bash
python -m mcp_server.server
```

Security note: do not expose this MCP server publicly.
