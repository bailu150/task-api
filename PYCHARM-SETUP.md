# PyCharm 配置指南 - Task API 项目

**项目路径**：`D:\AIstudy\projects\01-task-api`

---

## ✅ 已完成的初始化

- ✅ 项目目录已创建
- ✅ Git 仓库已初始化
- ✅ uv 项目配置完成（pyproject.toml）
- ✅ .gitignore 已生成

---

## 🎯 第一步：在 PyCharm 中打开项目

### 方法1：从 PyCharm 启动
1. 打开 PyCharm
2. 选择 **File** → **Open**
3. 导航到 `D:\AIstudy\projects\01-task-api`
4. 点击 **OK**

### 方法2：从文件夹打开
1. 在文件管理器中打开 `D:\AIstudy\projects\01-task-api`
2. 右键点击文件夹 → **用 PyCharm 打开**（如果有这个选项）

---

## 🐍 第二步：配置 Python 解释器（使用 uv）

### ⚠️ 重要：PyCharm 目前对 uv 的原生支持有限

有两种方案：

### 方案A：使用 uv 创建的虚拟环境（推荐）

1. **先用命令行创建虚拟环境**：
   ```bash
   cd D:\AIstudy\projects\01-task-api
   uv venv
   ```
   这会在项目目录创建 `.venv` 文件夹

2. **在 PyCharm 中配置解释器**：
   - 打开 PyCharm 设置：`File` → `Settings`（Windows）或 `PyCharm` → `Preferences`（Mac）
   - 导航到：`Project: 01-task-api` → `Python Interpreter`
   - 点击右上角的齿轮图标 ⚙️ → `Add Interpreter` → `Add Local Interpreter`
   - 选择 `Existing Environment`
   - 点击 `...` 浏览按钮
   - 导航到：`D:\AIstudy\projects\01-task-api\.venv\Scripts\python.exe`
   - 点击 **OK**

3. **验证配置**：
   - 底部状态栏应该显示：`Python 3.xx (.venv)`
   - 在 Terminal 面板应该自动激活虚拟环境（前面有 `(.venv)` 标记）

### 方案B：使用 uv run（命令行方式，适合高级用户）

如果你习惯用命令行：
- PyCharm 中不配置虚拟环境
- 所有命令都通过 `uv run python xxx.py` 或 `uv run fastapi dev` 执行
- **缺点**：失去 PyCharm 的代码补全和调试功能

**结论**：建议使用方案A，获得最佳开发体验。

---

## 📦 第三步：安装依赖

### 使用 uv 安装 FastAPI 和相关包

在 PyCharm 底部的 **Terminal** 面板中运行：

```bash
# 安装 FastAPI 和 Uvicorn（开发服务器）
uv add fastapi uvicorn[standard]

# 安装开发工具（可选但推荐）
uv add --dev pytest pytest-asyncio httpx ruff
```

**解释**：
- `fastapi`：Web 框架
- `uvicorn[standard]`：ASGI 服务器
- `pytest`：测试框架
- `ruff`：代码格式化和 lint 工具

---

## 📁 第四步：项目结构配置

### 推荐的目录结构

```
01-task-api/
├── .venv/              # 虚拟环境（自动生成，不要提交）
├── .git/               # Git 仓库
├── src/
│   └── 01_task_api/    # 你的代码放这里（uv 自动生成）
│       ├── __init__.py
│       └── main.py     # 我们会把代码写在这里
├── tests/              # 测试文件（需要手动创建）
│   └── __init__.py
├── .gitignore          # Git 忽略文件
├── .python-version     # Python 版本
├── pyproject.toml      # 项目配置
└── README.md
```

### 创建测试目录

在 Terminal 中运行：
```bash
mkdir tests
touch tests/__init__.py
```

或在 PyCharm 中：
1. 右键项目根目录 → **New** → **Directory**
2. 输入 `tests`
3. 右键 `tests` → **New** → **Python File** → 输入 `__init__.py`

---

## ⚙️ 第五步：PyCharm 其他配置

### 1. Git 集成（自动检测）

PyCharm 应该自动检测到 Git 仓库。验证方法：
- 菜单栏应该有 **Git** 菜单
- 底部状态栏右侧显示当前分支（通常是 `main` 或 `master`）

### 2. 代码风格配置

**Settings** → **Editor** → **Code Style** → **Python**：
- **Tab size**: 4
- **Indent**: 4
- **Use tab character**: ❌（取消勾选，使用空格）

### 3. 启用 Ruff（推荐）

如果安装了 `ruff`：
- **Settings** → **Tools** → **External Tools**
- 或者安装 PyCharm 插件：**Settings** → **Plugins** → 搜索 "Ruff"

### 4. 运行配置

后续我们会配置 FastAPI 的运行方式，现在不用管。

---

## 🚀 第六步：验证配置

### 创建第一个文件测试

1. 打开 `src/01_task_api/main.py`
2. 删除默认代码，写入：

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello World"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

3. 右键代码 → **Run 'main'** 或点击绿色播放按钮 ▶️

4. 浏览器访问：http://localhost:8000
   - 应该看到 `{"message":"Hello World"}`

5. 访问自动生成的 API 文档：http://localhost:8000/docs
   - 应该看到 Swagger UI 界面

**如果成功显示，说明配置完成！🎉**

---

## 🔧 常见问题

### Q1: PyCharm 提示 "No Python interpreter selected"
**解决**：按照第二步重新配置解释器。

### Q2: 虚拟环境没有自动激活
**解决**：
- 关闭 PyCharm
- 删除 `.idea` 文件夹（PyCharm 配置缓存）
- 重新打开项目

### Q3: import fastapi 显示红色波浪线
**解决**：
1. 确保已运行 `uv add fastapi`
2. 确保解释器配置正确
3. 点击 **File** → **Invalidate Caches / Restart**

### Q4: 想换一个位置创建项目可以吗？
**回答**：完全可以！`D:\AIstudy\projects\` 只是建议，你可以：
- `D:\Code\python-projects\`
- `C:\Users\你的用户名\Projects\`
- 任何你喜欢的位置

**注意事项**：
- ❌ 避免路径中有中文或空格（可能导致兼容性问题）
- ✅ 使用英文路径，用 `-` 或 `_` 分隔单词

---

## 📝 下一步

配置完成后，你可以：

1. **学习 Python 必备知识**：参考 `fastapi-python-prerequisites.md`
2. **开始 FastAPI 教程**：黑马课程或官方文档
3. **开始第一个项目**：任务管理 API

---

## 💡 提示

- **PyCharm Terminal** 比 Windows CMD 更好用，建议在 PyCharm 里操作
- 所有 `uv` 命令都在项目目录下运行
- Git 提交前记得查看 `.gitignore`，确保不会提交 `.venv/` 目录
- 遇到问题先看 PyCharm 右下角的提示，通常会给出解决方案

---

**现在你可以开始愉快地使用 PyCharm + uv 开发 FastAPI 项目了！**
