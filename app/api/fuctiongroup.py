from fastapi import APIRouter, Depends, HTTPException, Request
from datetime import datetime, timedelta
import uuid
from app.service import FucGroupService
import constants
from app.core.deps import get_db
from sqlalchemy.orm import Session
from app.entitys.FunctionGroup import GroupFucCus
from typing import Optional
from app.common.response import success, error
router = APIRouter()



@router.get("/getAllGroupFuction")
def get_all_user(page : int = 1, intPerPage : int = 8,search: Optional[str] = None,functiongroup: Optional[str] = None,  status: Optional[str] = None, db: Session = Depends(get_db)):
    skip  = (page - 1)*intPerPage
    total = FucGroupService.get_all(db=db).count()
    data = FucGroupService.get_all_function_group(search = search,parent_group = functiongroup,status = status, db=db).offset(skip).limit(intPerPage).all() 
    return {"total": total, "page": page, "intPerPage": intPerPage, "data": data}

@router.get("/next-order_fuctiongroup")
def get_next_order(db: Session = Depends(get_db)):
    count = FucGroupService.getMaxOrder(db = db);
    return {"next_order": count + 1}

@router.post("/add-function-group")
def addUsers(data: GroupFucCus, db: Session = Depends(get_db)):
    existing_user = FucGroupService.get_signle(db = db ,username = data.c_function_group_code );
    if existing_user:  # nếu có rồi thì báo lỗi
        return error("Tài khoản đã tồn tại",-1)
    check = FucGroupService.insertUser(db=db, obj=data)
    if check:
        return  success()
    

@router.get("/get_fuc_gr_by_id/{id}")
def get_fun_gr_by_id(id: str, db: Session = Depends(get_db)):
    # Lấy user theo id (str)
    obj = FucGroupService.getFuctGrById( id ,db=db)
    if not obj:
        return error("User không tồn tại")
    # Trả về data
    return success("Thành công", obj.dict())

@router.put("/update-func-group/{id}")
def updateFucGr(data: GroupFucCus,id : str , db: Session = Depends(get_db)):
    existing_user = FucGroupService.getFuctGrById(id = id,db = db  );
    if not existing_user :
         return error("Nhóm cn đã tồn tại")
    updateUser = FucGroupService.updateFuncGroup(grFucId = id, obj = data, db = db)
    if not updateUser :
            return error("Update không thành công.")
    return success("Thành công")


@router.delete("/deleteFuctGr/{id}")
def delete_user(id : str, db: Session = Depends(get_db)):
    obj = FucGroupService.getFuctGrById(id = id , db = db)
    if not obj:
           return  error("Không tồn tại bản ghi.") 
    update = FucGroupService.deleteFuctGr(id = id , db = db)
    return  success("Bản ghi  đã bị xóa thành công.")

