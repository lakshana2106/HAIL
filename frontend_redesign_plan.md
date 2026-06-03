# MarketMind AI 2.0 – Frontend Command Center Redesign Plan

## 1. Current Frontend Analysis
- **Strengths:** Functional components, clean layout, responsive sidebars, integrated charts.
- **Weaknesses:** Data is siloed (separate pages for News, Competitors, etc.); the "narrative" of agent collaboration is hidden behind technical labels; decision-making workflow is disjointed.

## 2. UX Problems
- **The "So What?" Gap:** Data is shown (e.g., a news article), but the business impact (Risk Score) is on a different page.
- **Visual Clutter:** Too many navigation items that distract from high-level decision making.
- **No Storyline:** A judge has to click around to understand that Agent A triggered Agent B.

## 3. Updated Navigation Structure
1. **Dashboard** (Command Center Hub)
2. **Copilot** (AI Advisor)
3. **Intelligence Feed** (Unified Signal Stream)
4. **Risk Center** (Compliance & Market Security)
5. **Forecast Center** (Predictive Outlook)
6. **Approvals** (Governance & HITL)
7. **Reports** (Synthesis & Audit)

## 4. Page-by-Page Wireframes (Mental Model)
- **Dashboard:** Top-down hierarchy. Summary → Live Storyline → Agent Pipeline → Actions.
- **Intelligence Feed:** Visual cards with "Impact Badges" (e.g., Regulatory - High).
- **Risk/Forecast Centers:** Specialized deep-dives with high-fidelity glass cards.

## 5. File-by-File Refactor Plan

### Batch 1: Navigation & Global Framework
- `frontend/components/AppSidebar.tsx`: Implement new 7-item structure.
- `frontend/app/globals.css`: Finalize "Glassmorphism" utility classes (blur, borders).
- `frontend/components/SectionCard.tsx`: Standardize for executive aesthetic.

### Batch 2: The Command Center (Dashboard V3)
- `frontend/app/dashboard/page.tsx`: Full rewrite to follow the "Storytelling" layout (Summary -> Feed -> Collaboration -> Actions).
- `frontend/components/CollaborationTimeline.tsx` (NEW): Visualizing the News -> Risk -> Forecast flow.

### Batch 3: Unified Intelligence & Centers
- `frontend/app/intelligence/page.tsx` (NEW): Combined news/regs/comp/sentiment cards.
- `frontend/app/risks/RisksClient.tsx`: Refactor into "Risk Center".
- `frontend/app/forecast/page.tsx` (NEW): Visualizing 30/90 day predictions.

### Batch 4: Governance & Synthesis
- `frontend/app/approvals/page.tsx`: Polish for executive simplicity.
- `frontend/app/reports/page.tsx`: Refactor for "View Summary" vs "Download" split.

## 6. Demo Flow Mapping (The 30-Second judge Test)
1. **Landing:** Judge sees "Critical Alerts: 2" at the very top.
2. **The Timeline:** Judge sees "RBI issued circular" → "Risk Score Rose to 8.7" → "Forecast turned Negative".
3. **The Collaboration:** Visual icons showing agents talking to each other.
4. **The Action:** Approval card ready for click.
