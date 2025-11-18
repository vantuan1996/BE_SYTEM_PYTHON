from pydantic import BaseModel
from typing import List, Optional,Dict
class UserBase(BaseModel):
    name: str
    email: str
    position: str

class UserBaseCreate(UserBase):
    pass

class User(UserBase):
    id: str

    class Config:
        orm_mode = True
class PermissionItem(BaseModel):
    view: bool
    add: bool
    edit: bool
    delete: bool

class UserResponse(BaseModel):
    usercode: str
    # roles: Optional[list[str]]
    # permissions: Dict[str, PermissionItem]   # ✅ dictionary

class LoginRequest(BaseModel):
    usercode: str
    password: str
# class Permission(BaseModel):
#     usercode: str
#     roles: Optional[list[str]]
#     permissions :Optional[list[str]]
class LoginResponse(BaseModel):
    token: str
    refresh_token : str;
    user : UserResponse



# class LogLogins(BaseModel):
#     id: str
#     accountname: str
#     lastLogin: str
#     ipLogin: str
#     createOn: str
#     createBy: str
#     accountType: str
#     ipOrigin: str
#     sessionId: str

class TokenRefreshRequest(BaseModel):
    refresh_token: str