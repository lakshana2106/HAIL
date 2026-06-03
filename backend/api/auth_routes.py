from __future__ import annotations

import os
from typing import Any, Dict

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from backend.db.database import get_db
from backend.auth.jwt_service import create_access_token
from backend.auth.google_auth_service import verify_google_id_token
from backend.models.user import User
from backend.auth.auth_dependencies import JWT_COOKIE_NAME


router = APIRouter(tags=['auth'])


class GoogleAuthRequest(BaseModel):
    id_token: str


@router.post('/auth/google')
async def auth_google(payload: GoogleAuthRequest, db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    verified = await verify_google_id_token(payload.id_token)

    # Find or create user by google_id
    stmt = select(User).where(User.google_id == verified.google_id)
    res = await db.execute(stmt)
    user = res.scalars().first()

    if not user:
        # If email exists but google_id missing, link it.
        stmt_email = select(User).where(User.email == verified.email)
        res_email = await db.execute(stmt_email)
        user = res_email.scalars().first()

    if not user:
        # Create new user.
        user = User(
            email=verified.email,
            name=verified.full_name or verified.email.split('@')[0],
            full_name=verified.full_name or verified.full_name,
            google_id=verified.google_id,
            password_hash='__google__',
            role='analyst',
            is_active=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    else:
        # Update/link.
        user.google_id = verified.google_id
        if verified.full_name:
            user.full_name = verified.full_name
            user.name = verified.full_name
        # Default role if missing.
        if not getattr(user, 'role', None):
            user.role = 'analyst'

        await db.commit()
        await db.refresh(user)

    token = create_access_token(user_id=str(user.id), email=user.email, role=user.role)

    return {
        'access_token': token,
        'token_type': 'bearer',
        'user': {
            'id': str(user.id),
            'email': user.email,
            'full_name': getattr(user, 'full_name', None),
            'role': user.role,
        },
    }


@router.post('/auth/logout')
async def auth_logout(resp: Response) -> Dict[str, str]:
    resp.delete_cookie(JWT_COOKIE_NAME)
    return {'status': 'logged_out'}


from backend.auth.auth_dependencies import get_current_user


@router.get('/auth/me')
async def auth_me(user: User = Depends(get_current_user)):
    return {
        'user': {
            'id': str(user.id),
            'email': user.email,
            'full_name': getattr(user, 'full_name', None),
            'role': user.role,
        }
    }



