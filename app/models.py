from app.database import Base  # ✅ import đúng từ database
from sqlalchemy import create_engine, Column, Integer, String, Numeric, Date,Boolean

class User(Base):
    __tablename__ = 't_list_user'

    PK_User = Column( String(1000),primary_key=True)
    c_back_user_code =  Column( String(100))
    c_pass_hashed =  Column( String(5000))
    c_user_name =  Column( String(500))
    c_branch_code =   Column( String(500))
    c_sub_branch_code =  Column( String(500))
    c_group_right_list =   Column( String(500))
    c_right_by_account =   Column( String(500))
    c_right_by_account_list =   Column( String(500))
    c_report_by_account =   Column( String(500))
    c_status =   Column( String(1000))
    c_created_date =   Date
    c_create_code =   Column( String(500))
    c_order =   Column( Integer)
    c_description =   Column( String(2000))
    c_user_positon =   Column( String(500))
    c_phone =   Column( String(500))
    c_modify_date =   Date
    c_modify_by =   Column( String(500))
    c_user_mode =  Column( String(500))
    isdelete =   Column(Boolean, default=False) 

class Menu(Base):
    __tablename__ = 't_back_menu'

    c_meunu_id = Column( String(1000),primary_key=True)
    c_parent_id =  Column( String(100))
    c_level =  Column( String(100))
    c_priority =  Column( String(500))
    c_name =   Column( String(500))
    c_link_detail =  Column( String(500))
    c_menu_code =   Column( String(500))
    c_status =   Column( Integer)
    c_system_type =  Column( Integer)
    c_is_modul =   Column( Integer)
    c_create_time =   Column( Date)
    c_component =  Column( String(500))
    c_create_by =   Column( String(500))
    icon = Column( String(500))

class LogLogin(Base):
    __tablename__ = 't_back_account_tracking'

    PK_account_tracking = Column( String(1000),primary_key=True)
    c_account_name =  Column( String(100))
    c_last_login =  Column( Date)
    c_ip_login =  Column( String(500))
    c_create_on =   Column( Date)
    c_create_by =  Column( String(500))
    c_account_type =   Column( String(500))
    c_system_type =   Column( String(500))
    c_ip_orinal =   Column( String(500))
    c_session_id =   Column( String(500))
    
class ListFucntion(Base):
    __tablename__ = 't_list_function'

    fk_function_id = Column( String(1000),primary_key=True)
    c_function_code =  Column( String(100))
    c_function_name =  Column( String(1200))
    c_order =  Column(Integer)
    c_note =     Column( String(1200))
    c_status = Column(Boolean, default=False) 
    c_func_group_code =   Column( String(500))
    isdelete =  Column(Boolean, default=False) 
   
    
class ListFucntionGroup(Base):
    __tablename__ = 't_list_function_group'

    fk_funct_group = Column( String(1000),primary_key=True)
    c_function_group_code =  Column( String(100))
    c_function_group_name =  Column( String(1200))
    c_order =  Column(Integer)
    c_parent_group_code =     Column( String(1200))
    c_status =  Column(Boolean, default=False) 
    isdelete  =  Column(Boolean, default=False) 
    
class UserGroupRight(Base):
    __tablename__ = 't_user_group_right'
    id = Column( String(1000),primary_key=True)
    c_user_group_code = Column( String(1000), nullable= False)
    c_function_code =  Column(String, primary_key=True)
    c_right_view =  Column(Boolean, default=False) 
    c_right_update =  Column(Boolean, default=False) 
    c_right_approve =  Column(Boolean, default=False) 
    c_right_delete =  Column(Boolean, default=False) 
    c_right_add =  Column(Boolean, default=False) 
    c_create_time =  Column(Date)
    
   

class ListUserGroup(Base):
    __tablename__ = 't_list_user_group'  #  bảng role

    pk_user_group = Column( String(1000),primary_key=True, nullable= False)
    c_user_group_code =  Column( String(1000),nullable= False)
    c_user_group_name =  Column( String(1200), nullable=False)
    c_order =  Column(Integer, nullable= False)
    c_create_time =  Column(Date)
    c_create_code =   Column( String(500))
    isdelete =   Column(Boolean, default=False) 
    c_status = Column(Boolean, default=False) 
    c_note =  Column( String(4000), nullable=False)
   
     
   
    
   
    
# View 
class ViewListFucntionGroup(Base):
    __tablename__ = 'v_list_function_group'

    fk_funct_group = Column( String(1000),primary_key=True)
    c_function_group_code =  Column( String(100))
    c_function_group_name =  Column( String(1200))
    c_order =  Column(Integer)
    c_parent_group_code =     Column( String(1200))
    c_status =  Column(Boolean, default=False) 
    isdelete  =  Column(Boolean, default=False)
    c_parent_group_name =  Column( String(1200)) 


class UserSession(Base):
    __tablename__ = 'user_sessions'

    id = Column( String(1000),primary_key=True)
    user_id =  Column( String(100))
    session_token =  Column( String(1200))
    device_info =     Column( String(1200))
    created_at =   Column(Date)
    is_active  =  Column(Boolean, default=True)
   