from fastapi import APIRouter, BackgroundTasks, status

from auth import auth_service
from helpers.mail_helper import send_otp_email
from schemas.auth import *

auth_router = APIRouter(prefix="/auth", tags=["Authentication"])


@auth_router.post("/login", status_code=status.HTTP_200_OK)
def login(payload: LoginRequest):
    return auth_service.login_user(payload.email, payload.password)


@auth_router.post("/register/send-otp", status_code=status.HTTP_200_OK)
def register_send_otp(payload: RegisterSendOTPRequest, background_tasks: BackgroundTasks):
    otp = auth_service.request_register_otp(payload.email)
    background_tasks.add_task(send_otp_email, payload.email, otp, True)
    return {"message": "Mã OTP xác thực đã được gửi tới email của bạn."}


@auth_router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest):
    return auth_service.register_user(
        username=payload.username,
        email=payload.email,
        password=payload.password,
        confirm_password=payload.confirm_password,
        otp_code=payload.otp_code,
    )


@auth_router.post("/password/forgot", status_code=status.HTTP_200_OK)
def password_forgot_send_otp(payload: ForgotPasswordSendOTPRequest, background_tasks: BackgroundTasks):
    otp = auth_service.request_reset_otp(payload.email)
    background_tasks.add_task(send_otp_email, payload.email, otp, False)
    return {"message": "Mã OTP khôi phục mật khẩu đã được gửi."}


@auth_router.post("/password/verify-otp", status_code=status.HTTP_200_OK)
def password_verify_otp(payload: VerifyResetOTPRequest):
    reset_token = auth_service.verify_reset_otp(payload.email, payload.otp_code)
    return {"message": "Xác thực OTP thành công.", "reset_token": reset_token}


@auth_router.post("/password/reset", status_code=status.HTTP_200_OK)
def password_reset(payload: ResetPasswordRequest):
    auth_service.reset_password(payload.token, payload.new_password, payload.confirm_password)
    return {"message": "Mật khẩu của bạn đã được thay đổi thành công. Hãy tiến hành đăng nhập lại."}
