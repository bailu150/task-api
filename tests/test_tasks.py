import pytest
from fastapi.testclient import TestClient

from task_api.main import app

client = TestClient(app)

@pytest.fixture
def auth_headers():
    response_create = client.post("/users", json={"username": "test", "password": "123456"})
    assert response_create.status_code == 201, "fixture 创建用户时状态码错误"
    response_login = client.post("/login", json={"username": "test", "password": "123456"})
    assert response_login.status_code == 200, "fixture 用户登录时状态码错误"
    token = response_login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def created_task(auth_headers):
    test_task_data = {
        "title": "测试任务",
        "description": "测试任务"
    }
    response = client.post("/tasks", json=test_task_data, headers=auth_headers)
    assert response.status_code == 201, "fixture 创建任务时状态码错误"
    return response.json()

# 测试全部/按状态查询任务
def test_list_tasks_empty(auth_headers):
    response = client.get("/tasks", headers=auth_headers)
    assert response.status_code == 200, "/tasks 接口按状态查询状态码错误"
    assert response.json() == [], "/tasks 接口按状态查询返回值错误"

# 测试创建任务与按ID查询任务
def test_create_and_get_task(auth_headers):
    test_task_data = {
        "title": "测试任务",
        "description": "测试任务"
    }
    response_test_create = client.post("/tasks", json=test_task_data, headers=auth_headers)
    assert response_test_create.status_code == 201, "/tasks 接口创建任务状态码错误"
    assert response_test_create.json()["title"] == test_task_data["title"], "/tasks 接口创建任务返回标题错误"
    assert response_test_create.json()["status"] == "todo", "/tasks 接口创建任务返回状态错误"
    task_id = response_test_create.json()["id"]
    response_get_task = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response_get_task.status_code == 200, "/tasks 接口创建任务返回ID状态码检查错误"
    assert response_get_task.json()["title"] == test_task_data["title"], "/tasks 接口创建任务返回ID检查错误"

# 测试查询不存在ID
def test_get_task_not_found(auth_headers):
    response = client.get("/tasks/9999", headers=auth_headers)
    assert response.status_code == 404, "查询不存在ID时状态码错误"
    assert response.json()["detail"] == "Task not found", "查询不存在ID时 detail 错误"

# 测试创建任务时请求体缺少 title 字段
def test_create_task_missing_title(auth_headers):
    test_task_data = {
        "description": "缺少title字段测试任务"
    }
    response = client.post("/tasks", json=test_task_data, headers=auth_headers)
    assert response.status_code == 422, "缺少title字段测试时状态码错误"

# 测试更新任务
def test_update_task(auth_headers, created_task):
    test_task_data = {
        "title": "更新后测试任务",
        "description": "更新后测试任务",
        "status": "done"
    }
    task_id = created_task["id"]
    response = client.put(f"/tasks/{task_id}", json=test_task_data, headers=auth_headers)
    assert response.status_code == 200, "测试更新任务时状态码错误"
    assert response.json()["title"] == "更新后测试任务", "测试更新任务时返回标题错误"
    assert response.json()["description"] == "更新后测试任务", "测试更新任务时返回描述错误"
    assert response.json()["status"] == "done", "测试更新任务时返回状态错误"
    response_get_task = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response_get_task.status_code == 200, "更新任务后重新查询时状态码错误"
    assert response_get_task.json()["title"] == "更新后测试任务", "更新任务后重新查询返回标题错误"
    assert response_get_task.json()["description"] == "更新后测试任务", "更新任务后重新查询返回描述错误"
    assert response_get_task.json()["status"] == "done", "更新任务后重新查询返回状态错误"

# 测试更新一个不存在的任务
def test_update_task_not_found(auth_headers):
    test_task_data = {
        "title": "更新后测试任务",
        "description": "更新后测试任务",
        "status": "done"
    }
    response = client.put("/tasks/9999", json=test_task_data, headers=auth_headers)
    assert response.status_code == 404, "更新不存在任务时状态码错误"

# 测试删除任务
def test_delete_task(auth_headers, created_task):
    task_id = created_task["id"]
    response = client.delete(f"/tasks/{task_id}", headers=auth_headers)
    assert response.status_code == 200, "删除任务时状态码错误"
    response_get_task = client.get(f"/tasks/{task_id}", headers=auth_headers)
    assert response_get_task.status_code == 404, "删除任务后重新查询时状态码错误"

# 测试删除一个不存在的任务
def test_delete_task_not_found(auth_headers):
    response = client.delete("/tasks/9999", headers=auth_headers)
    assert response.status_code == 404, "删除不存在任务时状态码错误"
    assert response.json()["detail"] == "Task not found", "删除不存在任务时 detail 错误"

