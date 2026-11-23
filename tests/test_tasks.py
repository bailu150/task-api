import pytest
from fastapi.testclient import TestClient
from task_api.main import app

client = TestClient(app)

@pytest.fixture
def created_task():
    test_task_data = {
        "title": "测试任务",
        "description": "测试任务"
    }
    response = client.post("/tasks", json=test_task_data)
    assert response.status_code == 201, "fixture 创建任务时状态码错误"
    return response.json()

# 测试全部/按状态查询任务
def test_list_tasks_empty():
    response = client.get("/tasks")
    assert response.status_code == 200, "/tasks 接口按状态查询状态码错误"
    assert response.json() == [], "/tasks 接口按状态查询返回值错误"

# 测试创建任务与按ID查询任务
def test_create_and_get_task():
    test_task_data = {
        "title": "测试任务",
        "description": "测试任务"
    }
    response_test_create = client.post("/tasks", json=test_task_data)
    assert response_test_create.status_code == 201, "/tasks 接口创建任务状态码错误"
    assert response_test_create.json()["title"] == test_task_data["title"], "/tasks 接口创建任务返回标题错误"
    assert response_test_create.json()["status"] == "todo", "/tasks 接口创建任务返回状态错误"
    task_id = response_test_create.json()["id"]
    response_get_task = client.get(f"/tasks/{task_id}")
    assert response_get_task.status_code == 200, "/tasks 接口创建任务返回ID状态码检查错误"
    assert response_get_task.json()["title"] == test_task_data["title"], "/tasks 接口创建任务返回ID检查错误"

# 测试查询不存在ID
def test_get_task_not_found():
    response = client.get("/tasks/9999")
    assert response.status_code == 404, "查询不存在ID时状态码错误"
    assert response.json()["detail"] == "Task not found", "查询不存在ID时 detail 错误"

# 测试创建任务时请求体缺少 title 字段
def test_create_task_missing_title():
    test_task_data = {
        "description": "缺少title字段测试任务"
    }
    response = client.post("/tasks", json=test_task_data)
    assert response.status_code == 422, "缺少title字段测试时状态码错误"

# 测试更新任务
def test_update_task(created_task):
    test_task_data = {
        "title": "更新后测试任务",
        "description": "更新后测试任务",
        "status": "done"
    }
    task_id = created_task["id"]
    response = client.put(f"/tasks/{task_id}", json=test_task_data)
    assert response.status_code == 200, "测试更新任务时状态码错误"
    assert response.json()["title"] == "更新后测试任务", "测试更新任务时返回标题错误"
    assert response.json()["description"] == "更新后测试任务", "测试更新任务时返回描述错误"
    assert response.json()["status"] == "done", "测试更新任务时返回状态错误"
    response_get_task = client.get(f"/tasks/{task_id}")
    assert response_get_task.status_code == 200, "更新任务后重新查询时状态码错误"
    assert response_get_task.json()["title"] == "更新后测试任务", "更新任务后重新查询返回标题错误"
    assert response_get_task.json()["description"] == "更新后测试任务", "更新任务后重新查询返回描述错误"
    assert response_get_task.json()["status"] == "done", "更新任务后重新查询返回状态错误"

# 测试更新一个不存在的任务
def test_update_task_not_found():
    test_task_data = {
        "title": "更新后测试任务",
        "description": "更新后测试任务",
        "status": "done"
    }
    response = client.put("/tasks/9999", json=test_task_data)
    assert response.status_code == 404, "更新不存在任务时状态码错误"

# 测试删除任务
def test_delete_task(created_task):
    task_id = created_task["id"]
    response = client.delete(f"/tasks/{task_id}")
    assert response.status_code == 200, "删除任务时状态码错误"
    response_get_task = client.get(f"/tasks/{task_id}")
    assert response_get_task.status_code == 404, "删除任务后重新查询时状态码错误"

# 测试删除一个不存在的任务
def test_delete_task_not_found():
    response = client.delete("/tasks/9999")
    assert response.status_code == 404, "删除不存在任务时状态码错误"
    assert response.json()["detail"] == "Task not found", "删除不存在任务时 detail 错误"

# 测试查询筛选特定状态的全部任务
def test_list_tasks_filter_by_status(created_task):
    test_task_data = {
        "title": "测试任务2",
        "description": "测试任务2"
    }
    response_post = client.post("/tasks", json=test_task_data)
    assert response_post.status_code == 201, "筛选测试中创建第二个测试任务时状态码错误"
    test_update_task_data = {
        "title": "测试任务2",
        "description": "测试任务2",
        "status": "done"
    }
    task_id = response_post.json()["id"]
    response_put = client.put(f"/tasks/{task_id}", json=test_update_task_data)
    assert response_put.status_code == 200, "筛选测试中更新第二个测试状态时状态码错误"
    response = client.get("/tasks?status=done")
    assert response.status_code == 200, "查询特定状态全部任务时状态码错误"
    assert len(response.json()) == 1, "查询特定状态全部任务时返回任务数量错误"
    assert response.json()[0]["id"] == response_put.json()["id"], "查询特定状态全部任务时返回任务错误"
