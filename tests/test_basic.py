from fastapi.testclient import TestClient

from task_api.main import app

client = TestClient(app)


def test_root_returns_welcome():
    res1 = client.get("/")
    assert res1.status_code == 200, "根目录状态码错误"
    assert res1.json() == {"message": "Welcome to Task API", "status": "running"}, "根目录返回值错误"

def test_health_returns_healthy():
    res2 = client.get("/health")
    assert res2.status_code == 200, "health接口状态码错误"
    assert res2.json() == {"status": "healthy"}, "health接口返回值错误"