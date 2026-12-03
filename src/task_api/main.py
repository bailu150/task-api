from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import get_session
from .models import Task, User
from .security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

app = FastAPI(title="Task Management API", version="0.1.0")

# 从请求头提取 Bearer Token 的依赖工具
bearer_scheme = HTTPBearer(auto_error=False) # 无请求头时不让 FastAPI 自动抛错

# 鉴权依赖，获取当前登录用户
def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
        session: Session = Depends(get_session)
) -> User:
    # 没带 Token
    if credentials is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    # 解析并验证 Token
    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    # 确认数据库中该用户存在
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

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
def list_tasks(
        status: str | None = None,
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    # 构造基础查询：只查当前登录用户的任务
    stmt = select(Task).where(Task.user_id == current_user.id)

    if status:
        stmt = stmt.where(Task.status == status)

    offset = (page - 1) * page_size #计算跳过多少条
    task_objs = session.scalars(
        stmt.order_by(Task.created_at.desc(), Task.id.desc())
        .offset(offset)
        .limit(page_size)
    ).all()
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
def delete_task(
        task_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    db_task = session.get(Task, task_id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if db_task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to access this task")
    session.delete(db_task)
    session.commit()
    return {"message": "删除成功"}

# 通过id查找任务
@app.get("/tasks/{task_id}")
def return_task(
        task_id: int,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to access this task")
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
def create_task(
        task: TaskCreate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    new_task = Task(title=task.title, description=task.description, user_id=current_user.id)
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
def update_task(
        task_id: int,
        task: TaskUpdate,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    db_task = session.get(Task, task_id)
    if db_task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    if db_task.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to access this task")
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

# 注册用户
class UserCreate(BaseModel):
    username: str
    password: str

@app.post("/users", status_code=201)
def create_user(user: UserCreate, session: Session = Depends(get_session)):
    new_user = User(username=user.username, hashed_password=hash_password(user.password))
    session.add(new_user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="User already exists")
    return {
        "id": new_user.id,
        "username": new_user.username,
        "created_at": new_user.created_at
    }

# 用户登录
class UserLogin(BaseModel):
    username: str
    password: str

@app.post("/login")
def login_user(login_data: UserLogin, session: Session = Depends(get_session)):
    user = session.scalars(select(User).where(User.username == login_data.username)).first()
    # 用户不存在或密码不匹配时，都返回401
    if user is None or not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}

# 获取当前登录信息
@app.get("/users/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "created_at": current_user.created_at,
    }