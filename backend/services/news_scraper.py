from __future__ import annotations

import hashlib
import logging
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
from email.utils import parsedate_to_datetime

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)

# ─── Source registry ──────────────────────────────────────────────────────────

NEWS_SOURCES: List[Dict[str, Any]] = [
    {
        'name': 'RBI Press Releases',
        'rss': 'https://www.rbi.org.in/Scripts/rss.aspx?Id=3',
        'url': 'https://www.rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx',
        'category_hint': 'Regulation',
    },
    {
        'name': 'RBI Notifications',
        'rss': 'https://www.rbi.org.in/Scripts/rss.aspx?Id=2',
        'url': 'https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx',
        'category_hint': 'Regulation',
    },
    {
        'name': 'Economic Times Banking',
        'rss': 'https://economictimes.indiatimes.com/industry/banking/finance/rssfeeds/13358575.cms',
        'url': 'https://economictimes.indiatimes.com/industry/banking/finance/banking',
        'category_hint': 'Banking',
    },
    {
        'name': 'Business Standard Finance',
        'rss': 'https://www.business-standard.com/rss/finance.rss',
        'url': 'https://www.business-standard.com/finance',
        'category_hint': 'Finance',
    },
    {
        'name': 'Finextra',
        'rss': 'https://www.finextra.com/rss/headlines.aspx',
        'url': 'https://www.finextra.com',
        'category_hint': 'FinTech',
    },
    {
        'name': 'FinTech Futures',
        'rss': 'https://www.fintechfutures.com/feed/',
        'url': 'https://www.fintechfutures.com',
        'category_hint': 'FinTech',
    },
    {
        'name': 'Banking Technology',
        'rss': 'https://www.bankingtech.com/feed/',
        'url': 'https://www.bankingtech.com',
        'category_hint': 'Banking Technology',
    },
]

_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; MarketMindBot/1.0; +https://marketmind.ai/bot)',
    'Accept': 'application/rss+xml, application/xml, text/xml, text/html, */*',
}
_TIMEOUT = 12
_MAX_ARTICLES_PER_SOURCE = 20


# ─── Helpers ─────────────────────────────────────────────────────────────────

def _content_hash(title: str, content: str) -> str:
    raw = f'{title.strip().lower()}|{content.strip()[:500].lower()}'
    return hashlib.sha256(raw.encode()).hexdigest()


def _parse_date(raw: Optional[str]) -> Optional[datetime]:
    if not raw:
        return None
    try:
        return parsedate_to_datetime(raw).replace(tzinfo=None)
    except Exception:
        pass
    for fmt in ('%Y-%m-%dT%H:%M:%SZ', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return datetime.strptime(raw, fmt)
        except ValueError:
            continue
    return None


def _fetch(url: str, retries: int = 2) -> Optional[str]:
    for attempt in range(retries + 1):
        try:
            r = requests.get(url, headers=_HEADERS, timeout=_TIMEOUT)
            r.raise_for_status()
            return r.text
        except Exception as exc:
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
            else:
                logger.warning('fetch failed [%s]: %s', url, exc)
    return None


# ─── RSS collector ────────────────────────────────────────────────────────────

def _collect_rss(source: Dict[str, Any]) -> List[Dict[str, Any]]:
    try:
        import feedparser  # type: ignore
    except ImportError:
        logger.warning('feedparser not installed — skipping RSS for %s', source['name'])
        return []

    feed_url: str = source['rss']
    try:
        feed = feedparser.parse(feed_url, request_headers=_HEADERS)
    except Exception as exc:
        logger.warning('feedparser error [%s]: %s', feed_url, exc)
        return []

    articles: List[Dict[str, Any]] = []
    for entry in feed.entries[:_MAX_ARTICLES_PER_SOURCE]:
        title = entry.get('title', '').strip()
        if not title:
            continue
        content = entry.get('summary') or entry.get('content', [{}])[0].get('value', '') or ''
        content = BeautifulSoup(content, 'lxml').get_text(' ', strip=True)
        url = entry.get('link', '')
        pub_date = _parse_date(entry.get('published') or entry.get('updated'))

        articles.append({
            'title': title,
            'source': source['name'],
            'url': url,
            'content': content[:4000],
            'content_hash': _content_hash(title, content),
            'published_date': pub_date,
            'category_hint': source.get('category_hint'),
        })
    return articles


# ─── HTML fallback collector ──────────────────────────────────────────────────

def _collect_html(source: Dict[str, Any]) -> List[Dict[str, Any]]:
    html = _fetch(source['url'])
    if not html:
        return []

    soup = BeautifulSoup(html, 'lxml')
    articles: List[Dict[str, Any]] = []

    # Generic: find <article> or <h2>/<h3> + nearest <a>
    nodes = soup.select('article') or soup.select('.news-item') or soup.select('.story')
    if nodes:
        for node in nodes[:_MAX_ARTICLES_PER_SOURCE]:
            h = node.find(['h1', 'h2', 'h3'])
            if not h:
                continue
            title = h.get_text(strip=True)
            a = node.find('a', href=True)
            link = a['href'] if a else ''
            if link and not link.startswith('http'):
                from urllib.parse import urljoin
                link = urljoin(source['url'], link)
            snippet = node.get_text(' ', strip=True)[:500]
            articles.append({
                'title': title,
                'source': source['name'],
                'url': link,
                'content': snippet,
                'content_hash': _content_hash(title, snippet),
                'published_date': None,
                'category_hint': source.get('category_hint'),
            })
    else:
        for h in soup.find_all(['h2', 'h3'])[:_MAX_ARTICLES_PER_SOURCE]:
            title = h.get_text(strip=True)
            if len(title) < 10:
                continue
            a = h.find('a', href=True) or h.find_next('a', href=True)
            link = ''
            if a and a.get('href'):
                link = a['href']
                if not link.startswith('http'):
                    from urllib.parse import urljoin
                    link = urljoin(source['url'], link)
            articles.append({
                'title': title,
                'source': source['name'],
                'url': link,
                'content': title,
                'content_hash': _content_hash(title, title),
                'published_date': None,
                'category_hint': source.get('category_hint'),
            })

    return articles


# ─── Public API ───────────────────────────────────────────────────────────────

def collect_from_source(source: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Collect articles from one source — RSS first, HTML fallback."""
    articles = _collect_rss(source)
    if not articles:
        logger.info('RSS empty for %s — falling back to HTML', source['name'])
        articles = _collect_html(source)
    logger.info('Collected %d articles from %s', len(articles), source['name'])
    return articles


def collect_all_sources() -> List[Dict[str, Any]]:
    """Collect from all registered sources and deduplicate by URL+hash."""
    seen_urls: set = set()
    seen_hashes: set = set()
    all_articles: List[Dict[str, Any]] = []

    for source in NEWS_SOURCES:
        try:
            items = collect_from_source(source)
        except Exception as exc:
            logger.error('collect_from_source failed [%s]: %s', source['name'], exc)
            continue
        for item in items:
            url = item.get('url', '')
            h = item.get('content_hash', '')
            if (url and url in seen_urls) or (h and h in seen_hashes):
                continue
            if url:
                seen_urls.add(url)
            if h:
                seen_hashes.add(h)
            all_articles.append(item)

    logger.info('Total deduplicated articles collected: %d', len(all_articles))
    return all_articles
