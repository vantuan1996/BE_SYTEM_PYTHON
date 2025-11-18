

from app.models import User,ListUserGroup,UserGroupRight,UserSession
from fastapi import Request
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.entitys.UserModel import UserResponse,newUser
from datetime import datetime, timedelta
import uuid,json
from jose import JWTError
from user_agents import parse
from app.common.jwt_utils import decode_token
from app.common import encryption
# from app.core.deps import get_db,get_redis
def getMaxOrder(db: Session):
    count = db.query(func.max(User.c_order)).scalar()
    if count == 0:
        return 1
    return count

def getAllRoles(db: Session):
    obj = db.query(ListUserGroup.c_user_group_code).filter(ListUserGroup.c_status == True).all()
    role_list = [r[0] for r in obj]
    return role_list
def insertUser (db: Session, obj:newUser):
    id = str(uuid.uuid4())
    result  = User( PK_User = id,
                c_back_user_code = obj.usercode,
                c_pass_hashed   =  encryption.get_password_hash(obj.password),
                c_user_name     = obj.fullname,
                c_group_right_list = obj.role,
                c_status           = obj.status,
                c_created_date     = datetime.now(),
                c_create_code      = obj.create_on,
                c_order            = int(obj.order),
                c_user_mode       = obj.typeLogin ,
                c_description      = obj.note     
    )
    db.add(result)
    db.commit()
    db.refresh(result)
    return result

def get_all_users(search : str, role : str,status : str, db: Session):
   
    query = db.query(User).filter((User.isdelete == False) | (User.isdelete == None)).order_by(User.c_order.desc())
    if search:
        search_pattern = f"%{search.lower()}%"
        query = query.filter((User.c_back_user_code.like(search_pattern)) |
                             User.c_user_name.ilike(search_pattern))
    if  role:
        role_lower = role.lower()
        query = query.filter(User.c_group_right_list.ilike(f"%{role}%"))
    
    if status:
        query = query.filter(User.c_status == status)
    return query
def get_signle(db: Session, username: str):
    return db.query(User).filter(User.c_back_user_code == username).first()

def getUserByIdCus( id: str,db: Session):
    return  db.query(User).filter(User.PK_User == id).first()

def getUserById( id: str,db: Session):
    obj = db.query(User).filter(User.PK_User == id).first()
    model = newUser(pk_user = obj.PK_User,
                    usercode= obj.c_back_user_code,
                    fullname= obj.c_user_name,
                    role = obj.c_group_right_list,
                    note =  obj.c_description,
                    status= obj.c_status,
                    typeLogin = obj.c_user_mode if obj.c_user_mode is not None else "2",
                    
                    order = obj.c_order)
    return model

def updateUser(user_id: str, obj: newUser,db: Session):
    # Tìm user trong DB
    db_user = db.query(User).filter(User.PK_User == user_id).first()

    if not db_user:
        return None  # hoặc raise HTTPException(status_code=404, detail="Không tìm thấy user")

    # Cập nhật các field
    db_user.c_back_user_code = obj.usercode
    db_user.c_user_name = obj.fullname
    db_user.c_group_right_list = obj.role
    db_user.c_status = obj.status
    db_user.c_order = int(obj.order)
    db_user.c_user_mode = obj.typeLogin
    db_user.c_description = obj.note
    db_user.c_updated_date = datetime.now()

    # Nếu có password mới thì mã hóa và cập nhật
    if obj.password:
        db_user.c_pass_hashed = encryption.get_password_hash(obj.password)

    db.commit()
    db.refresh(db_user)
    return db_user


def deleteUser(obj: User,db: Session):
    obj.isdelete = True
    db.commit()
    db.refresh(obj)
    return obj

def get_all( db: Session):  
    query = db.query(User).filter((User.isdelete == False) | (User.isdelete == None)).order_by(User.c_order.desc())
    return query


def get_signle(db: Session, username: str):
    return db.query(User).filter(User.c_back_user_code == username).first()


def get_roles_of_user(db: Session, usercode: str):
    groupRight =  db.query(User.c_group_right_list).filter(User.c_back_user_code == usercode).first()
    roles = [r.strip() for r in groupRight[0].split(",") if r.strip()]
    return roles

def get_permissions_by_roles(db: Session, roles: list):
    if not roles:
        return []
    rows = db.query(UserGroupRight).filter(UserGroupRight.c_user_group_code.in_(roles)).all()
    perm_map = {}
    for r in rows:
          code = r.c_function_code
          if code not in perm_map:
              perm_map[code] = {
                "view": bool(r.c_right_view),
                "update": bool(r.c_right_update),
                "delete": bool(r.c_right_delete),
                "approve": bool(r.c_right_approve)
            }
          else:
            # OR merge
            perm_map[code]["view"] = perm_map[code]["view"] or bool(r.c_right_view)
            perm_map[code]["update"] = perm_map[code]["update"] or bool(r.c_right_update)
            perm_map[code]["delete"] = perm_map[code]["delete"] or bool(r.c_right_delete)
            perm_map[code]["approve"] = perm_map[code]["approve"] or bool(r.c_right_approve)
    return  perm_map



def deleteSessionID( usercode: str,session_id : str,request : Request,db: Session):
   # Tắt tất cả session cũ của user
    deviceInfo =  get_device_info(request)
    query = db.query(UserSession).filter(
        UserSession.user_id == usercode,
        UserSession.is_active == True,
        UserSession.device_info == deviceInfo
    ).update({"is_active": False})
    # Tạo session mới
    new_ses = UserSession(
        id = str(uuid.uuid4()),
        session_token=session_id,
        user_id=usercode,
        created_at = datetime.now(),
        device_info = deviceInfo,
        is_active=True
    )
    db.add(new_ses)
    db.commit()

    return True

def  get_device_info(request):
    ua_string = request.headers.get("user-agent", "")
    user_agent = parse(ua_string)

    # Tạo string ngắn gọn: "OS OS_version | Browser Browser_version | Device"
    os_info = f"{user_agent.os.family} {user_agent.os.version_string}".strip()
    browser_info = f"{user_agent.browser.family} {user_agent.browser.version_string}".strip()
    device = user_agent.device.family or "Unknown"
    device_info_str = f"{os_info} | {browser_info} | {device}"
    return device_info_str



def     getPertmission(token: str, db: Session, redis_client) -> dict | None:
    """
    Lấy permission từ token, cache vào Redis.
    """
    try:
        # 1. Decode token
        payload = decode_token(token)
        user_id = payload.get("sub")
        if not user_id:
            return None

        # 2. Kiểm tra Redis cache
        cache_key = f"permissions:{user_id}"
        cached = redis_client.get(cache_key)
        if cached:
            return json.loads(cached)

        # 3. Lấy user từ DB
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return None

        # 4. Lấy roles và permissions từ DB
        roles = get_roles_of_user(db, user_id)
        perms = get_permissions_by_roles(db, roles)

        # 5. Build permission dành cho frontend
        frontend_permissions = {}
        for func_code, actions in perms.items():
            frontend_permissions[func_code] = {
                "view": actions.get("view", False),
                "add": actions.get("add", False),
                "edit": actions.get("update", False),  # map 'update' thành 'edit'
                "delete": actions.get("delete", False),
            }

        # 6. Lưu cache vào Redis (7 ngày)
        redis_client.set(cache_key, json.dumps(frontend_permissions), ex=3600 * 24 * 7)

        return frontend_permissions

    except JWTError:
        return None