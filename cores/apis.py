### Core modules ###
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware


### Type hints ###


### Internal modules ###
from .configs import (
    ALLOWED_HEADERS,
    ALLOWED_METHODS,
    ALLOWED_ORIGINS,
    AUTH_PUBLIC_URL,
    FRONTEND_URL,
    SESSION_OAUTH_COOKIE,
    SESSION_SECRET
)
from ..utils.keys import (
    private_key,
    public_key
)
from ..routers.apis.auth import auth_v1_router
from ..routers.apis.roles import roles_v1_router
from ..routers.apis.users import users_v1_router
from ..routers.regulars.health import health_router
from ..routers.regulars.jwks import jwks_router


# =====================Debugging========================
# Uncomment the following lines to enable debugging:
#
# import debugpy
# print("Waiting for debugger attach...")
# debugpy.listen(("0.0.0.0", 5678))
# debugpy.wait_for_client()
# print("Debugger attached!")
# =======================================================


# TODO: Need some more research on this usage rather than the deprecation
# event: 'startup' & 'shutdown'
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Equivalent to 'startup' event

    # Fail fast (instead of at first login) when the RS256 session key-pair is
    # missing or unreadable
    private_key()
    public_key()

    # NOTE:
    # We keep this for now as I do plan to add some logging/health checks here
    # somewhere in the future (possibly?).
    yield

    # Equivalent to 'shutdown' event


app: FastAPI = FastAPI(
    lifespan=lifespan,
    title="CoSMIC Auth API"
)


# NOTE: enable CORS on application level (only on dev)
app.add_middleware(
    middleware_class=CORSMiddleware,
    allow_credentials=True,
    allow_origins=list(ALLOWED_ORIGINS),
    allow_methods=list(ALLOWED_METHODS),
    allow_headers=list(ALLOWED_HEADERS),
    max_age=600
)


# Authlib's web client keeps the temporary OAuth state/nonce in the session.
app.add_middleware(
    middleware_class=SessionMiddleware,
    secret_key=str(SESSION_SECRET),
    session_cookie=str(SESSION_OAUTH_COOKIE),
    same_site="lax",
    https_only=str(AUTH_PUBLIC_URL).startswith("https://")
)


# Normal endpoints
app.include_router(router=health_router)
app.include_router(router=jwks_router)


# API endpoints (V1)
app.include_router(router=auth_v1_router)
app.include_router(router=users_v1_router)
app.include_router(router=roles_v1_router)