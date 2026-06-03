from __future__ import annotations

import logging
import os
import smtplib
from email.mime.text import MIMEText
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

# SMTP Configuration (Placeholders)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'localhost')
SMTP_PORT = int(os.getenv('SMTP_PORT', '1025'))
SMTP_USER = os.getenv('SMTP_USER', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')
ALERT_RECIPIENT = os.getenv('ALERT_RECIPIENT', 'executive@bank.com')


class AlertService:
    """Monitors intelligence signals and triggers real-time alerts."""

    @staticmethod
    async def process_signals_and_alert(signals: List[Dict[str, Any]]):
        """Analyzes signals for critical thresholds."""
        for s in signals:
            trigger_reason = None
            
            # Trigger 1: High Risk
            if s.get('source_type') == 'risk' and float(s.get('risk_score', 0)) > 80:
                trigger_reason = f"CRITICAL RISK DETECTED: {s.get('signal_text')}"
                
            # Trigger 2: New RBI Circular
            if s.get('source_type') == 'regulatory' and 'rbi' in s.get('signal_text', '').lower():
                trigger_reason = f"REGULATORY ALERT: New RBI update detected: {s.get('signal_text')}"
                
            # Trigger 3: Competitor Launch
            if s.get('source_type') == 'competitor' and 'launch' in s.get('signal_text', '').lower():
                trigger_reason = f"COMPETITOR ALERT: Product launch detected: {s.get('signal_text')}"

            if trigger_reason:
                await AlertService.send_email_alert(trigger_reason)

    @staticmethod
    async def send_email_alert(content: str):
        """Simulates sending an SMTP email alert."""
        msg = MIMEText(content)
        msg['Subject'] = 'MarketMind AI 2.0 - Critical Market Alert'
        msg['From'] = 'alerts@marketmind.ai'
        msg['To'] = ALERT_RECIPIENT

        logger.info('--- REAL-TIME ALERT TRIGGERED ---')
        logger.info('Content: %s', content)
        
        # SMTP block (optional/simulated)
        try:
            # with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            #     server.login(SMTP_USER, SMTP_PASSWORD)
            #     server.send_message(msg)
            pass
        except Exception as exc:
            logger.warning('Failed to send SMTP alert: %s', exc)
            
    @staticmethod
    def get_recent_alerts() -> List[Dict[str, Any]]:
        """Mock recent alerts for the dashboard widget."""
        return [
            {"id": "1", "title": "RBI KYC Update", "severity": "High", "time": "2 hours ago"},
            {"id": "2", "title": "Competitor A expansion", "severity": "Medium", "time": "5 hours ago"},
            {"id": "3", "title": "Negative Sentiment Spike", "severity": "Critical", "time": "1 day ago"}
        ]
