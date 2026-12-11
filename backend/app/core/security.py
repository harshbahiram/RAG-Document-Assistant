from functools import lru_cache
from uuid import UUID

import jwt
from jwt import PyJWKClient

from fastapi import Depends, HTTPException, status
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from app.core.config import (
    NEON_JWKS_URL,
    NEON_JWT_ISSUER,
    NEON_JWT_AUDIENCE,
)


bearer_scheme = HTTPBearer(auto_error=False)


@lru_cache(maxsize=1)
def get_jwks_client():
    return PyJWKClient(
        NEON_JWKS_URL,
        cache_keys=True,
        lifespan=3600,
        timeout=10,
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
) -> UUID:

    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise unauthorized

    token = credentials.credentials

    try:
        signing_key = get_jwks_client().get_signing_key_from_jwt(token)

        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["EdDSA"],
            audience=NEON_JWT_AUDIENCE,
            issuer=NEON_JWT_ISSUER,
            options={
                "require": ["exp", "sub", "iss", "aud"],
            },
            leeway=30,
        )

        return UUID(payload["sub"])

    except (jwt.PyJWTError, ValueError, KeyError, TypeError):
        raise unauthorized