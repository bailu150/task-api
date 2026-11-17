# Task Management API

第一个 FastAPI 学习项目 - 任务管理 API

## 项目信息

- **技术栈**: FastAPI + Python 3.13
- **包管理**: uv
- **目标**: 学习 FastAPI 基础用法

## 快速开始

### 1. 激活虚拟环境

**Windows:**
```bash
.venv\Scripts\activate
```

**Mac/Linux:**
```bash
source .venv/bin/activate
```

### 2. 运行项目

```bash
# 方法1: 通过 uv 运行（推荐，无需先激活虚拟环境）
uv run uvicorn 01_task_api.main:app --reload

# 方法2: 激活虚拟环境后运行
uvicorn 01_task_api.main:app --reload
```

> 不要用 `python src/01_task_api/main.py` 直接运行：`main.py` 使用相对导入（`from .database import engine`），
> 只有作为 `01_task_api` 包的模块被 uvicorn 导入时才能正常工作。停止服务按 `Ctrl + C`。

### 3. 访问 API

- **API 根路径**: http://localhost:8000
- **自动文档 (Swagger)**: http://localhost:8000/docs
- **备用文档 (ReDoc)**: http://localhost:8000/redoc
- **健康检查**: http://localhost:8000/health

## 项目结构

```
01-task-api/
├── src/
│   └── 01_task_api/
│       ├── __init__.py
│       └── main.py          # FastAPI 应用入口
├── tests/                   # 测试文件
│   └── __init__.py
├── .venv/                   # 虚拟环境（不提交到 Git）
├── pyproject.toml          # 项目配置和依赖
├── .gitignore
├── PYCHARM-SETUP.md        # PyCharm 配置指南
└── README.md
```

## 开发指南

### 安装新依赖

```bash
# 安装运行依赖
uv add package-name

# 安装开发依赖
uv add --dev package-name
```

### 运行测试

```bash
uv run pytest
```

### 代码格式化

```bash
uv run ruff check .
uv run ruff format .
```

## 学习资源

- FastAPI 官方文档: https://fastapi.tiangolo.com/zh/
- 项目学习计划: `../../2028-job-oriented-learning-plan.md`
- Python 必备知识: `../../fastapi-python-prerequisites.md`

## 开发进度

- [x] 项目初始化
- [x] 安装 FastAPI 和 Uvicorn
- [x] 创建基础路由
- [x] 添加内存版任务 CRUD 接口（已手动验证）
- [ ] 数据库集成
- [ ] 用户认证
