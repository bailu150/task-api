from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from .database import engine
from .models import Task

app = FastAPI(title="Task Management API", version="0.1.0")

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
    with Session(engine) as session:
        if status:
            task_objs = session.scalars(select(Task).where(Task.status == status)).all()
        else:
            task_objs = session.scalars(select(Task)).all()
        # 将Task对象转化为字典
        res = []
        for t in task_objs:
            res.append({
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "status": t.status,
                "created_at": t.created_at
            })
        return res

# 删除一个现有任务
@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    with Session(engine) as session:
        db_task = session.get(Task, task_id)
        if db_task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        session.delete(db_task)
        session.commit()
        return {"message": "删除成功"}

# 通过id查找任务
@app.get("/tasks/{task_id}")
def return_task(task_id: int):
    with Session(engine) as session:
        task = session.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at
        }

# 创建新任务
class TaskCreate(BaseModel):
    title: str
    description: str | None = None

@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    with Session(engine) as session:
        new_task = Task(title=task.title, description=task.description)
        session.add(new_task)
        session.commit()
        return {
            "id": new_task.id,
            "title": new_task.title,
            "description": new_task.description,
            "status": new_task.status,
            "created_at": new_task.created_at
        }

# 更新现有任务
class TaskUpdate(BaseModel):
    title: str
    description: str | None
    status: str

@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskUpdate):
    with Session(engine) as session:
        db_task = session.get(Task, task_id)
        if db_task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        db_task.title = task.title
        db_task.description = task.description
        db_task.status = task.status
        session.commit()
        return {
            "id": db_task.id,
            "title": db_task.title,
            "description": db_task.description,
            "status": db_task.status,
            "created_at": db_task.created_at
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
