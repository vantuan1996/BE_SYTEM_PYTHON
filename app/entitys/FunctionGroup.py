from pydantic import BaseModel
from typing import List, Optional
class GroupFucCus(BaseModel):
    fk_funct_group: Optional [str] = None
    c_function_group_code: Optional[str] = None 
    c_function_group_name: Optional[str] = None 
    c_parent_group_code: Optional[str] = None 
    c_status: bool
    c_order: int
 

    class Config:
        from_attributes = True   # cho phép mapping từ ORM


class GroupPermission(BaseModel):
    c_group_user_code: Optional[str] = None 
    c_group_user_name: Optional[str] = None 
 
class ListFunctionCus(BaseModel):
    fk_function_id: Optional [str] = None
    c_function_code: Optional[str] = None 
    c_function_name: Optional[str] = None 
    c_note: Optional[str] = None 
    c_status: bool
    c_order: int
    c_func_group_code : Optional[str] = None 
    granted_group_list : Optional[List[GroupPermission]] = None

    class Config:
        from_attributes = True   # cho phép mapping từ ORM


class ChildrenItem(BaseModel):
    title : Optional[str] = None
    path    : Optional[str] = None
 
class ListMeneItem(BaseModel):
    title : Optional[str] = None
    icon  : Optional[str] = None
    children : list [List[ChildrenItem] ] = None