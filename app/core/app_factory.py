import redis
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_cache.backends.redis import RedisBackend
from fastapi_cache import FastAPICache
from app.database import Base, engine
from app.middleware.auth import CheckTokenMiddleware
from app.core.redis_client import redis_client   # ⭐ Lấy redis từ file riêng

class AppFactory:
    def __init__(self):
        self.app = FastAPI(
            title="Employee Management API",
            description="API quản lý nhân viên",
            version="1.0.0"
        )

        # -----------------------------
        # Redis client dùng chung cho toàn project
        # -----------------------------
         # Gắn redis vào app.state để middleware và router dùng
        self.app.state.redis = redis_client

            #  Gán Redis vào app.state để middleware dùng
        self.app.state.redis = redis_client

    def setup_database(self):
        Base.metadata.create_all(bind=engine)

    def setup_middlewares(self):
        origins = ["http://localhost:3000"]
        self.app.add_middleware(
                 CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # FE URL
    allow_credentials=True,                    # ⭐ BẮT BUỘC để dùng cookie
    allow_methods=["*"],
    allow_headers=["*"],
)
        
        self.app.add_middleware(CheckTokenMiddleware)


    def include_routers(self):
        from app.api import users, usergroup, fuctiongroup, function, login
        self.app.include_router(users.router)
        self.app.include_router(usergroup.router)
        self.app.include_router(fuctiongroup.router)
        self.app.include_router(function.router)
        self.app.include_router(login.router)

    def setup_cache(self):
        @self.app.on_event("startup")
        async def startup():
            FastAPICache.init(
                RedisBackend(redis_client),
                prefix="fastapi-cache"
            )
            print("✅ Redis cache initialized!")

    def create_app(self):
        self.setup_database()
        self.setup_middlewares()
        self.include_routers()
        self.setup_cache()
        return self.app