
import jwt
from fastapi import HTTPException, Request
from .repo import User

_jwks = {}


def current_user(request: Request) -> User:
    cfg = request.app.state.cfg

    # Temporary authentication for local development only
    if cfg.local_auth_enabled:
        return User("local-dev-user", "local-dev-token")

    h = request.headers.get("authorization", "")

    if not h.lower().startswith("bearer "):
        raise HTTPException(401, "Missing bearer token")

    tok = h[7:]

    try:
        alg = jwt.get_unverified_header(tok).get("alg")

        if alg == "HS256":
            key = cfg.supabase_jwt_secret
        elif alg in ("ES256", "RS256"):
            c = _jwks.setdefault(
                cfg.supabase_url,
                jwt.PyJWKClient(
                    cfg.supabase_url.rstrip("/") +
                    "/auth/v1/.well-known/jwks.json"
                )
            )
            key = c.get_signing_key_from_jwt(tok).key
        else:
            raise HTTPException(401, "Unsupported token algorithm")

        return User(
            jwt.decode(
                tok, key, algorithms=[alg], audience="authenticated"
            )["sub"],
            tok
        )

    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
