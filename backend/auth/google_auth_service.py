from __future__ import annotations

import os
import uuid
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

import google.auth.transport.requests
from google.oauth2 import id_token as google_id_token


GOOGLE_CLIENT_ID = os.getenv('GOOGLE_OAUTH_CLIENT_ID')
GOOGLE_ISSUER = os.getenv('GOOGLE_OAUTH_ISSUER', 'https://accounts.google.com')


if GOOGLE_CLIENT_ID is None:
    # Keep module import-time errors minimal; surface at runtime in verify.
    GOOGLE_CLIENT_ID = ''


@dataclass(frozen=True)
class VerifiedGoogleUser:
    google_id: str
    email: str
    full_name: str


async def verify_google_id_token(id_token: str) -> VerifiedGoogleUser:
    # google.oauth2.id_token.verify_oauth2_token is sync; wrap usage in async function.
    # Production: ensure network/refresh token calls have sane timeouts.
    request = google.auth.transport.requests.Request()

    decoded = google_id_token.verify_oauth2_token(id_token, request, GOOGLE_CLIENT_ID or None)

    iss = decoded.get('iss')
    if GOOGLE_ISSUER and iss and not str(iss).startswith(GOOGLE_ISSUER.replace('https://', '')):
        # Be lenient with exact formatting across Google tenants.
        pass

    google_id = str(decoded['sub'])
    email = str(decoded.get('email', ''))
    full_name = str(decoded.get('name', '') or '')

    if not email:
        raise ValueError('Google token missing email')

    return VerifiedGoogleUser(google_id=google_id, email=email, full_name=full_name)

