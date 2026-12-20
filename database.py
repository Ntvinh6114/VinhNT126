import pyodbc
from pyodbc import Connection
from dotenv import load_dotenv
import os

load_dotenv()
SERVER = os.getenv("DB_SERVER")
DATABASE = os.getenv("DB_DATABASE")

connect_string = f"""
DRIVER={{ODBC Driver 17 for SQL Server}};
SERVER={SERVER};
DATABASE={DATABASE};
Trusted_Connection=yes;
TrustServerCertificate=yes;
"""

def get_db_connection() -> Connection:
    try:
        conn: Connection = pyodbc.connect(connect_string)
        return conn
    except pyodbc.Error as e:
        print(f"Lỗi: {e}")

if __name__ == "__main__":
    print("Trạng thái: Đang kết nối đến SQL Server...")

    try:
        connection = get_db_connection()
        print(f"Kết nối thành công với {DATABASE}!")

        cursor = connection.cursor()
        cursor.execute("SELECT @@VERSION")
        row = cursor.fetchone()
        print(f"Phiên bản SQL Server hiện tại: \n{row[0]}")
    except Exception as e:
        print("Thử nghiệm kết nối thất bại!")
    finally:
        connection.close()
