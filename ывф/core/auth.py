import secrets
import string
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from config.settings import ADMIN_PASSWORD

security = HTTPBearer()

class LoginRequest(BaseModel):
    password: str

async def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Dependency to verify the bearer token (which is just the password for simplicity)."""
    if credentials.credentials != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return True
