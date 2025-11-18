# from app.database import SessionLocal
# from app.core.app_factory import AppFactory
# factory = AppFactory()   # tạo duy nhất 1 instance
# def get_db():
#     db = SessionLocal()
#     try:
#         yield db
#     except:
#         db.rollback()
#         raise
#     finally:
#         db.close()

    

# def get_redis():
#     return factory.redis_client

from app.database import SessionLocal
from app.core.redis_client import redis_client  # ✔ không circular

def get_db():
    db = SessionLocal()
    try:
        yield db
    except:
        db.rollback()
        raise
    finally:
        db.close()



def get_redis():
    return redis_client