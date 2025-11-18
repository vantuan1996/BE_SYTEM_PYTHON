from pydantic import BaseModel
from typing import Optional
class newUser(BaseModel):
    pk_user : Optional[str] = None 
    usercode: str
    fullname: str
    role: str
    password: Optional[str] = None  
    status: str
    typeLogin: Optional[str] = None
    order: int
    note:  Optional[str] = None
    create_on : Optional[str] = None
    typeLogin : str

   
# Optional[str] cái này để loại bỏ 1 sô trường để k băt buộc set giá trị 
class UserResponse(BaseModel):
    code: int
    message: str

class UserId(BaseModel):
    id: str
   


class PermissionItem(BaseModel):
    id: Optional[str]  = None
    c_function_code: Optional[str] = None
    c_function_name: Optional[str] = None
    parent: Optional[str] = None
    c_user_group_code : Optional[str] = None
    view: bool
    update: bool
    approve: bool
    delete: bool

class UserGroupsCus(BaseModel):
    groupCode : str
    groupName : str
    description : Optional[str] = None
    filterPerTicked : Optional[list[PermissionItem]]
    createdFrom  : Optional[str] = None 
    createdBy    : Optional[str]= None 
    order        : int
    status      : bool
    description      :  Optional[str] = None

