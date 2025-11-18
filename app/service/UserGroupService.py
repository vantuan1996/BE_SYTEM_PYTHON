

from app.models import User,ListUserGroup,ListFucntionGroup,ListFucntion,UserGroupRight
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.entitys.UserModel import UserResponse,newUser,PermissionItem,UserGroupsCus
from datetime import datetime, timedelta
import uuid
from app.common import encryption
from dateutil import parser


def getMaxOrder(db: Session):
    count = db.query(func.max(ListUserGroup.c_order)).scalar()
    if count == 0 or count is None:
        return 0
    return count


def insertUserGroup(db: Session, obj: UserGroupsCus):
    try:
        id = str(uuid.uuid4())
        # dtime = parser.parser(obj.cr)
        result = ListUserGroup(
            pk_user_group=id,
            c_user_group_code=obj.groupCode,
            c_user_group_name=obj.groupName,
            c_order=obj.order,
            c_create_time = parser.parse(obj.createdFrom),
            c_create_code=obj.createdBy,
            c_status=obj.status
        )

        db.add(result)

        for item in obj.filterPerTicked or []:
            userGroupRight = UserGroupRight(
                id =  str(uuid.uuid4()),
                c_user_group_code=obj.groupCode,
                c_function_code=item.c_function_code,
                c_right_view=item.view,
                c_right_update=item.update,
                c_right_approve=item.approve,
                c_right_delete=item.delete,
                c_create_time=datetime.now()
             
            )
            db.add(userGroupRight)

        db.commit()
        db.refresh(result)
        return result

    except Exception as e:
        db.rollback()
        raise e

def get_all_users(search : str, date : str,status : str, db: Session):
   
    query = db.query(ListUserGroup).filter((ListUserGroup.isdelete == False) | (ListUserGroup.isdelete == None)).order_by(ListUserGroup.c_order.desc())
    if search:
        search_pattern = f"%{search.lower()}%"
        query = query.filter((ListUserGroup.c_user_group_code.like(search_pattern)) |
                             ListUserGroup.c_user_group_name.ilike(search_pattern)  |
                             ListUserGroup.c_create_code.ilike(search_pattern)
                             )
    if status:
        query = query.filter(ListUserGroup.c_status == status)
    if date :
        query = query.filter(ListUserGroup.c_create_time == datetime.strptime(date, "%Y-%m-%d"))
    return query
def get_signle(db: Session, userGroupCode: str):
    return db.query(ListUserGroup).filter(ListUserGroup.c_user_group_code == userGroupCode).first()

def getUserByIdCus( id: str,db: Session):
    return  db.query(ListUserGroup).filter(ListUserGroup.pk_user_group == id).first()

def getUserGroupById( id: str,db: Session):
    obj = db.query(ListUserGroup).filter(ListUserGroup.pk_user_group == id).first()
    model = UserGroupsCus(groupCode = obj.c_user_group_code,
                    groupName = obj.c_user_group_name,
                    filterPerTicked  = getPermissionUserGr(obj.c_user_group_code,db),
                    description =  obj.c_note,
                    status= obj.c_status,
                    createdFrom = obj.c_create_time.strftime("%Y-%m-%d %H:%M:%S") , 
                    createdBy  =  obj.c_create_code,
                    order = obj.c_order)
    return model

def updateUserGroup(pk_user_group: str, obj: UserGroupsCus,db: Session):
    # Tìm user trong DB
    db_user_group = db.query(ListUserGroup).filter(ListUserGroup.pk_user_group == pk_user_group).first()

    if not db_user_group:
        return None  # hoặc raise HTTPException(status_code=404, detail="Không tìm thấy user")

    # Cập nhật các field
    db_user_group.c_user_group_codec_back_user_code = obj.groupCode
    db_user_group.c_user_group_name = obj.groupName
    db_user_group.c_note = obj.description
    db_user_group.c_status = obj.status
    db_user_group.c_order = int(obj.order)
    db_user_group.c_create_time =datetime.now()
     
    qry = db.query(UserGroupRight).filter(UserGroupRight.c_user_group_code == obj.groupCode).all()

    for item in qry:
     db.delete(item)
    db.commit()
    for item1 in obj.filterPerTicked or []:
            userGroupRight = UserGroupRight(
                id =  str(uuid.uuid4()),
                c_user_group_code=obj.groupCode,
                c_function_code=item1.c_function_code,
                c_right_view=item1.view,
                c_right_update=item1.update,
                c_right_approve=item1.approve,
                c_right_delete=item1.delete,
                c_create_time=datetime.now()
             
            )
            db.add(userGroupRight)
    db.commit()


    db.refresh(db_user_group)
    return db_user_group


# def deleteUser(obj: User,db: Session):
#     obj.isdelete = True
#     db.commit()
#     db.refresh(obj)
#     return obj

def get_all( db: Session):  
    query1 = db.query(ListUserGroup).order_by(ListUserGroup.c_order.desc())
    m = query1.filter((ListUserGroup.isdelete == 0) ).count()
    query = db.query(ListUserGroup).filter((ListUserGroup.isdelete == False) | (ListUserGroup.isdelete == None)).order_by(ListUserGroup.c_order.desc())
    return query


def get_signle(db: Session, username: str):
    return db.query(ListUserGroup).filter(ListUserGroup.c_user_group_code == username).first()

def getPermissionUserGr(usergroupCode : str , db: Session):
    result = []
    if usergroupCode :
    #    query = db.query(UserGroupRight).filter(UserGroupRight.c_user_group_code == usergroupCode).all()
       count = db.query((UserGroupRight)).filter(
            UserGroupRight.c_user_group_code == usergroupCode
              ).filter(
            UserGroupRight.c_function_code != "MODUL_CUSTOMER"
              ).all()
       
       for item1 in count:
            userGrRight = PermissionItem(
                c_function_code = item1.c_function_code,
                c_user_group_code = item1.c_user_group_code,   
                view = item1.c_right_view,
                update = item1.c_right_update,
                approve = item1.c_right_approve,
                delete = item1.c_right_delete
            )
            result.append(userGrRight)
    else:    
        
        # 1) Lấy danh sách nhóm chức năng cha
        objsParent = (
            db.query(ListFucntionGroup)
            .filter(ListFucntionGroup.c_status == True)
            .all()
        )

        for obj in objsParent:
            # Thêm bản ghi cha
            parent_item = PermissionItem(
                id=obj.fk_funct_group,
                c_function_code=obj.c_function_group_code,
                c_function_name=obj.c_function_group_name,
                parent= None,
                view=False,
                update=False,
                approve=False,
                delete=False
            )
            result.append(parent_item)

            # Lấy danh sách chức năng con thuộc cha này
            objChilds = (
                db.query(ListFucntion)
                .filter(ListFucntion.c_status == True)
                .filter(ListFucntion.c_func_group_code == obj.c_function_group_code)
                .all()
            )

            #  Thêm từng bản ghi con
            for child in objChilds:
                child_item = PermissionItem(
                    id=child.fk_function_id,
                    c_function_code=child.c_function_code,
                    c_function_name=child.c_function_name,
                    parent = obj.fk_funct_group,
                    view=False,
                    update=False,
                    approve=False,
                    delete=False
                )
                result.append(child_item)

    return result