# RentRadar AI by Hermes

RentRadar AI by Hermes is a Bengaluru-only rental intelligence MVP. It is not a marketplace. It is an AI second-opinion system for renters who want to check rent fairness, deposit risk, scam language, area tradeoffs, and negotiation strategy before paying anyone.

Hermes attribution: this project treats Hermes as the real Hermes identity associated with Nous Research / NousResearch, not as a generic invented assistant. RentRadar is the rental intelligence product layer built around that Hermes identity.

## Architecture

Frontend Next.js calls FastAPI. FastAPI calls Hermes Agent logic. Hermes Agent calls local rental tool functions in-process. Those tools search Elastic Cloud when configured, otherwise they use bundled Bengaluru sample data. Final answers are generated deterministically from Elastic/sample benchmarks and scoring context. Voice input and voice reply run in the browser, so the MVP has no AWS dependency.

MCP status: this repo includes a Python MCP server wrapper around the same rental tools, but the current MVP request path does not use MCP protocol yet. It is future-ready infrastructure, not the active runtime path.

The EC2 machine can later run both:

- FastAPI backend
- Python MCP server over stdio or localhost-only transport, when an MCP client is added

Do not expose the MCP server publicly if you enable it. It should only run locally on EC2 and should never allow arbitrary shell execution.

## Local Setup

```bash
cd rentradar-hermes/backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Seed Elastic Cloud if credentials are configured. Without Elastic credentials, this command confirms sample fallback mode.

```bash
python scripts/seed_elastic.py
```

Run the frontend:

```bash
cd ../frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Demo Query

Try:

```text
Is 45k for 2BHK in HSR fair?
```

Expected behavior:

- Structured answer appears
- Truth Score appears
- Risk level appears
- Fair rent range appears
- Voice reply works in the browser even in local fallback mode
- Elastic Cloud is used only when configured
- Local fallback works without Elastic credentials

## Elastic Cloud

Elastic Cloud is the only external cloud service used by this MVP. It is enabled when both values are present:

```bash
ELASTIC_CLOUD_ID=
ELASTIC_API_KEY=
```

## EC2 Deployment Notes

1. Launch an Ubuntu EC2 instance.
2. Open ports `22`, `80`, `443`, and temporarily `8000` for backend testing.
3. Install Python 3.11+, Node.js 20+, Nginx, and Git.
4. Pull this repo onto EC2.
5. Create `backend/.env` with real Elastic Cloud values.
6. Run the backend with systemd and Uvicorn.
7. Run the frontend on Vercel or build it on EC2.
8. Configure Nginx as a reverse proxy to FastAPI.
9. Add HTTPS with Certbot when the domain is ready.

If you enable the optional MCP server later, keep it bound to local execution only.
