# DATABASE_COMPATIBILITY_REPORT.md

## Overview
This report documents the database compatibility audit for MarketMind AI 2.0, focusing on cross-dialect support for PostgreSQL and SQLite.

## Migration Audit Results

### blocker: PostgreSQL-specific Type Casts
- **File:** `0008_executive_report_intelligence.py` (Fixed previously)
- **File:** `0009_workflow_runs.py`
- **Issue:** Uses `::jsonb` cast in `server_default`, which fails in SQLite.
- **Action:** Remove PostgreSQL casts from all migration files.

### blocker: Dialect-Specific UUID Imports
- **File:** `0004_news_intelligence.py`
- **File:** `0007_risk_intelligence_tables.py`
- **Issue:** Imports `UUID` from `sqlalchemy.dialects.postgresql`.
- **Action:** Replace with generic `sa.String(36)`.

### concern: UUID Type Support
- **File:** `0001_initial.py`
- **Issue:** Uses `sa.UUID()`. While standard in SQLAlchemy 2.0, it can lead to inconsistent behavior on SQLite if binary representation is attempted.
- **Action:** Standardize on `sa.String(36)` for primary keys across all migrations to ensure hackathon demo stability.

### concern: Boolean Default Values
- **File:** `0010_auth_google_jwt.py`
- **Issue:** Uses `sa.text('true')`.
- **Action:** Standardize to `sa.text('1')` or boolean literals for better SQLite compatibility.

## Final Decision
Standardize on generic types (`String` for UUIDs, `JSON` for JSONB) and remove all PostgreSQL-specific syntax from the migration path.
