from app.models import ListFucntion,ListFucntionGroup,ListUserGroup,UserGroupRight,Menu,User
from sqlalchemy.orm import Session
from sqlalchemy import select, join, and_,func

from app.entitys.FunctionGroup import GroupFucCus,ListFunctionCus,GroupPermission
from datetime import datetime, timedelta
import uuid
from app.common import encryption


def getMaxOrder(db: Session):
    count = db.query(func.max(ListFucntion.c_order)).scalar()
    if count == 0 or count is None:
        return 0
    return count

def get_all_function(search : str, parent_group : str,status : str, db: Session):
      
    query = db.query(ListFucntion.fk_function_id, ListFucntion.c_function_code,
                     ListFucntion.c_function_name,
                     ListFucntion.c_note,
                     ListFucntion.c_status,
                     ListFucntion.c_func_group_code,
                     ListFucntionGroup.c_function_group_name).join(ListFucntionGroup, ListFucntion.c_func_group_code == ListFucntionGroup.c_function_group_code, isouter=True).order_by(ListFucntion .c_order.desc())
   
    if search:
        search_pattern = f"%{search.lower()}%"
        query = query.filter((ListFucntion.c_function_code.like(search_pattern)) |
                             ListFucntion.c_function_name.ilike(search_pattern)  
                             )
    if status:
        query = query.filter(ListFucntion.c_status == status)
    # if parent_group :
    #     query = query.filter(ListFucntion.c_parent_group_code == parent_group )

    
    return query


def get_signle(db: Session, fucCode: str):
    return db.query(ListFucntion).filter(ListFucntion.c_function_code == fucCode).first()
def get_all( db: Session):  
    query = db.query(ListFucntion).order_by(ListFucntionGroup.c_order.desc())
    return query

def insertFunc (db: Session, obj:ListFunctionCus):
    id = str(uuid.uuid4())
    result  = ListFucntion( fk_function_id = id,
                c_function_code = obj.c_function_code,
                c_function_name   =  obj.c_function_name,
                c_func_group_code     = obj.c_func_group_code,
                c_status           = obj.c_status ,
                c_note             = obj.c_note,
                c_order            = int(obj.c_order)   
    )
    
    db.add(result)
    db.commit()
    db.refresh(result)
    return result


def getFunctionByIdCus( id: str,db: Session):
    return  db.query(ListFucntion).filter(ListFucntion.fk_function_id == id).first()

def deleteFunction(id: str,db: Session):
    obj = db.query(ListFucntion).filter(ListFucntion.fk_function_id == id).first()
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return True

def getFuctById( id: str,db: Session):
    obj = db.query(ListFucntion).filter(ListFucntion.fk_function_id == id).first()
    model  = ListFunctionCus( fk_function_id = obj.fk_function_id,
                c_function_code = obj.c_function_code,
                c_function_name   =  obj.c_function_name,
                c_func_group_code     = obj.c_func_group_code,
                c_status           = obj.c_status,
                granted_group_list= getListGroupPermissByFunctionCode(obj.c_function_code,db),
                c_order            = int(obj.c_order)   
    )
    return   model

def getListGroupPermissByFunctionCode(function_code: str, db: Session):
    objs = db.query(ListUserGroup.c_user_group_name,UserGroupRight.c_user_group_code).join(ListUserGroup,ListUserGroup.c_user_group_code == UserGroupRight.c_user_group_code, isouter=True).filter(UserGroupRight.c_function_code == function_code).distinct().all()
    
    return [
        GroupPermission(
            c_group_user_code=o.c_user_group_code,
            c_group_user_name=o.c_user_group_name
        )
        for o in objs
    ] if objs else []




def getAllMenuByUserCode( userCode: str,db: Session):
    user = db.query(User).filter(User.c_back_user_code == userCode).first()
    if not user:
        return ""

    # B2: Lấy danh sách role (c_group_right_list dạng 'ROLE1,ROLE2,...')
    if not user.c_group_right_list:
        return {"message": "User has no roles", "data": []}
    role_codes = [r.strip() for r in user.c_group_right_list.split(",") if r.strip()]

    # B3: Lấy function_code theo role trong t_user_group_right
    stmt_func = (
        select(UserGroupRight.c_function_code)
        .where(UserGroupRight.c_user_group_code.in_(role_codes))
    )
    func_codes = [row[0] for row in db.execute(stmt_func).fetchall() if row[0]]

    if not func_codes:
        return {"message": "User has no functions", "data": []}

    # B4: Lấy menu theo function_code
    # (giả sử c_menu_code của Menu trùng với c_function_code)
    stmt_menu = (
        select(Menu)
        .where(Menu.c_menu_code.in_(func_codes))
        .where(Menu.c_status == 1)
    )
    menus = db.execute(stmt_menu).scalars().all()

    if not menus:
        return {"message": "No menu found for user", "data": []}

    # B5: Build tree
    all_menus = get_all_with_parents(db, menus)
    menu_tree = build_menu_tree(all_menus)
    return menu_tree

def build_menu_tree(menus):
    """
    Tạo cây menu từ danh sách menu (list of Menu objects)
    """
    menu_map = {}
    for m in menus:
        menu_map[m.c_meunu_id] = {
            "id": m.c_meunu_id,
            "title": m.c_name,
            "path": m.c_link_detail,
            "icon": m.icon,
            "parent_id": m.c_parent_id,
            "children": []
        }

    tree = []
    for m in menu_map.values():
        if m["parent_id"] and m["parent_id"] in menu_map:
            menu_map[m["parent_id"]]["children"].append(m)
        else:
            tree.append(m)

    # sort children theo title (nếu cần)
    for node in menu_map.values():
        node["children"].sort(key=lambda x: x.get("title", ""))

    return tree

def get_all_with_parents(db, menus):
    result = {m.c_meunu_id: m for m in menus}
    pending = [m.c_parent_id for m in menus if m.c_parent_id]

    while pending:
        parent_ids = [pid for pid in pending if pid not in result and pid is not None]
        if not parent_ids:
            break
        parents = db.query(Menu).filter(Menu.c_meunu_id.in_(parent_ids)).all()
        for p in parents:
            result[p.c_meunu_id] = p
        pending = [p.c_parent_id for p in parents if p.c_parent_id]

    return list(result.values())