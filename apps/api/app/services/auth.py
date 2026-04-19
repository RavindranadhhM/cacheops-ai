from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import httpx
from fastapi import Header, HTTPException

from app.core.config import get_settings


@dataclass(frozen=True)
class AuthUser:
    email: str
    user_id: str


async def resolve_current_user(
    authorization: Optional[str] = Header(default=None),
    x_user_email: Optional[str] = Header(default=None),
) -> AuthUser:
    settings = get_settings()
    if settings.supabase_url and settings.supabase_anon_key and authorization:
        token = authorization.removeprefix("Bearer ").strip()
        if not token:
            raise HTTPException(status_code=401, detail="Missing bearer token")
        async with httpx.AsyncClient(timeout=8) as client:
            response = await client.get(
                f"{settings.supabase_url}/auth/v1/user",
                headers={
                    "Authorization": f"Bearer {token}",
                    "apikey": settings.supabase_anon_key,
                },
            )
        if response.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid Supabase session")
        payload = response.json()
        return AuthUser(email=payload["email"], user_id=payload["id"])

    if x_user_email:
        return AuthUser(email=x_user_email, user_id=x_user_email)

    return AuthUser(email="demo@cacheops.ai", user_id="demo")

