import bcrypt
from fastapi import HTTPException

from helpers.auth_helper import create_new_user, get_user_by_email, update_password_by_email
from helpers.otp_store import otp_store, token_store, PURPOSE_REGISTER, PURPOSE_RESET
from helpers.token_helper import create_access_token


# ---------------- Mật khẩu ----------------
def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))
    except Exception:
        return False


# ---------------- OTP ----------------
def _issue_otp(purpose: str, email: str) -> str:
    otp, wait = otp_store.issue(purpose, email)
    if otp is None:
        raise HTTPException(status_code=429, detail=f"Vui lòng đợi {wait} giây trước khi yêu cầu mã mới.")
    return otp


def _check_otp(purpose: str, email: str, code: str):
    """Xác thực OTP (dùng 1 lần), ném HTTPException nếu không hợp lệ."""
    result = otp_store.verify(purpose, email, code)
    if result == "ok":
        return
    messages = {
        "missing": "Vui lòng yêu cầu gửi mã OTP trước.",
        "expired": "Mã OTP đã hết hạn, vui lòng nhận mã mới.",
        "invalid": "Mã OTP không chính xác. Vui lòng kiểm tra lại.",
        "locked": "Bạn đã nhập sai quá nhiều lần, vui lòng yêu cầu mã OTP mới.",
    }
    raise HTTPException(status_code=400, detail=messages[result])


def _auth_payload(message: str, username: str, email: str) -> dict:
    return {
        "message": message,
        "access_token": create_access_token(data={"sub": email}),
        "token_type": "bearer",
        "user": {"username": username, "email": email},
    }


# ---------------- Đăng nhập ----------------
def login_user(email: str, password: str) -> dict:
    user = get_user_by_email(email)
    if not user:
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác.")
    if not user["is_active"]:
        raise HTTPException(status_code=403, detail="Tài khoản này hiện đang bị tạm khóa.")
    if not verify_password(password, user["password"]):
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không chính xác.")
    return _auth_payload("Đăng nhập thành công.", user["username"], email)


# ---------------- Đăng ký ----------------
def request_register_otp(email: str) -> str:
    """Kiểm tra email chưa tồn tại và sinh OTP đăng ký. Trả về OTP để router gửi mail."""
    if get_user_by_email(email):
        raise HTTPException(status_code=400, detail="Email này đã được sử dụng bởi một tài khoản khác.")
    return _issue_otp(PURPOSE_REGISTER, email)


def register_user(username: str, email: str, password: str, confirm_password: str, otp_code: str) -> dict:
    # Kiểm tra dữ liệu đầu vào trước để không tiêu hao OTP vô ích
    if password != confirm_password:
        raise HTTPException(status_code=400, detail="Mật khẩu xác nhận không khớp.")
    if get_user_by_email(email):
        raise HTTPException(status_code=400, detail="Email này đã được đăng ký hệ thống trước đó.")

    _check_otp(PURPOSE_REGISTER, email, otp_code)

    if not create_new_user(username=username, email=email, password_hash=hash_password(password)):
        raise HTTPException(status_code=500, detail="Lỗi hệ thống, không thể khởi tạo tài khoản lúc này.")

    return _auth_payload(
        "Chúc mừng! Tài khoản của bạn đã được khởi tạo và đăng nhập thành công.", username, email
    )


# ---------------- Quên mật khẩu ----------------
def request_reset_otp(email: str) -> str:
    if not get_user_by_email(email):
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản liên kết với Email này.")
    return _issue_otp(PURPOSE_RESET, email)


def verify_reset_otp(email: str, otp_code: str) -> str:
    """Xác thực OTP và cấp reset token (dùng 1 lần, sống 10 phút)."""
    _check_otp(PURPOSE_RESET, email, otp_code)
    return token_store.issue(PURPOSE_RESET, email)


def reset_password(token: str, new_password: str, confirm_password: str) -> None:
    email = token_store.peek(PURPOSE_RESET, token)
    if not email:
        raise HTTPException(status_code=401, detail="Phiên làm việc không hợp lệ hoặc đã hết hạn.")
    if new_password != confirm_password:
        raise HTTPException(status_code=400, detail="Mật khẩu mới và mật khẩu xác nhận không trùng khớp.")

    if not update_password_by_email(email, hash_password(new_password)):
        raise HTTPException(status_code=500, detail="Lỗi hệ thống, không thể cập nhật mật khẩu lúc này.")

    token_store.revoke(PURPOSE_RESET, token)
