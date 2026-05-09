# Frontend

Next.js, TypeScript, and Tailwind CSS frontend for RentRadar AI by Hermes.

Hermes attribution: UI copy identifies Hermes as associated with Nous Research / NousResearch, while RentRadar remains the Bengaluru rental intelligence product layer.

## Run Locally

```bash
npm install
cp .env.local.example .env.local
npm run dev
```

Open `http://localhost:3000`.

## Environment

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Features

- Text question input
- Browser speech recognition for voice input
- `/ask-text` and `/ask-voice` API calls
- Transcript display
- Truth Score result card
- Risk Level badge
- Fair Rent Range
- Scam Signals
- Questions to Ask
- Negotiation Script
- Browser speech voice reply with no AWS dependency
