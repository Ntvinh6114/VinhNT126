import pyodbc
from database import get_db_connection


def get_user_by_email(email: str) -> dict | None:
    """Tìm kiếm người dùng bằng Email. Trả về thông tin thô từ DB."""
    conn = get_db_connection()
    if not conn:
        return None
        
    cursor = conn.cursor()
    sql_query = "SELECT id, user_name, email, password_hash, is_active FROM dbo.users WHERE email = ?"
    
    try:
        cursor.execute(sql_query, (email,))
        row = cursor.fetchone()
        if row:
            return {
                "id": str(row[0]),
                "username": row[1],
                "email": row[2],
                "password": row[3], # Đây là chuỗi password_hash trong DB
                "is_active": bool(row[4])
            }
        return None
    except pyodbc.Error as e:
        print(f"Lỗi khi truy vấn get_user_by_email: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def create_new_user(username: str, email: str, password_hash: str) -> bool:
    """
    Nhận chuỗi password_hash đã được băm từ ngoài auth_route đưa vào.
    id, created_at tự động sinh ở DB. Ép cứng is_active = 1 (True).
    """
    conn = get_db_connection()
    if not conn:
        return False
        
    cursor = conn.cursor()
    
    # id và created_at được SQL Server lo, không truyền vào đây
    sql_query = """
        INSERT INTO dbo.users (user_name, email, password_hash, is_active)
        VALUES (?, ?, ?, ?)
    """
    
    try:
        cursor.execute(sql_query, (username, email, password_hash, 1))
        conn.commit()
        return True
    except pyodbc.Error as e:
        conn.rollback()
        print(f"Lỗi khi INSERT người dùng: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def update_password_by_email(email: str, password_hash: str) -> bool:
    """
    Cập nhật mật khẩu mới (đã hash) vào cơ sở dữ liệu dựa trên Email.
    """
    conn = get_db_connection()
    if not conn:
        return False
        
    cursor = conn.cursor()
    sql_query = """
        UPDATE dbo.users 
        SET password_hash = ? 
        WHERE email = ?
    """
    
    try:
        cursor.execute(sql_query, (password_hash, email))
        conn.commit()
        
        # Kiểm tra xem có dòng nào được cập nhật thành công không
        if cursor.rowcount > 0:
            return True
        return False
    except pyodbc.Error as e:
        conn.rollback()
        print(f"Lỗi khi UPDATE mật khẩu: {e}")
        return False
    finally:
        cursor.close()
        conn.close()