from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

import jwt


JWT_SECRET = os.getenv('JWT_SECRET', 'dev-insecure-secret-change-me')
JWT_ALGORITHM = os.getenv('JWT_ALGORITHM', 'HS256')
JWT_EXPIRE_MINUTES = int(os.getenv('JWT_EXPIRE_MINUTES', '60'))


@dataclass(frozen=True)
class JwtPayload:
    sub: str  # user id
    email: str
    role: str
    exp: int


def create_access_token(*, user_id: str, email: str, role: str, expires_in_minutes: Optional[int] = None) -> str:
    exp_minutes = expires_in_minutes if expires_in_minutes is not None else JWT_EXPIRE_MINUTES
    now = int(time.time())
    exp = now + exp_minutes * 60

    payload: Dict[str, Any] = {
        'sub': str(user_id),
        'email': email,
        'role': role,
        'iat': now,
        'exp': exp,
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> JwtPayload:
    decoded = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    return JwtPayload(sub=decoded['sub'], email=decoded['email'], role=decoded['role'], exp=decoded['exp'])

