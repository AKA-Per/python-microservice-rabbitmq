import os
import jwt
from fastapi import HTTPException
import fastapi as _fastapi
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

oauth2_schema = HTTPBearer()

JWT_SECRET = os.getenv("JWT_SECRET")

async def jwt_validation(credentials: HTTPAuthorizationCredentials = _fastapi.Depends(oauth2_schema)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except Exception as e:
        print(e)
        raise HTTPException(status_code=401, detail="Invalid JWT Token")

