

from fastapi import APIRouter, Depends, HTTPException, Request
from datetime import datetime, timedelta
from jose import JWTError
import uuid,json
from app.service import UserService
from app import crud
from app.common import encryption
import constants
from app.schemas import LoginRequest, LoginResponse, TokenRefreshRequest
from app.entitys.loglogin import LogLogins
from app.core.deps import get_db,get_redis
from sqlalchemy.orm import Session

router = APIRouter()
SESSION_TTL_SECONDS = 3600 * 24 * 7  # Redis lưu 7 ngày
@router.post("/login", response_model=LoginResponse)
def login(data: LoginRequest, request: Request, db: Session = Depends(get_db),  redis_client = Depends(get_redis) ):
    session_id = str(uuid.uuid4())

    # lấy IP client
    x_forwarded_for = request.headers.get("x-forwarded-for")
    ip = x_forwarded_for.split(",")[0].strip() if x_forwarded_for else request.client.host

    # lưu log đăng nhập
    log = LogLogins(
        id=str(uuid.uuid4()),
        accountname=data.usercode,
        lastLogin=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ipLogin=crud.get_local_ip(),
        accountType="Test",
        createBy=data.usercode,
        createOn=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ipOrigin=ip,
        sessionId=session_id,
    )
    crud.insertLogLogin(db=db, obj=log)
    # 🔥 XÓA session cũ → lưu session mới vào DB
    UserService.deleteSessionID(
        usercode=data.usercode,
        session_id=session_id,request= request,
        db=db)
    
      # 🔥 Lưu session vào Redis
    redis_key =  f"session:{data.usercode}"
    redis_client.set(redis_key, session_id, ex=SESSION_TTL_SECONDS)

    # validate user
    user = crud.get_signle(db=db, username=data.usercode)
    if not user or not encryption.verify_password(data.password, user.c_pass_hashed):
        raise HTTPException(status_code=401, detail="Tên đăng nhập hoặc mật khẩu không đúng")

    access_token_expires = timedelta(minutes=constants.ACCESS_TOKEN_EXPIRE_MINUTES)
    # GET roles + permissions
    roles = UserService.get_roles_of_user(db,user.c_back_user_code)
    perms  = UserService.get_permissions_by_roles(db,roles)

    frontend_permissions = {}
    for func_code, actions in perms.items():
        frontend_permissions[func_code] = {
            "view": actions.get("view", False),
            "add": actions.get("add", False),
            "edit": actions.get("update", False),
            "delete": actions.get("delete", False),
        }
     # 🔥 Lưu session vào Redis
    key_permiss = f"permissions:{data.usercode}"
    redis_client.set(key_permiss, json.dumps(frontend_permissions), ex=SESSION_TTL_SECONDS)

    token = crud.create_access_toke(
        data={"sub": data.usercode,
              "session_id": session_id}, expires_delta=access_token_expires
    )
    refresh_token = crud.create_access_toke(
        {"sub": data.usercode},
        timedelta(days=constants.REFRESH_TOKEN_EXPIRE_DAYS),
    )
    
 
    return {
        "token": token,
        "refresh_token": refresh_token,
        "user": {
            "usercode": user.c_back_user_code
              
        }
    }


@router.post("/refresh_acces_token")
def refresh_acces_token(data: TokenRefreshRequest):
    try:
        payload = crud.decode(data.refresh_token)
        username = payload.get("sub")
        if not username:
            raise HTTPException(status_code=401, detail="Invalid refresh token")

        new_access_token = crud.create_access_toke(
            {"sub": username},
            timedelta(minutes=constants.ACCESS_TOKEN_EXPIRE_MINUTES),
        )
        return {"access_token": new_access_token}
    except JWTError:
        raise HTTPException(status_code=401, detail="Refresh token expired")