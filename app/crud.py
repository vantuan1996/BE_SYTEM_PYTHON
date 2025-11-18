

from sqlalchemy.orm import Session
# import models
from app.models import User,LogLogin
from app.entitys.loglogin import LogLogins
from datetime import datetime,timedelta
import socket
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt

import constants

def get_signle(db: Session, username: str):
    return db.query(User).filter(User.c_back_user_code == username).first()

def authenticate_user(db: Session, usercode: str, password: str):
    user = db.query(User).filter(User.c_back_user_code == usercode).first()
    if not user:
        return False
    if user.c_password != password:
        return False
    return user


def get_local_ip():
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    return str(local_ip)
def insertLogLogin (db: Session, obj:LogLogins):
    db_logLogin = LogLogin(PK_account_tracking =obj.id,
                            c_account_name= obj.accountname,
                            c_last_login =  datetime.strptime(obj.lastLogin, "%Y-%m-%d %H:%M:%S"),
                            c_ip_login =  obj.ipLogin,
                            c_create_on =  datetime.strptime(obj.createOn, "%Y-%m-%d %H:%M:%S"),
                            c_create_by =   obj.createBy,
                            c_account_type =     obj.accountType,
                            c_system_type =   "Test",
                            c_ip_orinal =  obj.ipOrigin,
                            c_session_id =   obj.sessionId)
    db.add(db_logLogin)
    db.commit()
    db.refresh(db_logLogin)
    return db_logLogin

def create_access_toke (data : dict , expires_delta: timedelta | None = None):
    to_encode  = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=constants.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, constants.SECRET_KEY, algorithm=constants.ALGORITHM)


def decode (refresh_token: str): 
    payload = jwt.decode(refresh_token, constants.SECRET_KEY, constants.ALGORITHM)
    return payload
       
