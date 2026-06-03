from __future__ import annotations

from datetime import datetime, timezone

NOW = lambda: datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

COMPETITORS = [
    {
        'id': 'cmp-hdfc',
        'company_name': 'HDFC Bank',
        'website': 'https://www.hdfcbank.com',
        'sector': 'Banking',
        'description': 'Large private sector bank with strong retail and lending products.',
    },
    {
        'id': 'cmp-icici',
        'company_name': 'ICICI Bank',
        'website': 'https://www.icicibank.com',
        'sector': 'Banking',
        'description': 'Digital-first bank with strong app experience and loan products.',
    },
    {
        'id': 'cmp-axis',
        'company_name': 'Axis Bank',
        'website': 'https://www.axisbank.com',
        'sector': 'Banking',
        'description': 'Third largest private sector bank with growing digital banking suite.',
    },
    {
        'id': 'cmp-sbi',
        'company_name': 'SBI',
        'website': 'https://sbi.co.in',
        'sector': 'Banking',
        'description': 'Largest public sector bank by assets, serving retail and corporate segments.',
    },
    {
        'id': 'cmp-kotak',
        'company_name': 'Kotak Mahindra Bank',
        'website': 'https://www.kotak.com',
        'sector': 'Banking',
        'description': 'Private bank known for wealth management and digital savings offerings.',
    },
    {
        'id': 'cmp-paytm',
        'company_name': 'Paytm',
        'website': 'https://paytm.com',
        'sector': 'FinTech',
        'description': 'Super-app offering payments, insurance, lending, and wealth products.',
    },
    {
        'id': 'cmp-phonepe',
        'company_name': 'PhonePe',
        'website': 'https://www.phonepe.com',
        'sector': 'FinTech',
        'description': 'Payments and financial services platform expanding into lending and insurance.',
    },
    {
        'id': 'cmp-razorpay',
        'company_name': 'Razorpay',
        'website': 'https://razorpay.com',
        'sector': 'FinTech',
        'description': 'B2B payments infrastructure provider expanding into payroll and capital.',
    },
    {
        'id': 'cmp-cred',
        'company_name': 'CRED',
        'website': 'https://cred.club',
        'sector': 'FinTech',
        'description': 'Credit card rewards and financial services platform targeting premium customers.',
    },
]

NEWS_ITEMS = [
    {
        'id': 'news-1',
        'title': 'PhonePe launches AI-based credit scoring',
        'content': 'PhonePe introduced an AI-based credit scoring model to speed up small-ticket lending decisions.',
        'source': 'FinTech Blog',
        'published_date': NOW(),
        'category': 'Product Launch',
        'sentiment': 'positive',
        'impact_score': 0.92,
    },
    {
        'id': 'news-2',
        'title': 'RBI issues updated digital lending guidance',
        'content': 'The RBI released updated guidance for digital lending and disclosure practices.',
        'source': 'RBI',
        'published_date': NOW(),
        'category': 'Regulation',
        'sentiment': 'neutral',
        'impact_score': 0.97,
    },
    {
        'id': 'news-3',
        'title': 'HDFC Bank partners with an AI document verification startup',
        'content': 'A partnership aims to reduce onboarding time for retail customers.',
        'source': 'Banking News',
        'published_date': NOW(),
        'category': 'Partnership',
        'sentiment': 'positive',
        'impact_score': 0.81,
    },
]

REVIEWS = [
    {
        'id': 'rev-1',
        'source': 'Google Play',
        'company_name': 'PhonePe',
        'rating': 2.5,
        'review_text': 'UPI payments fail frequently and the app feels unreliable.',
        'review_date': NOW(),
    },
    {
        'id': 'rev-2',
        'source': 'App Store',
        'company_name': 'ICICI Bank',
        'rating': 4.2,
        'review_text': 'The app is fast and the loan section is easy to use.',
        'review_date': NOW(),
    },
]

TRENDS = [
    {'id': 'trend-1', 'trend_name': 'Agentic AI', 'trend_score': 0.91, 'growth_rate': 42.0, 'detected_date': '2026-06-02'},
    {'id': 'trend-2', 'trend_name': 'Open Banking', 'trend_score': 0.84, 'growth_rate': 35.0, 'detected_date': '2026-06-02'},
    {'id': 'trend-3', 'trend_name': 'Digital Lending', 'trend_score': 0.88, 'growth_rate': 31.0, 'detected_date': '2026-06-02'},
    {'id': 'trend-4', 'trend_name': 'CBDC', 'trend_score': 0.76, 'growth_rate': 19.0, 'detected_date': '2026-06-02'},
]

RISK_ALERTS = [
    {'id': 'risk-1', 'risk_type': 'Cyber Security', 'severity': 'High', 'description': 'Increase in phishing attacks targeting banking apps.', 'source': 'Threat Feed', 'created_at': NOW()},
    {'id': 'risk-2', 'risk_type': 'Competitor Threat', 'severity': 'Medium', 'description': 'Competitor launched instant loan approval feature.', 'source': 'Competitor News', 'created_at': NOW()},
    {'id': 'risk-3', 'risk_type': 'Compliance', 'severity': 'High', 'description': 'New RBI KYC regulation requires workflow updates.', 'source': 'RBI', 'created_at': NOW()},
]

REGULATORY_UPDATES = [
    {
        'id': 'reg-1',
        'title': 'New RBI KYC Guidelines',
        'authority': 'RBI',
        'publication_date': '2026-06-02',
        'summary': 'Updated KYC workflow and enhanced due-diligence requirements.',
        'impact_level': 'High',
    },
    {
        'id': 'reg-2',
        'title': 'SEBI digital onboarding clarification',
        'authority': 'SEBI',
        'publication_date': '2026-06-01',
        'summary': 'Clarifies document retention and customer consent requirements.',
        'impact_level': 'Medium',
    },
]
