from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import urllib

import pyodbc
print("OK")
# Thay đổi thông tin kết nối
server = '(localdb)\MSSQLLocalDB'  
database = 'QuanLyNhanVien'
username = 'sa'
password = 'Kem@1122'

DRIVER = 'ODBC Driver 17 for SQL Server'
conn_str = (
    r"DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=(localdb)\MSSQLLocalDB;"
    r"DATABASE=QuanLyNhanVien;"
    r"UID=sa;"
    r"PWD=Kem@1122;"
)

params = urllib.parse.quote_plus(conn_str)


# -------------------------
# 🚀 Tạo engine & session
# -------------------------
try:
    engine = create_engine(f"mssql+pyodbc:///?odbc_connect={params}", echo=True)

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    print("✅ Kết nối SQL Server thành công!")
except Exception as e:
    print("❌ Lỗi kết nối SQL Server:", e)
    exit()



Base = declarative_base()
