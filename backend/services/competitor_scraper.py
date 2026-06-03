from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# Per-competitor product page targets and CSS selector hints
COMPETITOR_CONFIGS: Dict[str, Dict[str, Any]] = {
    'hdfc bank': {
        'pages': [
            'https://www.hdfcbank.com/personal/borrow/popular-loans/personal-loan',
            'https://www.hdfcbank.com/personal/save/accounts/savings-account',
            'https://www.hdfcbank.com/personal/pay/cards/credit-cards',
        ],
        'product_selectors': ['.product-card', '.loan-product', '.card-product'],
    },
    'icici bank': {
        'pages': [
            'https://www.icicibank.com/personal-banking/loans/personal-loan',
            'https://www.icicibank.com/personal-banking/accounts/savings-account',
            'https://www.icicibank.com/personal-banking/cards/credit-card',
        ],
        'product_selectors': ['.product-item', '.loan-item', '.card-item'],
    },
    'axis bank': {
        'pages': [
            'https://www.axisbank.com/retail/loans/personal-loan',
            'https://www.axisbank.com/retail/accounts/savings-account',
            'https://www.axisbank.com/retail/cards/credit-cards',
        ],
        'product_selectors': ['.product-box', '.product-tile'],
    },
    'sbi': {
        'pages': [
            'https://sbi.co.in/web/personal-banking/loans/personal-loans',
            'https://sbi.co.in/web/personal-banking/accounts/savings-account',
        ],
        'product_selectors': ['.accordion-item', '.product-row'],
    },
    'kotak mahindra bank': {
        'pages': [
            'https://www.kotak.com/en/personal-banking/loans/personal-loan.html',
            'https://www.kotak.com/en/personal-banking/accounts/savings-account.html',
        ],
        'product_selectors': ['.kotak-card', '.product-card'],
    },
    'paytm': {
        'pages': [
            'https://paytm.com/loans',
            'https://paytm.com/insurance',
            'https://paytm.com/payments-bank',
        ],
        'product_selectors': ['.product-card', '.service-card'],
    },
    'phonepe': {
        'pages': [
            'https://www.phonepe.com/en/',
            'https://www.phonepe.com/en/business.html',
        ],
        'product_selectors': ['.product-card', '.feature-card'],
    },
    'razorpay': {
        'pages': [
            'https://razorpay.com/payment-gateway/',
            'https://razorpay.com/payroll/',
            'https://razorpay.com/capital/',
        ],
        'product_selectors': ['.feature-card', '.product-card', '.pricing-card'],
    },
    'cred': {
        'pages': [
            'https://cred.club/',
        ],
        'product_selectors': ['.feature', '.product-card', '.offer-card'],
    },
}

_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; MarketMindBot/1.0; +https://marketmind.ai/bot)',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
}

_RATE_RE = re.compile(r'(\d+(?:\.\d+)?)\s*%\s*(?:p\.?a\.?|per\s+annum)?', re.IGNORECASE)


def fetch_page(url: str, timeout: int = 12) -> Optional[str]:
    try:
        resp = requests.get(url, timeout=timeout, headers=_HEADERS)
        resp.raise_for_status()
        return resp.text
    except Exception as exc:
        logger.warning('fetch_page failed [%s]: %s', url, exc)
        return None


def _extract_rate(text: str) -> Optional[float]:
    m = _RATE_RE.search(text)
    return float(m.group(1)) if m else None


def _parse_html(html: str, selectors: List[str]) -> List[Dict[str, Any]]:
    soup = BeautifulSoup(html, 'lxml')
    products: List[Dict[str, Any]] = []

    # Try configured selectors first
    nodes = []
    for sel in selectors:
        nodes = soup.select(sel)
        if nodes:
            break

    if nodes:
        for node in nodes[:15]:
            title_tag = node.find(['h1', 'h2', 'h3', 'h4', 'strong'])
            title = title_tag.get_text(strip=True) if title_tag else (node.get('aria-label') or node.get('title') or '')
            if not title:
                continue
            features = [li.get_text(strip=True) for li in node.select('li')][:10]
            raw_text = node.get_text(' ', strip=True)
            rate = _extract_rate(raw_text)
            products.append({
                'product_name': title[:512],
                'category': None,
                'features': features or None,
                'pricing_info': {'raw': raw_text[:300]} if raw_text else None,
                'interest_rate': rate,
            })
        return products

    # Fallback: scan h2/h3 headings as product proxies
    for heading in soup.find_all(['h2', 'h3'])[:12]:
        title = heading.get_text(strip=True)
        if len(title) < 4 or len(title) > 200:
            continue
        snippet_parts: List[str] = []
        for sib in heading.find_next_siblings(limit=4):
            t = sib.get_text(' ', strip=True)
            if t:
                snippet_parts.append(t[:200])
        combined = ' '.join(snippet_parts)
        rate = _extract_rate(combined)
        products.append({
            'product_name': title[:512],
            'category': None,
            'features': snippet_parts or None,
            'pricing_info': {'raw': combined[:300]} if combined else None,
            'interest_rate': rate,
        })

    return products


def scrape_competitor_products(company_name: str, website: str) -> List[Dict[str, Any]]:
    """Scrape product pages for a competitor and return structured product dicts."""
    key = company_name.lower().strip()
    config = COMPETITOR_CONFIGS.get(key, {
        'pages': [website],
        'product_selectors': ['.product', '.product-card'],
    })
    selectors: List[str] = config.get('product_selectors', [])
    all_products: Dict[str, Dict[str, Any]] = {}

    for url in config.get('pages', [website]):
        html = fetch_page(url)
        if not html:
            continue
        parsed = _parse_html(html, selectors)
        for p in parsed:
            name = p['product_name']
            if name and name not in all_products:
                all_products[name] = p

    return list(all_products.values())
