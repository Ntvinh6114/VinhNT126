"""
Lưu trữ OTP & token tạm thời (in-memory, có TTL).

Cải tiến so với dict thô:
- OTP / token KHÔNG lưu plaintext, chỉ lưu hash (SHA-256 + salt).
- Sinh bằng `secrets` (CSPRNG) thay vì `random`.
- Tự dọn dữ liệu hết hạn (không phình bộ nhớ).
- Giới hạn số lần nhập sai (chống brute-force 4 chữ số).
- Cooldown giữa các lần gửi lại OTP (chống spam mail).
- OTP / token chỉ dùng được 1 lần.
- Thread-safe (FastAPI chạy endpoint sync trong threadpool).
- Namespace theo mục đích (register / reset) để không lẫn nhau.

Giao diện (set/verify/consume) tách riêng nên sau này có thể thay backend
bằng Redis (SETEX / GETDEL) mà không phải sửa router.
"""
import hashlib
import hmac
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Dict, Optional, Tuple


def _hash(value: str, salt: str) -> str:
    return hashlib.sha256((salt + value).encode("utf-8")).hexdigest()


@dataclass
class _Entry:
    code_hash: str
    salt: str
    expire_at: float          # epoch seconds (monotonic không dùng được khi đa tiến trình)
    created_at: float
    attempts: int = 0
    subject: Optional[str] = None  # dùng cho token: email sở hữu


class _TTLStore:
    def __init__(self):
        self._data: Dict[Tuple[str, str], _Entry] = {}
        self._lock = threading.Lock()
        self._last_cleanup = 0.0

    def _cleanup(self, now: float):
        if now - self._last_cleanup < 60:
            return
        self._last_cleanup = now
        for k in [k for k, v in self._data.items() if v.expire_at <= now]:
            del self._data[k]


class OTPStore(_TTLStore):
    """OTP ngắn hạn gắn với (purpose, email)."""

    def __init__(self, ttl: int = 300, max_attempts: int = 5, resend_cooldown: int = 60):
        super().__init__()
        self.ttl = ttl
        self.max_attempts = max_attempts
        self.resend_cooldown = resend_cooldown

    def issue(self, purpose: str, email: str) -> Tuple[Optional[str], int]:
        """
        Tạo OTP mới. Trả về (otp, 0) nếu thành công,
        hoặc (None, giây_chờ_còn_lại) nếu đang trong thời gian cooldown.
        """
        key = (purpose, email.lower())
        now = time.time()
        with self._lock:
            self._cleanup(now)
            old = self._data.get(key)
            if old and old.expire_at > now:
                wait = int(old.created_at + self.resend_cooldown - now) + 1
                if wait > 0:
                    return None, wait
            otp = f"{secrets.randbelow(10000):04d}"
            salt = secrets.token_hex(8)
            self._data[key] = _Entry(_hash(otp, salt), salt, now + self.ttl, now)
            return otp, 0

    def verify(self, purpose: str, email: str, code: str) -> str:
        """
        Kiểm tra OTP. Trả về: "ok" | "missing" | "expired" | "invalid" | "locked".
        "ok" sẽ xóa OTP (dùng 1 lần). Nhập sai quá max_attempts thì xóa OTP.
        """
        key = (purpose, email.lower())
        now = time.time()
        with self._lock:
            entry = self._data.get(key)
            if not entry:
                return "missing"
            if entry.expire_at <= now:
                del self._data[key]
                return "expired"
            if hmac.compare_digest(entry.code_hash, _hash(code, entry.salt)):
                del self._data[key]
                return "ok"
            entry.attempts += 1
            if entry.attempts >= self.max_attempts:
                del self._data[key]
                return "locked"
            return "invalid"

    def discard(self, purpose: str, email: str):
        with self._lock:
            self._data.pop((purpose, email.lower()), None)


class TokenStore(_TTLStore):
    """Token dùng 1 lần (vd: reset password). Chỉ lưu hash của token."""

    def __init__(self, ttl: int = 600):
        super().__init__()
        self.ttl = ttl

    def issue(self, purpose: str, email: str) -> str:
        token = secrets.token_urlsafe(32)
        now = time.time()
        with self._lock:
            self._cleanup(now)
            # Mỗi email chỉ giữ 1 token còn hiệu lực cho mỗi purpose
            for k in [k for k, v in self._data.items()
                      if k[0] == purpose and v.subject == email.lower()]:
                del self._data[k]
            h = _hash(token, purpose)
            self._data[(purpose, h)] = _Entry(h, purpose, now + self.ttl, now, subject=email.lower())
        return token

    def peek(self, purpose: str, token: str) -> Optional[str]:
        """Trả về email sở hữu token nếu còn hiệu lực (không xóa)."""
        now = time.time()
        key = (purpose, _hash(token, purpose))
        with self._lock:
            entry = self._data.get(key)
            if not entry:
                return None
            if entry.expire_at <= now:
                del self._data[key]
                return None
            return entry.subject

    def revoke(self, purpose: str, token: str):
        with self._lock:
            self._data.pop((purpose, _hash(token, purpose)), None)


# Instance dùng chung toàn app
otp_store = OTPStore(ttl=300, max_attempts=5, resend_cooldown=60)
token_store = TokenStore(ttl=600)

PURPOSE_REGISTER = "register"
PURPOSE_RESET = "reset_password"
