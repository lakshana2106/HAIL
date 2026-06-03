-- MarketMind BankAI schema

CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) NOT NULL DEFAULT 'analyst',
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS competitors (
    id UUID PRIMARY KEY,
    company_name VARCHAR(160) NOT NULL UNIQUE,
    website TEXT,
    sector VARCHAR(120),
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS competitor_products (
    id UUID PRIMARY KEY,
    competitor_id UUID NOT NULL REFERENCES competitors(id) ON DELETE CASCADE,
    product_name VARCHAR(160) NOT NULL,
    category VARCHAR(120) NOT NULL,
    launch_date DATE,
    interest_rate NUMERIC(8,2),
    features JSONB NOT NULL DEFAULT '{}'::jsonb
);

CREATE TABLE IF NOT EXISTS news_articles (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    source VARCHAR(200) NOT NULL,
    published_date TIMESTAMP NOT NULL,
    category VARCHAR(120) NOT NULL,
    sentiment VARCHAR(50),
    impact_score NUMERIC(4,3) NOT NULL DEFAULT 0.000
);

CREATE TABLE IF NOT EXISTS news_entities (
    id UUID PRIMARY KEY,
    news_id UUID NOT NULL REFERENCES news_articles(id) ON DELETE CASCADE,
    entity_name VARCHAR(160) NOT NULL,
    entity_type VARCHAR(80) NOT NULL
);

CREATE TABLE IF NOT EXISTS customer_reviews (
    id UUID PRIMARY KEY,
    source VARCHAR(120) NOT NULL,
    company_name VARCHAR(160) NOT NULL,
    rating NUMERIC(3,2) NOT NULL,
    review_text TEXT NOT NULL,
    review_date TIMESTAMP NOT NULL
);

CREATE TABLE IF NOT EXISTS review_sentiment (
    id UUID PRIMARY KEY,
    review_id UUID NOT NULL REFERENCES customer_reviews(id) ON DELETE CASCADE,
    sentiment VARCHAR(20) NOT NULL,
    score NUMERIC(4,3) NOT NULL,
    detected_topics JSONB NOT NULL DEFAULT '[]'::jsonb
);

CREATE TABLE IF NOT EXISTS market_trends (
    id UUID PRIMARY KEY,
    trend_name VARCHAR(160) NOT NULL,
    trend_score NUMERIC(6,3) NOT NULL,
    growth_rate NUMERIC(8,2) NOT NULL,
    detected_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS risk_alerts (
    id UUID PRIMARY KEY,
    risk_type VARCHAR(120) NOT NULL,
    severity VARCHAR(40) NOT NULL,
    description TEXT NOT NULL,
    source VARCHAR(120) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS regulatory_updates (
    id UUID PRIMARY KEY,
    title TEXT NOT NULL,
    authority VARCHAR(120) NOT NULL,
    publication_date DATE NOT NULL,
    summary TEXT NOT NULL,
    impact_level VARCHAR(40) NOT NULL
);

CREATE TABLE IF NOT EXISTS compliance_actions (
    id UUID PRIMARY KEY,
    regulation_id UUID NOT NULL REFERENCES regulatory_updates(id) ON DELETE CASCADE,
    recommended_action TEXT NOT NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS agent_logs (
    id UUID PRIMARY KEY,
    agent_name VARCHAR(120) NOT NULL,
    input_data JSONB NOT NULL,
    output_data JSONB NOT NULL,
    execution_time NUMERIC(8,3) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS executive_reports (
    id UUID PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    report_type VARCHAR(80) NOT NULL,
    generated_by VARCHAR(120) NOT NULL,
    report_content TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS swot_reports (
    id UUID PRIMARY KEY,
    company_name VARCHAR(160) NOT NULL,
    strengths JSONB NOT NULL DEFAULT '[]'::jsonb,
    weaknesses JSONB NOT NULL DEFAULT '[]'::jsonb,
    opportunities JSONB NOT NULL DEFAULT '[]'::jsonb,
    threats JSONB NOT NULL DEFAULT '[]'::jsonb,
    generated_at TIMESTAMP NOT NULL DEFAULT NOW()
);