# 测试查询筛选特定状态的全部任务
def test_list_tasks_filter_by_status(auth_headers, created_task):
    test_task_data = {
        "title": "测试任务2",
        "description": "测试任务2"
    }
    response_post = client.post("/tasks", json=test_task_data, headers=auth_headers)
    assert response_post.status_code == 201, "筛选测试中创建第二个测试任务时状态码错误"
    test_update_task_data = {
        "title": "测试任务2",
        "description": "测试任务2",
        "status": "done"
    }
    task_id = response_post.json()["id"]
    response_put = client.put(f"/tasks/{task_id}", json=test_update_task_data, headers=auth_headers)
    assert response_put.status_code == 200, "筛选测试中更新第二个测试状态时状态码错误"
    response = client.get("/tasks?status=done", headers=auth_headers)
    assert response.status_code == 200, "查询特定状态全部任务时状态码错误"
    assert len(response.json()) == 1, "查询特定状态全部任务时返回任务数量错误"
    assert response.json()[0]["id"] == response_put.json()["id"], "查询特定状态全部任务时返回任务错误"

# 测试不带 headers 请求 GET /tasks 和 POST /tasks
def test_not_headers():
    response = client.get("/tasks")
    assert response.status_code == 401, "测试不带 headers 请求GET /tasks时状态码错误"
    test_task_data = {
        "title": "测试任务",
        "description": "测试任务"
    }
    response_test_create = client.post("/tasks", json=test_task_data)
    assert response_test_create.status_code == 401, "测试不带 headers 请求POST /tasks时状态码错误"

# 测试列表隔离
def test_list_isolation(created_task):
    response_create = client.post("/users", json={"username": "test2", "password": "345678"})
    assert response_create.status_code == 201, "列表隔离测试中创建用户时状态码错误"
    response_login = client.post("/login", json={"username": "test2", "password": "345678"})
    assert response_login.status_code == 200, "列表隔离测试中用户登录时状态码错误"
    token = response_login.json()["access_token"]
    response = client.get("/tasks", headers={"Authorization": f"Bearer {token}"})
    assert response.json() == [], "列表隔离测试中返回值不是空列表"

# 测试跨用户操作被拒绝
def test_not_allowed_headers(created_task):
    response_create = client.post("/users", json={"username": "test2", "password": "345678"})
    assert response_create.status_code == 201, "跨用户操作测试中创建用户时状态码错误"
    response_login = client.post("/login", json={"username": "test2", "password": "345678"})
    assert response_login.status_code == 200, "跨用户操作测试中用户登录时状态码错误"
    token = response_login.json()["access_token"]
    task_id = created_task["id"]
    response = client.get(f"/tasks/{task_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403, "跨用户测试中 GET 时返回状态码错误"
    test_task_data = {
        "title": "更新后测试任务",
        "description": "更新后测试任务",
        "status": "done"
    }
    response = client.put(f"/tasks/{task_id}", json=test_task_data, headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403, "跨用户测试中 POST 时状态码错误"
    response = client.delete(f"/tasks/{task_id}", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 403, "跨用户测试中 DELETE 时状态码错误"

# 测试分页正常
def test_pagination(auth_headers, created_task):
    test_task_data2 = {
        "title": "测试任务2",
        "description": "测试任务2"
    }
    response2 = client.post("/tasks", json=test_task_data2, headers=auth_headers)
    assert response2.status_code == 201, "分页测试中创建第二个测试任务时状态码错误"
    test_task_data3 = {
        "title": "测试任务3",
        "description": "测试任务3"
    }
    response3 = client.post("/tasks", json=test_task_data3, headers=auth_headers)
    assert response3.status_code == 201, "分页测试中创建第三个测试任务时状态码错误"
    response_page1 = client.get("/tasks?page=1&page_size=2", headers=auth_headers)
    assert response_page1.status_code == 200, "分页测试中查询第1页时状态码错误"
    assert len(response_page1.json()) == 2, "分页测试中查询第1页时返回任务数量错误"
    response_page2 = client.get("/tasks?page=2&page_size=2", headers=auth_headers)
    assert response_page2.status_code == 200, "分页测试中查询第2页时状态码错误"
    assert len(response_page2.json()) == 1, "分页测试中查询第2页时返回任务数量错误"
    page1_ids = [t["id"] for t in response_page1.json()]
    page2_ids = [t["id"] for t in response_page2.json()]
    assert page1_ids == [response3.json()["id"], response2.json()["id"]], "第1页返回顺序或内容错误"
    assert page2_ids == [created_task["id"]], "第2页返回内容错误"

# 测试非法分页参数
def test_not_allowed_pagination(auth_headers, created_task):
    response_page0 = client.get("/tasks?page=0", headers=auth_headers)
    assert response_page0.status_code == 422, "非法分页测试中查询第0页时状态码错误"
    response_page_size101 = client.get("/tasks?page_size=101", headers=auth_headers)
    assert response_page_size101.status_code == 422, "非法分页测试中传入 page_size=101 时状态码错误"