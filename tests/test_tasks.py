from fastapi.testclient import TestClient
from task_api.main import app

client = TestClient(app)

def test_list_tasks_empty():
    response = client.get("/tasks")
    assert response.status_code == 200, "/tasks 接口按状态查询状态码错误"
    assert response.json() == [], "/tasks 接口按状态查询返回值错误"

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