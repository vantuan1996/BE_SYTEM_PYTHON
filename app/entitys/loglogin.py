
from pydantic import BaseModel
class LogLogins(BaseModel):
    id: str
    accountname: str
    lastLogin: str
    ipLogin: str
    createOn: str
    createBy: str
    accountType: str
    ipOrigin: str
    sessionId: str
