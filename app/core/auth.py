import os
from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import create_client, Client

SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_KEY", "")
# Token fijo SOLO para desarrollo local: hay que habilitarlo a propósito con ALLOW_MOCK_AUTH=true
ALLOW_MOCK_AUTH = os.getenv("ALLOW_MOCK_AUTH", "false").lower() == "true"
MOCK_TOKEN = "mock-jwt-token-123"

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY) if (SUPABASE_URL and SUPABASE_KEY) else None
security_scheme = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security_scheme)):
    token = credentials.credentials
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Access token required")
    
    # En desarrollo local sin Supabase se puede usar un token fijo, solo si se habilitó explícitamente
    if ALLOW_MOCK_AUTH and token == MOCK_TOKEN:
        return {"id": "usr_123", "email": "admin@squatgym.com"}

    if not supabase:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Supabase client not configured")

    try:
        user_response = supabase.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    if not user_response or not user_response.user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return user_response.user