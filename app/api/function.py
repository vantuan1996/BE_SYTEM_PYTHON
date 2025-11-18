from fastapi import APIRouter, Depends, HTTPException, Request
from datetime import datetime, timedelta
import uuid
from app.service import FunctionService
import constants
from app.core.deps import get_db
from sqlalchemy.orm import Session
from app.entitys.FunctionGroup import GroupFucCus,ListFunctionCus
from typing import Optional
from app.common.response import success, error
router = APIRouter()



@router.get("/getAllFuction")
def get_all_fuc_gr(page : int = 1, intPerPage : int = 8,search: Optional[str] = None,functiongroup: Optional[str] = None,  status: Optional[str] = None, db: Session = Depends(get_db)):
    skip  = (page - 1)*intPerPage
    total = FunctionService.get_all(db=db).count()
    rows  = FunctionService.get_all_function(search = search,parent_group = functiongroup,status = status, db=db).offset(skip).limit(intPerPage).all() 
    data = [row._asdict() for row in rows]  
    return {"total": total, "page": page, "intPerPage": intPerPage, "data": data}


@router.post("/add-function")
def addFunct(data: ListFunctionCus, db: Session = Depends(get_db)):
    existing_user = FunctionService.get_signle(db = db ,fucCode = data.c_function_code );
    if existing_user:  # nếu có rồi thì báo lỗi
        return error("Tài khoản đã tồn tại",-1)
    check = FunctionService.insertFunc(db=db, obj=data)
    if check:
        return  success()
    
@router.get("/next-order_fuction")
def get_next_order(db: Session = Depends(get_db)):

    mf = FunctionService.getAllMenuByUserCode(userCode = str , db = db)
    count = FunctionService.getMaxOrder(db = db);
    return {"next_order": count + 1}

@router.get("/get_menu_by_user_code/{userCode}")
def get_menu_by_user_code(userCode : Optional[str] = None ,db: Session = Depends(get_db)):
    listMenu = FunctionService.getAllMenuByUserCode(userCode = userCode , db = db)
    return {"data": listMenu}


@router.delete("/deleteFuction/{id}")
def delete_function(id : str, db: Session = Depends(get_db)):
    obj = FunctionService.getFunctionByIdCus(id = id , db = db)
    if not obj:
           return  error("Không tồn tại.") 
    update = FunctionService.deleteFunction(id = id , db = db)
    return  success("Xóa thành công.")




@router.get("/get_fuc_by_id/{id}")
def get_fun_by_id(id: str, db: Session = Depends(get_db)):
    # Lấy user theo id (str)
    obj = FunctionService.getFuctById( id ,db=db)
    if not obj:
        return error("Không tồn tại")
    # Trả về data
    return success("Thành công", obj.dict())


@router.get("/get_fuc_by_id/{id}")
def get_fun_by_id(userCode: str, db: Session = Depends(get_db)):
    # Lấy user theo id (str)
    obj = FunctionService.getAllMenuByUserCode( userCode  = userCode,db=db)
    if not obj:
        return error("Không tồn tại")
    # Trả về data
    return success("Thành công", obj.dict())
