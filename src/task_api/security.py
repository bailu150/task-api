import bcrypt
import os

import jwt
from dotenv import load_dotenv
from datetime import datetime, timedelta, timezone

# 计算密码哈希
def hash_password(password: str) -> str:
    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()) # 返回 bytes
    return hashed.decode("utf-8")

# 比较是否匹配
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))

# 读取 SECRET_KEY
load_dotenv()

secret_key = os.getenv("SECRET_KEY")
if secret_key is None:
    raise RuntimeError("没有读取到 SECRET_KEY，请检查 .env 文件")

ALGORITHM = "HS256"

# 签发 Token
def create_access_token(user_id: int, expires_minutes: int = 30) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=expires_minutes) # 计算过期时间
    payload = {"sub": str(user_id), "exp": expire} # 构造载荷
    token = jwt.encode(payload, secret_key, algorithm=ALGORITHM)
    return token

# 解析 Token
def decode_access_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, secret_key, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except jwt.InvalidTokenError:
        return None