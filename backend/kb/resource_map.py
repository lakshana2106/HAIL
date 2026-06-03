"""Knowledge base resource map for MarketMind BankAI.

This module centralizes the mapping of external resources to agents and
provides a small API-friendly view of the available knowledge sources.

The entries are lightweight (url, type, description, tags). Ingestion
pipelines should use these records to fetch and persist documents.
"""
from __future__ import annotations

from typing import List, Dict


RESOURCE_MAP: Dict[str, List[Dict[str, str]]] = {
    'news_agent': [
        {'url': 'https://www.business-standard.com/finance', 'type': 'news', 'description': 'Business Standard finance section', 'tags': 'news,finance'},
        {'url': 'https://www.finextra.com', 'type': 'news', 'description': 'Finextra fintech and banking news', 'tags': 'news,fintech'},
    ],
    'competitor_agent': [
        {'url': 'https://www.hdfc.bank.in', 'type': 'site', 'description': 'HDFC Bank official site / investor pages', 'tags': 'competitor,investor'},
        {'url': 'https://www.icici.bank.in/', 'type': 'site', 'description': 'ICICI Bank official site', 'tags': 'competitor,investor'},
        {'url': 'https://www.axis.bank.in/', 'type': 'site', 'description': 'Axis Bank official site', 'tags': 'competitor,investor'},
        {'url': 'https://sbi.bank.in/', 'type': 'site', 'description': 'State Bank of India official site', 'tags': 'competitor,investor'},
    ],
    'sentiment_agent': [
        {'url': 'playstore:com.hdfcbank.app', 'type': 'playstore', 'description': 'HDFC Bank app reviews (Google Play)', 'tags': 'reviews,playstore'},
        {'url': 'playstore:com.icici.app', 'type': 'playstore', 'description': 'ICICI Bank app reviews (Google Play)', 'tags': 'reviews,playstore'},
        {'url': 'playstore:net.one97.paytm', 'type': 'playstore', 'description': 'Paytm app reviews (Google Play)', 'tags': 'reviews,playstore'},
        {'url': 'playstore:com.phonepe.app', 'type': 'playstore', 'description': 'PhonePe app reviews (Google Play)', 'tags': 'reviews,playstore'},
    ],
    'regulatory_agent': [
        {'url': 'https://www.rbi.org.in', 'type': 'regulatory', 'description': 'Reserve Bank of India (notifications, circulars, PDFs)', 'tags': 'rbi,regulation,policy'},
        {'url': 'https://www.sebi.gov.in', 'type': 'regulatory', 'description': 'SEBI circulars and notices', 'tags': 'sebi,regulation,policy'},
    ],
    'trend_agent': [
        {'url': 'https://trends.google.com', 'type': 'trend', 'description': 'Google Trends (track keywords)', 'tags': 'trends,signals'},
        {'url': 'https://github.com/trending', 'type': 'trend', 'description': 'GitHub trending projects', 'tags': 'trends,open-source'},
    ],
    'reports_agent': [
        {'url': 'https://www.mckinsey.com/industries/financial-services/our-insights', 'type': 'report', 'description': 'McKinsey banking insights', 'tags': 'reports,industry'},
        {'url': 'https://www.deloitte.com', 'type': 'report', 'description': 'Deloitte banking insights', 'tags': 'reports,industry'},
        {'url': 'https://www.pwc.com', 'type': 'report', 'description': 'PwC financial services insights', 'tags': 'reports,industry'},
    ],
    'nlp_resources': [
        {'url': 'https://huggingface.co/models', 'type': 'nlp', 'description': 'Hugging Face model hub (FinBERT, distilbert)', 'tags': 'nlp,models,finbert'},
    ],
}


def list_resources_for_agent(agent_name: str) -> List[Dict[str, str]]:
    return RESOURCE_MAP.get(agent_name, [])


def list_all_resources() -> Dict[str, List[Dict[str, str]]]:
    return RESOURCE_MAP
