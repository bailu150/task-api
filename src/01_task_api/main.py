from fastapi import FastAPI, HTTPException
from pydantic import BaseModel


app = FastAPI(title="Task Management API", version="0.1.0")

tasks = {
    1: {
        "id": 1,
        "title": "实现用户注册接口",
        "description": "POST /api/auth/register，支持用户名、邮箱、密码注册，密码需要 bcrypt 加密存储",
        "status": "done"
    },
    2: {
        "id": 2,
        "title": "修复支付接口超时问题",
        "description": "生产环境反馈订单支付接口偶发超时，需要排查数据库慢查询并添加索引",
        "status": "in_progress"
    },
    3: {
        "id": 3,
        "title": "优化商品列表查询性能",
        "description": "首页商品列表接口响应时间超过 2 秒，需要添加 Redis 缓存和数据库查询优化",
        "status": "todo"
    },
    4: {
        "id": 4,
        "title": "编写订单模块单元测试",
        "description": "订单创建、取消、退款等核心流程缺少测试覆盖，目标覆盖率达到 80%",
        "status": "todo"
    }
}

next_id = 5

@app.get("/")
def read_root():
    """根路径，返回欢迎信息"""
    return {"message": "Welcome to Task API", "status": "running"}


@app.get("/health")
def health_check():
    """健康检查接口"""
    return {"status": "healthy"}

# 查询特定状态的全部任务
@app.get("/tasks")
def list_tasks(status: str | None = None):
    res = []
    if status:
        for i in tasks:
            if tasks[i]["status"] == status:
                res.append(tasks[i])
        return res
    else:
        return list(tasks.values())

# 删除一个现有任务
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id in tasks:
        del tasks[task_id]
        return "deletion successful"
    else:
        raise HTTPException(status_code=404, detail="Task not found")

# 通过id查找任务
@app.get("/tasks/{task_id}")
def return_task(task_id: int):
    if task_id in tasks:
        return tasks[task_id]
    else:
        raise HTTPException(status_code=404, detail="Task not found")

# 创建新任务
class TaskCreate(BaseModel):
    title: str
    description: str | None = None

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    global next_id
    res = {"id": next_id, "title": task.title, "description": task.description, "status":"todo"}
    tasks[next_id] = res
    next_id = next_id + 1
    return res

# 更新现有任务
class TaskUpdate(BaseModel):
    title: str
    description: str | None
    status: str

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    if task_id in tasks:
        tasks[task_id]["title"] = task.title
        tasks[task_id]["description"] = task.description
        tasks[task_id]["status"] = task.status
        return tasks[task_id]
    else:
        raise HTTPException(status_code=404, detail="Task not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
