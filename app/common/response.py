from typing import Any, Optional
from fastapi.responses import JSONResponse

def success(message : str ="Thành công",data : Optional[str] = None ):
    return JSONResponse(
        status_code=200,
        content={
            "code": 1,
            "message": message,
            "data": data
        }
    )

def error(message: str = "Lỗi xảy ra", code: int = -1, status_code: int = 400):
    return JSONResponse(
        status_code=status_code,
        content={
            "code": code,
            "message": message,
            "data": None
        }
    )