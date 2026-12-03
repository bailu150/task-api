from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 无默认值，必填字段
    database_url: str
    secret_key: str

    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # 从 .env 读取，并忽略 .env 里未在类中声明的多余变量
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# 创建一个全局配置实例，供全项目导入使用
settings = Settings()