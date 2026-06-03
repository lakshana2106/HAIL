from __future__ import annotations

import os
from typing import Any

from fastapi import Cookie, Depends, HTTPException, Request

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.database import get_db
from backend.auth.jwt_service import decode_access_token
from backend.models.user import User


JWT_COOKIE_NAME = os.getenv('JWT_COOKIE_NAME', 'mm_auth')


async def get_current_user(
    db: AsyncSession = Depends(get_db),
    token: str | None = Cookie(default=None, alias=JWT_COOKIE_NAME),
):
    if not token:
        raise HTTPException(status_code=401, detail='Not authenticated')

    try:
        payload = decode_access_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail='Invalid token')

    stmt = select(User).where(User.id == payload.sub)
    res = await db.execute(stmt)
    user = res.scalars().first()
    if not user or not getattr(user, 'is_active', True):
        raise HTTPException(status_code=401, detail='User inactive or not found')

    return user


def require_roles(*roles: str):
    async def _dep(user = Depends(get_current_user)):
        user_role = (getattr(user, 'role', '') or '').lower()
        norm = {r.lower() for r in roles}
        if user_role not in norm:
            raise HTTPException(status_code=403, detail='Insufficient role')
        return user

    return _dep

