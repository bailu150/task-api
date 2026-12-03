# 基础镜像：自带 Python 3.13 和 uv 的精简 Linux
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim

# 设置容器内工作目录
WORKDIR /app

# 先只拷贝依赖清单并安装第三方依赖（利用 Docker 层缓存加速后续构建）
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# 再拷贝项目源码、Alembic 配置和 README，并安装本项目包
COPY README.md alembic.ini ./
COPY src ./src
COPY migrations ./migrations
RUN uv sync --frozen --no-dev

# 声明容器监听 8000 端口
EXPOSE 8000

# 启动容器时：先执行 Alembic 迁移建表，再启动 FastAPI
CMD ["sh", "-c", "uv run alembic upgrade head && uv run uvicorn task_api.main:app --host 0.0.0.0 --port 8000"]