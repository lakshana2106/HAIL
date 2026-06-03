# MarketMind BankAI Workspace Instructions

- Build an AI-powered Banking and FinTech Market Intelligence Platform.
- Use FastAPI for backend APIs and Next.js App Router + TypeScript + Tailwind for the frontend.
- MVP priority: Executive Dashboard, Competitor Intelligence, News Intelligence, AI Assistant, Executive Reports.
- Keep implementation modular: agents should live in separate backend modules and UI pages should map to the product sections.
- Prefer clean, production-shaped data models even for sample data.
- Use a consistent API envelope for list endpoints: `{ "data": [...], "meta": { "total": 0, "limit": 20, "offset": 0 } }`.
- Keep documentation up to date when endpoints or schema change.
- Avoid adding unnecessary dependencies unless they support the requested workflow.
