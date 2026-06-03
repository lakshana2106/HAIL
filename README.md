# MarketMind BankAI

AI-powered Banking and FinTech Market Intelligence Platform.

## What this project includes

- News Intelligence Agent
- Competitor Intelligence Agent
- Customer Sentiment Agent
- Trend Detection Agent
- Risk Intelligence Agent
- Regulatory Compliance Agent
- Strategy Recommendation Agent
- Executive Report Agent

## MVP pages

- Executive Dashboard
- Competitor Intelligence
- News Intelligence
- AI Assistant
- Executive Reports

## Stack

- Backend: FastAPI + Python 3.11
- Frontend: Next.js 14 + TypeScript + Tailwind CSS
- Data: PostgreSQL schema, vector DB placeholders for Qdrant/ChromaDB

## Run locally

Backend:

```bash
cd .
python -m venv .venv
.venv\Scripts\activate
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Notes

- The backend starts with synthetic sample data so the UI works immediately.
- Replace sample adapters with live RBI, banking news, app review, and regulatory feeds as you connect real sources.
