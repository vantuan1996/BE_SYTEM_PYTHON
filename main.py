# from app.core.app_factory import AppFactory

# # 👉 export redis_client để nơi khác import được
# redis_client = AppFactory().redis_client
# # Tạo ứng dụng FastAPI từ AppFactory
# app = AppFactory().create_app()


from app.core.app_factory import AppFactory

app = AppFactory().create_app()