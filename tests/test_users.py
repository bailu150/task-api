from fastapi.testclient import TestClient

from task_api.main import app
from task_api.security import decode_access_token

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

# 测试用户登录
def test_user_login():
    response_create = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_create.status_code == 201, "用户登录测试中创建用户时返回状态码错误"
    response = client.post("/login", json={"username": "test", "password": "123456"})
    assert response.status_code == 200, "用户登录时状态码错误"
    assert response.json()["token_type"] == "bearer", "用户登录时返回值的 token_type 错误"
    response_id = decode_access_token(response.json()["access_token"])
    assert response_id == response_create.json()["id"], "用户登录时 解析Token返回id 与 注册时id 不一致"

# 测试用户登录时密码错误
def test_user_password_error():
    response_create = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_create.status_code == 201, "错误密码登录测试中创建用户时返回状态码错误"
    response = client.post("/login", json={"username": "test", "password": "345678"})
    assert response.status_code == 401, "错误密码登录测试中返回状态码错误"

# 测试用户登录时用户名不存在
def test_username_not_exists():
    response_create = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_create.status_code == 201, "用户名不存在登录测试中创建用户时返回状态码错误"
    response = client.post("/login", json={"username": "not_exists", "password": "123456"})
    assert response.status_code == 401, "用户名不存在登录测试中返回状态码错误"

# 测试携带有效 Token 访问
def test_valid_token():
    response_create = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_create.status_code == 201, "有效 token 访问测试中创建用户时返回状态码错误"
    response_login = client.post("/login", json={"username": "test", "password": "123456"})
    assert response_login.status_code == 200, "有效 token 访问测试中用户登录时状态码错误"
    token = response_login.json()["access_token"]
    response = client.get("/users/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200, "携带有效 token 访问时返回状态码错误"
    assert response.json()["username"] == "test", "携带有效 token 访问时返回用户名错误"
    assert response.json()["id"] == response_create.json()["id"], "携带有效 token 访问时返回 id 错误"
    assert "hashed_password" not in response.json(), "携带有效 token 访问时返回值不该有 hashed_password"

# 测试不带 Token 访问
def test_not_authenticated():
    response = client.get("/users/me")
    assert response.status_code == 401, "不带 token 访问时返回状态码错误"

# 测试携带无效 Token 访问
def test_invalid_token():
    response = client.get("/users/me", headers={"Authorization": "Bearer invalid-token"})
    assert response.status_code == 401, "携带无效 token 访问时返回状态码错误"