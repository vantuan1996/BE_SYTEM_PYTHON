

from app.models import User,ListFucntionGroup,ViewListFucntionGroup,ListFucntion
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.entitys.FunctionGroup import GroupFucCus
from datetime import datetime, timedelta
import uuid
from app.common import encryption


def getMaxOrder(db: Session):
    count = db.query(func.max(ViewListFucntionGroup.c_order)).scalar()
    if count == 0 or count is None:
        return 0
    return count


def insertUser (db: Session, obj:GroupFucCus):
    id = str(uuid.uuid4())
    result  = ListFucntionGroup( fk_funct_group = id,
                c_function_group_code = obj.c_function_group_code,
                c_function_group_name   =  obj.c_function_group_name,
                c_parent_group_code     = obj.c_parent_group_code,
                c_status           = obj.c_status ,
                c_order            = int(obj.c_order)   
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result

def get_all_function_group(search : str, parent_group : str,status : str, db: Session):
   
    query = db.query(ViewListFucntionGroup).filter((ViewListFucntionGroup.isdelete == False) | (ViewListFucntionGroup.isdelete == None)).order_by(ViewListFucntionGroup .c_order.desc())
    if search:
        search_pattern = f"%{search.lower()}%"
        query = query.filter((ViewListFucntionGroup.c_function_group_code.like(search_pattern)) |
                             ViewListFucntionGroup.c_function_group_name.ilike(search_pattern)  
                           
                             )
    if status:
        query = query.filter(ViewListFucntionGroup.c_status == status)
    if parent_group :
        query = query.filter(ViewListFucntionGroup.c_parent_group_code == parent_group )
    return query
def get_signle(db: Session, userGroupCode: str):
    return db.query(ListFucntionGroup).filter(ListFucntionGroup.c_function_group_code == userGroupCode).first()

def getUserByIdCus( id: str,db: Session):
    return  db.query(ListFucntionGroup).filter(ListFucntionGroup.pk_user_group == id).first()

def getFuctGrById( id: str,db: Session):
    obj = db.query(ListFucntionGroup).filter(ListFucntionGroup.fk_funct_group == id).first()
    model  = GroupFucCus( fk_funct_group = obj.fk_funct_group,
                c_function_group_code = obj.c_function_group_code,
                c_function_group_name   =  obj.c_function_group_name,
                c_parent_group_code     = obj.c_parent_group_code,
                c_status           = obj.c_status,
                c_order            = int(obj.c_order)   
    )
    return   model

def updateFuncGroup(grFucId: str, obj: GroupFucCus,db: Session):
    # Tìm user trong DB
    db_funcGr = db.query(ListFucntionGroup).filter(ListFucntionGroup.fk_funct_group == grFucId).first()

    if not db_funcGr:
        return None  # hoặc raise HTTPException(status_code=404, detail="Không tìm thấy user")

    # Cập nhật các field
    db_funcGr.c_function_group_code = obj.c_function_group_code
    db_funcGr.c_function_group_name = obj.c_function_group_name
    db_funcGr.c_parent_group_code = obj.c_parent_group_code
    db_funcGr.c_status = obj.c_status
    db_funcGr.c_order = int(obj.c_order)

    db.commit()
    db.refresh(db_funcGr)
    return db_funcGr


def deleteFuctGr(id: str,db: Session):
    obj = db.query(ListFucntionGroup).filter(ListFucntionGroup.fk_funct_group == id).first()
    if obj :
        obj.isdelete = True
    db.commit()
    db.refresh(obj)
    return obj

def get_all( db: Session):  
    query = db.query(ViewListFucntionGroup).filter((ViewListFucntionGroup.isdelete == False) | (ViewListFucntionGroup.isdelete == None)).order_by(ListFucntionGroup.c_order.desc())
    return query


def get_signle(db: Session, username: str):
    return db.query(ListFucntionGroup).filter(ListFucntionGroup.c_function_group_code == username).first()