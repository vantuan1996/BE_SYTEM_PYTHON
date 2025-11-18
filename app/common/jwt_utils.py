from jose import jwt, JWTError
from fastapi import HTTPException
import constants

def decode_token(token: str):
    try:
        payload = jwt.decode(
            token,
            constants.SECRET_KEY,
            algorithms=[constants.ALGORITHM]
        )
        if "sub" not in payload:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        return payload
    except JWTError as e:
        raise HTTPException(status_code=401, detail=f"Invalid token: {str(e)}")