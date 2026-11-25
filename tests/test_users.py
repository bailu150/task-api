from fastapi.testclient import TestClient
from task_api.main import app

client = TestClient(app)

# 测试创建用户
def test_user_creation_successful():
    response = client.post("/users", json={"username": "test", "password": "123456"})
    assert response.status_code == 201, "创建用户时返回状态码错误"
    assert response.json()["username"] == "test", "创建用户时返回用户名错误"
    assert "password" not in response.json(), "创建用户时返回值不该有 password"
    assert "hashed_password" not in response.json(), "创建用户时返回值不该有 hashed_password"

# 测试创建重复的用户名
def test_username_already_exists():
    response_1 = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_1.status_code == 201, "用户名重复测试中第一次创建用户时返回状态码错误"
    response_2 = client.post("/users", json={"username": "test", "password": "345678"})
    assert response_2.status_code == 409, "创建重复用户名时返回状态码错误"

# 测试创建时缺少密码
def test_missing_password():
    response = client.post("/users", json={"username": "test"})
    assert response.status_code == 422, "创建用户名时缺少密码返回状态码错误"