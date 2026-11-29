from .config import settings
import bcrypt
import jwt
from datetime import datetime, timedelta, timezone

# 计算密码哈希
def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()) # 返回 bytes
    return hashed.decode("utf-8")

# 比较是否匹配
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

# 签发 Token
def create_access_token(user_id: int, expires_minutes: int | None = None) -> str:
    minutes = expires_minutes if expires_minutes is not None else settings.access_token_expire_minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes) # 计算过期时间
    payload = {"sub": str(user_id), "exp": expire} # 构造载荷
    token = jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)
    return token

# 解析 Token
def decode_access_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        return int(payload["sub"])
    except jwt.InvalidTokenError:
        return None