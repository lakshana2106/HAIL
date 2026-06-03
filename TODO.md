# TODO - MarketMind end-to-end build/connection completion

## Step 1: Frontend build blockers

- [ ] Fix `frontend/app/risks/page.tsx` compilation issue (hooks used in server component). Split into server wrapper + client component.

## Step 2: Validate frontend endpoints

- [ ] Smoke-check calls used by key pages: dashboard, risks (dashboard/high/list), workflows (list/latest/run), login/auth.

## Step 3: Backend endpoint completeness

- [ ] Verify routers included in `backend/main.py` match frontend base paths.
- [ ] Ensure auth endpoints exist: `/api/auth/google`, `/api/auth/logout`, `/api/auth/me`.

## Step 4: Build all

- [ ] Run backend (`uvicorn`) and frontend (`next dev`) to confirm TypeScript/Next and FastAPI start.
- [ ] Fix any remaining TS compile errors and runtime 404/500 mismatches.
