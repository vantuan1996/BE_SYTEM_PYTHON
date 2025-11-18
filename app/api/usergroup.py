from fastapi import APIRouter, Depends, HTTPException, Request
from datetime import datetime, timedelta
import uuid
from app.service import UserGroupService
import constants
from app.core.deps import get_db
from sqlalchemy.orm import Session
from app.entitys.UserModel import UserResponse,newUser,UserGroupsCus
from typing import Optional
from app.common.response import success, error
router = APIRouter()



@router.get("/getAllGroupUser")
def get_all_user(page : int = 1, intPerPage : int = 8,search: Optional[str] = None,date: Optional[str] = None,  status: Optional[str] = None, db: Session = Depends(get_db)):
    skip  = (page - 1)*intPerPage
    total = UserGroupService.get_all(db=db).count()
    data = UserGroupService.get_all_users(search = search,date = date,status = status, db=db).offset(skip).limit(intPerPage).all() 
    return {"total": total, "page": page, "intPerPage": intPerPage, "data": data}

@router.get("/next-order_usergroup")
def get_next_order(db: Session = Depends(get_db)):
    count = UserGroupService.getMaxOrder(db = db);
    return {"next_order": count + 1}

@router.get("/get_permission_fucs")
def get_permission_fucs( db: Session = Depends(get_db)):
    data = UserGroupService.getPermissionUserGr(usergroupCode = "",db = db);
    return {"data": data}


@router.post("/add-user-group")
def addUsers(data: UserGroupsCus, db: Session = Depends(get_db)):
    existing_user = UserGroupService.get_signle(db = db ,username = data.groupCode );
    if existing_user:  # nếu có rồi thì báo lỗi
        return error("Đã tồn tại",-1)
    check = UserGroupService.insertUserGroup(db=db, obj=data)
    if check:
        return  success("Thêm thành công")
    

@router.get("/get_user_group_by_id/{id}")
def get_user_group_by_id(id: str, db: Session = Depends(get_db)):
    # Lấy user theo id (str)
    obj = UserGroupService.getUserGroupById( id ,db=db)
    if not obj:
        raise HTTPException(status_code=404, detail="User Gr không tồn tại")
    # Trả về data
    return success("Thành công", obj.dict())

@router.put("/update-user-group/{id}")
def updateUsers(data: UserGroupsCus,id : str , db: Session = Depends(get_db)):
    existing_user = UserGroupService.getUserGroupById(id = id,db = db  );
    if not existing_user :
         return error("Bản ghi đã tồn tại")
    updateUser = UserGroupService.updateUserGroup(pk_user_group = id, obj = data, db = db)
    if not updateUser :
            return error("Update không thành công.")
    return success("Thành công")
    