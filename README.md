# Task Management API

一个基于 **FastAPI + PostgreSQL + SQLAlchemy 2.x** 的任务管理后端 API 项目，涵盖用户注册与登录、JWT 身份认证、跨用户数据隔离、任务筛选与分页、Alembic 数据库迁移、独立测试库自动化测试以及 Docker Compose 容器化部署。

## 核心功能

- **用户与鉴权**
  - 用户注册（`POST /users`）：`bcrypt` 加盐哈希存储密码，用户名唯一约束冲突返回 `409`
  - 用户登录（`POST /login`）：校验密码并签发带过期时间的 `HS256` JWT
  - 当前用户信息（`GET /users/me`）：通过 `Authorization: Bearer <token>` 校验身份
- **任务管理（全部受登录保护）**
  - 任务增删改查（`POST/GET/PUT/DELETE /tasks`）
  - **跨用户数据隔离**：列表仅返回当前用户的任务，访问/修改/删除他人任务返回 `403`
  - **状态筛选、稳定倒序与分页**：支持 `status`、`page`、`page_size` 查询参数与范围校验（`422`）
- **工程实践**
  - `pydantic-settings` 集中管理配置（支持 `.env` 与系统环境变量覆盖），提供 `.env.example` 模板
  - `Alembic` 管理数据库表结构演进（含外键、时区感知时间戳与非空约束迁移）
  - `pytest` + `TestClient` + 独立测试库（`task_api_test`），每个用例前后自动重建表隔离数据（32 个用例）
  - `Dockerfile` + `compose.yaml` 一键编排 API 与 PostgreSQL 服务

## 技术栈

- **Web 框架**：FastAPI、Pydantic、Uvicorn
- **数据库与迁移**：PostgreSQL、SQLAlchemy 2.x、Psycopg 3、Alembic
- **安全与配置**：PyJWT、bcrypt、pydantic-settings
- **测试与工具**：pytest、httpx、uv、Ruff、Docker / Docker Compose

## 项目结构

```text
01-task-api/
├── src/
│   └── task_api/
│       ├── __init__.py
│       ├── config.py        # 统一环境变量配置（pydantic-settings）
│       ├── database.py      # SQLAlchemy Engine 与 get_session 依赖
│       ├── models.py        # ORM 模型（User、Task 及外键关系）
│       ├── security.py      # bcrypt 密码哈希与 JWT 签发/解析
│       └── main.py          # FastAPI 应用、鉴权依赖与全部路由
├── migrations/              # Alembic 数据库迁移配置与版本脚本
├── tests/
│   ├── conftest.py          # 独立测试库隔离与 dependency_overrides
│   ├── test_basic.py        # 根路径与健康检查测试
│   ├── test_security.py     # 密码哈希与 JWT 单元测试
│   ├── test_users.py        # 注册、登录与 /users/me 接口测试
│   └── test_tasks.py        # 任务 CRUD、鉴权、跨用户隔离与分页测试
├── .env.example             # 环境变量模板（无真实密钥）
├── .dockerignore
├── Dockerfile
├── compose.yaml             # FastAPI + PostgreSQL 容器编排
├── alembic.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## 快速开始

### 方式一：Docker Compose 一键启动（推荐）

确保已安装 Docker 与 Docker Compose，在项目根目录执行：

```bash
docker compose up --build
```

启动流程会自动等待 PostgreSQL 就绪、执行 `alembic upgrade head` 建表，并在 `8000` 端口启动 FastAPI 服务。

- **Swagger 交互文档**：http://localhost:8000/docs
- **健康检查**：http://localhost:8000/health
- **停止服务**：`Ctrl + C` 或 `docker compose down`

### 方式二：本地开发环境运行

**前置要求**：Python 3.13+、[uv](https://docs.astral.sh/uv/)、本地运行的 PostgreSQL 服务。

1. **安装依赖**
   ```bash
   uv sync
   ```

2. **配置环境变量**
   复制 `.env.example` 为 `.env`，并填入本地 PostgreSQL 连接信息与随机 `SECRET_KEY`（至少 32 位）：
   ```bash
   cp .env.example .env
   ```

3. **准备数据库并执行迁移**
   在本地 PostgreSQL 中创建开发库（如 `task_api_dev`）和测试库（如 `task_api_test`），然后执行：
   ```bash
   uv run alembic upgrade head
   ```

4. **启动服务**
   ```bash
   uv run uvicorn task_api.main:app --reload
   ```

> 不要使用 `python src/task_api/main.py` 直接运行：`main.py` 使用包内相对导入，需作为 `task_api` 包由 uvicorn 加载。

## 运行测试与代码检查

运行测试前请确保本地 PostgreSQL 已启动，且 `.env` 中的 `TEST_DATABASE_URL` 指向以 `_test` 结尾的独立测试库：

```bash
# 运行全部自动化测试
uv run pytest -v

# 检查代码风格
uv run ruff check src tests
```

## 核心 API 一览

| 方法 | 路径 | 需要认证 | 说明 |
|------|------|----------|------|
| `GET` | `/` | 否 | 根路径欢迎信息 |
| `GET` | `/health` | 否 | 健康检查 |
| `POST` | `/users` | 否 | 注册新用户（返回 `201`，重复用户名返回 `409`） |
| `POST` | `/login` | 否 | 登录并获取 Bearer JWT（失败返回 `401`） |
| `GET` | `/users/me` | 是 | 获取当前登录用户信息 |
| `POST` | `/tasks` | 是 | 创建任务并绑定到当前用户（返回 `201`） |
| `GET` | `/tasks` | 是 | 获取当前用户任务列表，支持 `status`、`page`、`page_size` |
| `GET` | `/tasks/{task_id}` | 是 | 获取单条任务（不存在 `404`，非本人 `403`） |
| `PUT` | `/tasks/{task_id}` | 是 | 更新单条任务（不存在 `404`，非本人 `403`） |
| `DELETE` | `/tasks/{task_id}` | 是 | 删除单条任务（不存在 `404`，非本人 `403`） |
