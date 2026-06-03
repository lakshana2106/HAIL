# MarketMind BankAI — Resource Inventory

This file records the data sources and connectors to integrate into MarketMind BankAI. Use this as the single source of truth for ingestion work.

1. News Sources

- https://www.rbi.org.in
- https://www.sebi.gov.in
- https://www.business-standard.com/finance
- https://www.finextra.com

2. Competitor Data Sources

- https://www.hdfc.bank.in
- https://www.icici.bank.in/
- https://www.axis.bank.in/
- https://sbi.bank.in/

3. FinTech Companies

- https://razorpay.com/
- https://www.phonepe.com/
- https://paytm.com/
- https://cred.club/

4. Customer Sentiment Data (Sentiment Agent)

Google Play Store Reviews (recommended Python connector)

Apps to collect:

- HDFC Bank App
- ICICI App
- Paytm
- PhonePe

Suggested Python package: `google_play_scraper` (pip install google_play_scraper)

Collect these fields per review:

- Review (text)
- Rating (score)
- Date (timestamp)

Notes: App store scraping for iOS (App Store) is optional and can be added later.

5. Regulatory Data (high priority — great for RAG)

RBI Circulars / Notifications

- RBI Notifications Archive: https://www.rbi.org.in/scripts/NotificationUser.aspx?utm_source=chatgpt.com

Collect: PDFs, circular texts, guidelines. Store parsed text + PDF blobs and embeddings in a vector DB (Qdrant/pgvector) for RAG.

SEBI Circulars

- https://www.sebi.gov.in

Collect circulars and regulatory notices similarly to RBI.

6. Documents for RAG

Annual Reports (company investor pages)

- HDFC Annual Report
- ICICI Annual Report
- SBI Annual Report

Industry Reports (pick a small curated set for demos):

- McKinsey Insights: https://www.mckinsey.com/industries/financial-services/our-insights?utm_source=chatgpt.com
- Deloitte Banking Insights: https://www.deloitte.com?utm_source=chatgpt.com
- PwC Financial Services Insights: https://www.pwc.com?utm_source=chatgpt.com

7. Trend Detection Signals (Trend Agent)

- Google Trends: https://trends.google.com?utm_source=chatgpt.com (track: Agentic AI, Digital Lending, Open Banking, UPI, Embedded Finance)
- GitHub Trending: https://github.com/trending?utm_source=chatgpt.com

8. NLP Resources

Sentiment / NLU models:

- Hugging Face models: https://huggingface.co/models?utm_source=chatgpt.com
- Recommended: `distilbert-base`, `finbert` (FinBERT)

9. Knowledge Graphs (optional)

If adding Neo4j later, extract relationships such as `Bank -> offers -> Loan Product`, `Bank -> partners_with -> FinTech`, `FinTech -> uses -> Technology`.

If you want me to implement connectors for any of the above, tell me which one to start with and provide API credentials if needed.
