from fastapi import APIRouter, Depends, HTTPException, Request
from datetime import datetime, timedelta
import uuid
from app.service import UserService
import constants
from app.core.deps import get_db,get_redis
from sqlalchemy.orm import Session
from app.entitys.UserModel import UserResponse,newUser,UserId
from typing import Optional
from app.common.response import success, error
from app.common.encryption import require_policy
from app.common.encryption import decode_token
router = APIRouter()



@router.get("/next-order_user")
def get_next_order(db: Session = Depends(get_db)):
    count = UserService.getMaxOrder(db = db);
    return {"next_order": count + 1}

@router.post("/add-user", response_model=UserResponse)
def addUsers(data: newUser, db: Session = Depends(get_db)):
    existing_user = UserService.get_signle(db = db ,username = data.usercode );
    if existing_user:  # nếu có rồi thì báo lỗi
        return error("Tài khoản đã tồn tại",-1)
    check = UserService.insertUser(db=db, obj=data)
    if check:
        return  success()

@router.get("/get_user_by_id/{id}")
def get_user_by_id(id: str, db: Session = Depends(get_db)):
    # Lấy user theo id (str)
    obj = UserService.getUserById( id ,db=db)
    if not obj:
        raise HTTPException(status_code=404, detail="User không tồn tại")
    # Trả về data
    return success("Thành công", obj.dict())

@router.put("/update-user/{id}", response_model=UserResponse)
def updateUsers(data: newUser,id : str , db: Session = Depends(get_db),_: bool = Depends(require_policy("USER_BACK", "eidt"))):
    existing_user = UserService.getUserById(id = id,db = db  );
    if not existing_user :
         return error("Tài khoản đã tồn tại")
    updateUser = UserService.updateUser(user_id = id, obj = data, db = db)
    if not updateUser :
            return error("Update không thành công.")
    return success("Thành công")
    

@router.get("/getallUser")
def get_all_user(page : int = 1, intPerPage : int = 8,search: Optional[str] = None,role: Optional[str] = None,  status: Optional[str] = None, db: Session = Depends(get_db),
                 _: bool = Depends(require_policy("USER_BACK", "view"))):
    skip  = (page - 1)*intPerPage
    total = UserService.get_all(db=db).count()
    data = UserService.get_all_users(search = search,role = role,status = status, db=db).offset(skip).limit(intPerPage).all() 
    return {"total": total, "page": page, "intPerPage": intPerPage, "data": data}


@router.delete("/deleteUser/{id}")
def delete_user(id : str, db: Session = Depends(get_db)):
    obj = UserService.getUserByIdCus(id = id , db = db)
    if not obj:
           return  error("Không tồn tại tài khoản.") 
    update = UserService.deleteUser(obj = obj , db = db)
    return  success("Tài khoản đã bị xóa thành công.")


@router.get("/get_all_roles")
def get_all_roles(db: Session = Depends(get_db)):
    data = UserService.getAllRoles(db = db);
    return {"data": data}

@router.get("/get_per/{token}")
def get_permission(token :str , db: Session = Depends(get_db),redis_client = Depends(get_redis) ):
    data = UserService.getPertmission(token = token ,db = db,redis_client=redis_client);
    return {"data": data}

 