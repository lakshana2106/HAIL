from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.data.sample_data import COMPETITORS as _sample_competitors
from backend.agents.news_agent import detect_news_event, list_news
from backend.agents.regulatory_agent import compliance_action, list_regulatory_updates
from backend.agents.reports_agent import weekly_report
from backend.agents.risk_agent import RiskAgent
from backend.agents.risk_agent import detect_risk, list_risks
from backend.api.risk_routes import router as risk_router
from backend.api.auth_routes import router as auth_router

from backend.auth.auth_dependencies import JWT_COOKIE_NAME, get_current_user
from fastapi import Request


from backend.agents.sentiment_agent import analyze_review, list_reviews, sentiment_summary


from backend.connectors.play_store_scraper import fetch_playstore_reviews
from backend.data.sample_data import REVIEWS
from backend.kb.resource_map import list_all_resources, list_resources_for_agent
from backend.api.regulatory_routes import router as regulatory_router
from backend.api.competitor_routes import router as competitor_router
from backend.api.news_routes import router as news_router
from backend.api.sentiment_routes import router as sentiment_router
from backend.api.trend_routes import router as trend_router
from backend.agents.strategy_agent import recommend_strategy
from backend.agents.trend_agent import list_trends, trend_forecast

app = FastAPI(title='MarketMind BankAI API', version='0.1.0')

app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


# Public routes
app.include_router(auth_router, prefix='/api')

# Protected intelligence routes
from backend.api.rag_routes import router as rag_router
from backend.api.copilot_routes import router as copilot_router
from backend.api.recommendation_routes import router as recommendation_router
from backend.services.alert_service import AlertService

app.include_router(rag_router, prefix='/api')
app.include_router(copilot_router, prefix='/api')
app.include_router(recommendation_router, prefix='/api')
app.include_router(regulatory_router, prefix='/api')
app.include_router(competitor_router, prefix='/api')
app.include_router(news_router, prefix='/api')
app.include_router(sentiment_router, prefix='/api')
app.include_router(trend_router, prefix='/api')
app.include_router(risk_router, prefix='/api')
from backend.api.executive_report_routes import router as executive_report_router
app.include_router(executive_report_router, prefix='/api')
from backend.api.workflow_routes import router as workflow_router
app.include_router(workflow_router, prefix='/api')


@app.get('/api/alerts/recent')
def recent_alerts() -> dict[str, Any]:
    return {'data': AlertService.get_recent_alerts()}


# Router-level protection (simple global dependency via app middleware)
@app.middleware('http')
async def auth_middleware(request: Request, call_next):

    # allow health and auth/google
    path = request.url.path
    if path in ['/api/health', '/api/auth/google', '/api/auth/logout']:
        return await call_next(request)
    if path.startswith('/api/auth/me'):
        # will be handled by dependency in route wiring if needed
        return await call_next(request)
    if path.startswith('/api'):
        token = request.cookies.get(JWT_COOKIE_NAME)
        if not token:
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=401, content={'detail': 'Not authenticated'})
        try:
            from backend.auth.jwt_service import decode_access_token
            decode_access_token(token)
        except Exception:
            from fastapi.responses import JSONResponse
            return JSONResponse(status_code=401, content={'detail': 'Invalid token'})

    return await call_next(request)


def envelope(items: list[Any], limit: int, offset: int) -> dict[str, Any]:
    return {'data': items, 'meta': {'total': len(items), 'limit': limit, 'offset': offset}}


@app.get('/api/dashboard')
def dashboard() -> dict[str, Any]:
    news = list_news()
    risks = list_risks()
    trends = list_trends()
    updates = list_regulatory_updates()
    return {
        'metrics': {
            'competitors_tracked': len(_sample_competitors),
            'news_articles_today': len(news),
            'risk_alerts': len(risks),
            'market_opportunities': 7,
        },
        'trend_chart': [trend['trend_name'] for trend in trends],
        'risk_alerts': risks,
        'latest_market_events': [item['title'] for item in news[:3]],
        'regulatory_updates': updates,
    }




@app.get('/api/health')
def health() -> dict[str, str]:
    return {'status': 'ok'}


@app.get('/api/risks')
def risks(limit: int = 20, offset: int = 0) -> dict[str, Any]:
    return envelope(list_risks()[offset: offset + limit], limit, offset)


@app.get('/api/regulatory')
def regulatory(limit: int = 20, offset: int = 0) -> dict[str, Any]:
    updates = list_regulatory_updates()
    enriched = [{**item, **compliance_action(item['title'])} for item in updates]
    return envelope(enriched[offset: offset + limit], limit, offset)


@app.post('/api/news/detect')
def news_detect(payload: dict[str, Any]) -> dict[str, Any]:
    headline = payload.get('headline', '')
    return detect_news_event(headline)


@app.post('/api/risk/detect')
def risk_detect(payload: dict[str, Any]) -> dict[str, Any]:
    text = payload.get('text', '')
    return detect_risk(text)


@app.post('/api/recommendations/strategy')
def strategy(payload: dict[str, Any]) -> dict[str, Any]:
    return recommend_strategy(
        news_summary=payload.get('news', []),
        competitor_summary=payload.get('competitors', []),
        sentiment_summary=payload.get('sentiment', sentiment_summary()),
        trend_summary=payload.get('trends', []),
        risk_summary=payload.get('risks', []),
        regulatory_summary=payload.get('regulatory', []),
    )


@app.post('/api/reports/weekly')
def reports_weekly() -> dict[str, Any]:
    return weekly_report(dashboard())


@app.post('/api/query')
def query(payload: dict[str, Any]) -> dict[str, Any]:
    question = payload.get('question', '')
    answer = 'This is a sample RAG response based on banking and fintech intelligence documents.'
    sources = [
        {'title': 'RBI Circular', 'score': 0.94},
        {'title': 'Competitor News', 'score': 0.82},
    ]
    return {'question': question, 'answer': answer, 'sources': sources}


@app.post('/api/scrape/playstore')
def scrape_playstore(payload: dict[str, Any]) -> dict[str, Any]:
    """Trigger fetching Play Store reviews for a package and store them in-memory.

    Payload: { "app_id": "com.example.app", "company_name": "Example", "count": 100 }
    """
    app_id = payload.get('app_id')
    company_name = payload.get('company_name', 'Unknown')
    count = int(payload.get('count', 200))
    if not app_id:
        return {'error': 'app_id is required'}

    try:
        fetched = fetch_playstore_reviews(app_id, count=count)
    except Exception as e:
        return {'error': str(e)}

    added = 0
    from datetime import datetime
    for i, r in enumerate(fetched):
        review_id = f'ps-{datetime.utcnow().strftime("%Y%m%d%H%M%S")}-{i}'
        item = {
            'id': review_id,
            'source': 'Google Play',
            'company_name': company_name,
            'rating': r.get('rating'),
            'review_text': r.get('review'),
            'review_date': r.get('date').isoformat() if hasattr(r.get('date'), 'isoformat') else r.get('date'),
        }
        REVIEWS.append(item)
        added += 1

    return {'added': added, 'total_reviews': len(REVIEWS)}


@app.get('/api/kb')
def kb_all() -> dict[str, Any]:
    """Return all registered knowledge sources mapped to agents."""
    return {'data': list_all_resources()}


@app.get('/api/kb/{agent_name}')
def kb_agent(agent_name: str) -> dict[str, Any]:
    return {'data': list_resources_for_agent(agent_name)}
