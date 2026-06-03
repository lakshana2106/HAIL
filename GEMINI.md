# MarketMind AI 2.0 - Executive Intelligence Command Center

MarketMind AI 2.0 is a premium autonomous intelligence platform designed for banking leadership. It transforms raw market signals into a coherent strategic narrative through agentic collaboration and predictive foresight.

## Design Language: Executive Glassmorphism
The interface uses a high-fidelity design system inspired by Bloomberg Terminal and Palantir.
- **Glass Cards:** Deep blur effects (`backdrop-blur-xl`) with subtle gradient borders.
- **Executive Values:** High-impact typography for critical metrics.
- **Storytelling Feed:** Sequential visualization of how events trigger agent responses.

## Core Centers

### 1. Command Center (Dashboard)
The primary landing page that tells the 24-hour market story.
- **Executive Summary:** Critical Alerts, Weighted Risk Score, and Forecast Outlook.
- **Intelligence Storyline:** A live timeline of events and agent actions.
- **Autonomous Orchestration:** Visual mapping of Agent-to-Agent logic.

### 2. AI Executive Copilot
Conversational advisor for natural language strategic queries.
- **Verification:** Every answer includes verified citations from the knowledge base.
- **Intents:** Specialized routing for Risk, Competitor, and Trend inquiries.

### 3. Risk & Forecast Centers
- **Risk Center:** Deterministic V2 scoring (40/20/20/20) with categorical heatmaps.
- **Forecast Center:** 30/90 day predictive modeling via Gemini reasoning.

### 4. Governance (Approvals)
The "Human-in-the-Loop" layer where AI recommendations are validated by executives before execution.

## Building and Running

### Backend
1. **Environment**: Python 3.10+.
2. **Database**: SQLite (local dev) or PostgreSQL.
3. **Run**: `uvicorn backend.main:app --reload --port 8000`

### Frontend
1. **Install**: `npm install`
2. **Run**: `npm run dev` (Access at `http://localhost:3000`)

## The Winning Demo Flow (60 Seconds)
1. **The Pulse:** Show the Command Center; point out the **Risk Score (8.4)** and **Critical Alerts**.
2. **The Story:** Explain the **Intelligence Storyline** (RBI circular → Competitor move → Risk Spike).
3. **The Logic:** Show the **Collaboration Timeline** to explain how agents passed data.
4. **The Action:** Move to **Approvals** and click "APPROVE" on the automated KYC strategy.
5. **The Closer:** Ask the **Copilot**: "What RBI changes matter most?" and show the verified sources.
