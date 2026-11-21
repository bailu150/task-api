import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from task_api.database import get_session
from task_api.main import app
from task_api.models import Base

# 读取测试库地址
load_dotenv()
test_database_url = os.getenv("TEST_DATABASE_URL")
if test_database_url is None:
    raise RuntimeError("没有读取到 TEST_DATABASE_URL，请检查 .env 文件")

# 安全性检查，防止误连非测试库
if not test_database_url.endswith("_test"):
    raise RuntimeError("TEST_DATABASE_URL 必须指向以 _test 结尾的数据库")

# 连接数据库的 engine
test_engine = create_engine(test_database_url)

# 替换用的依赖
def override_get_session():
    with Session(test_engine) as session:
        yield session

# fixture 每个测试自动使用
@pytest.fixture(autouse=True)
def test_database():
    Base.metadata.create_all(test_engine)  # 建测试表
    app.dependency_overrides[get_session] = override_get_session  # 替换依赖，使接口连接指向测试数据库
    yield
    app.dependency_overrides.clear()  # 替换依赖还原
    Base.metadata.drop_all(test_engine)  # 删除测试表