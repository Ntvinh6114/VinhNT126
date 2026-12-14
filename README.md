# VinhNT126 — Thực Hành Phân Tích Mã Nguồn & An Toàn Thông Tin Với AI

- **GitHub Repository:** [https://github.com/Ntvinh6114/VinhNT126](https://github.com/Ntvinh6114/VinhNT126)

Kho lưu trữ bao gồm mã nguồn dự án mẫu **`auth_practice`** (module xác thực người dùng bằng FastAPI, JWT, OTP qua Email và SQL Server) cùng các tệp bài tập thực hành về kiểm chứng kết quả phân tích của AI và an toàn thông tin.

---

## 1. Cấu trúc dự án

```text
VinhNT126/
├── auth_practice/              # Dự án thực hành: Module xác thực người dùng (FastAPI)
│   ├── auth/
│   │   └── auth_service.py     # Xử lý nghiệp vụ chính: đăng ký, đăng nhập, OTP, đặt lại mật khẩu
│   ├── helpers/
│   │   ├── __init__.py         # Export các hàm tiện ích dùng chung
│   │   ├── auth_helper.py      # Thao tác truy vấn cơ sở dữ liệu người dùng
│   │   ├── mail_helper.py      # Gửi email chứa mã OTP qua dịch vụ Resend
│   │   ├── otp_store.py        # Lưu trữ tạm thời mã OTP và reset token trên RAM
│   │   └── token_helper.py     # Tạo và giải mã JWT Access Token
│   ├── routes/
│   │   ├── __init__.py         # Export auth_router
│   │   └── auth_router.py      # Khai báo các API endpoint dưới prefix /auth
│   ├── schemas/
│   │   └── auth.py             # Định nghĩa các schema kiểm tra dữ liệu đầu vào (Pydantic)
│   ├── database.py             # Thiết lập kết nối tới SQL Server
│   ├── get_current_user.py     # Kiểm tra Bearer Token bảo vệ các API yêu cầu đăng nhập
│   ├── main.py                 # Khởi chạy ứng dụng FastAPI, cấu hình CORS và bắt lỗi validation
│   └── .env                    # Tệp biến môi trường bảo mật (đã ẩn qua .gitignore)
├── BTVN1.docx                  # Bài tập về nhà 1
├── BTVN2.docx                  # Bài tập về nhà 2
├── .gitignore                  # Loại bỏ file nhạy cảm (.env) và thư mục tạm (__pycache__, venv)
└── README.md                   # Mô tả cấu trúc dự án và công việc đã thực hiện
```

---

## 2. Công việc đã thực hiện

- **Bài tập về nhà 1 (`BTVN1.docx`):**
  Sử dụng công cụ AI để phân tích mục đích, các luồng xử lý chính và các phần phụ thuộc của module `auth_practice`. Sau đó đối chiếu trực tiếp từng nhận định của AI với mã nguồn thực tế để đánh giá đúng/sai kèm vị trí kiểm chứng, rút ra bài học kinh nghiệm và tự rà soát theo checklist yêu cầu.

- **Bài tập về nhà 2 (`BTVN2.docx`):**
  Rà soát các thành phần của dự án `auth_practice` để lập bảng tình huống phân loại thông tin nào được đưa vào AI, không được đưa vào AI hoặc cần hỏi ý kiến Mentor trước, kèm lý do giải thích về an toàn thông tin và tự kiểm tra qua checklist bảo mật.
