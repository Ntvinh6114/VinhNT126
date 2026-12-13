import resend
from dotenv import load_dotenv
import os

load_dotenv()

RESEND_API_KEY = os.getenv("RESEND_API_KEY")
SERVICE_EMAIL = os.getenv("SERVICE_EMAIL")


# Cấu hình API Key lấy từ Resend
resend.api_key = RESEND_API_KEY

def send_otp_email(receiver_email: str, otp_code: str, is_register: bool = True):
    """
    Hàm gửi email sử dụng SDK chính thức của Resend
    """
    subject = "Mã OTP xác thực đăng ký" if is_register else "Mã OTP khôi phục mật khẩu"
    html_content = f"""
    <h3>Xác thực tài khoản</h3>
    <p>Mã OTP của bạn là: <strong>{otp_code}</strong></p>
    <p>Mã này có hiệu lực trong vòng 5 phút. Vui lòng không chia sẻ mã này cho bất kỳ ai.</p>
    """

    try:
        # Gọi API của Resend để gửi mail
        params = {
            "from": f"Weather App <{SERVICE_EMAIL}>",
            "to": receiver_email,
            "subject": subject,
            "html": html_content,
        }
        
        resend.Emails.send(params)
        print(f"Resend đã gửi thành công mã OTP tới {receiver_email}")
        
    except Exception as e:
        print(f"Lỗi khi gửi email qua Resend: {str(e)}")


# if __name__ == "__main__":
#     send_otp_email("nguyenthevinh6112004@gmail.com", "1234")