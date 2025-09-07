
import secrets
from fastapi import Request

def new_token() -> str:
    return secrets.token_urlsafe(32)

def get_client_host(request: Request) -> str:
    return request.headers.get("x-forwarded-for", request.client.host if request.client else "unknown")
