
from passlib.context import CryptContext
from fastapi import  Depends,Request
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi import Depends, HTTPException
from jose import jwt, JWTError
import constants
from sqlalchemy.orm import Session
from typing import Dict, Any
from app.core.deps import get_db,get_redis
from app.common.jwt_utils import decode_token
from functools import wraps



pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def verify_password(plain_password, hashed_password):
        return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str):
    password = str(password).strip()
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password quá dài (tối đa 72 bytes).")
    mm = pwd_context.hash("1")
    mm = pwd_context.hash(password)
    return pwd_context.hash(password)

#check quyen doi vs api ngan chan viec goi ngoai k qua giao dien
def require_policy(function_code: str, action: str):
    """
    Sử dụng như dependency trong route FastAPI:
    @app.get("/example")
    async def example(dep=Depends(require_policy("CUS_ORGANIZATION", "view"))):
        return {"ok": True}
    """

    async def dependency(request: Request, db: Session = Depends(get_db),redis_client=Depends(get_redis)):
        from app.service.UserService import getPertmission  # import tại chỗ, tránh circular
        auth_header = request.headers.get("Authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing token")

        token = auth_header.split(" ")[1]
        try:
            payload = decode_token(token)
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid token")

        usercode = payload.get("sub")
        if not usercode:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        # Lấy quyền user từ Redis hoặc DB
        user_permissions = getPertmission(token=token, db=db, redis_client=redis_client)

        if not user_permissions.get(function_code, {}).get(action):
            raise HTTPException(status_code=403, detail="Permission denied")

        return True

    return dependency
