from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from jose import JWTError
from app.common.jwt_utils import decode_token
from fastapi.responses import JSONResponse

PUBLIC_ROUTES = ["/login", "/refresh_acces_token", "/docs", "/openapi.json","/get_per"]

class CheckTokenMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip public routes
        if request.method == "OPTIONS" or any(request.url.path.startswith(path) for path in PUBLIC_ROUTES):
            return await call_next(request)

        # Lấy token từ header
        auth_header = request.headers.get("authorization")
        if not auth_header or not auth_header.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Missing Authorization")

        token = auth_header[len("Bearer "):].strip()

        try:
            # Decode JWT
            payload = decode_token(token) #fsfsdf
            usercode = payload.get("sub")
            if not usercode:
                raise HTTPException(status_code=401, detail="Invalid token")
            oldSessionid = payload.get("session_id")
            # Lấy Redis client từ app.state
            redis_client = request.app.state.redis

            # 🔥 Kiểm tra session active trong Redis
            redis_key = f"session:{usercode}"
            active_token =  redis_client.get(redis_key)

            if not active_token:
                raise HTTPException(status_code=401, detail="Session expired")

            # So sánh token với token active trong Redis
            active_token_str = active_token.decode() if isinstance(active_token, (bytes, bytearray)) else active_token
            if active_token_str != oldSessionid:
                   return JSONResponse(
                status_code=401,
                content={"detail": "TOKEN_EXPIRED_OR_LOGGED_IN_ANOTHER_DEVICE"},
                headers={"Access-Control-Allow-Origin": "http://localhost:3000"}
            )

            # Gắn payload vào request.state để route có thể dùng
            request.state.user = payload

        except JWTError:
            raise HTTPException(status_code=401, detail="Invalid token")

        return await call_next(request)