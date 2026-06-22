# Hermes Knowledge Gateway - macOS 运行手册

小白级操作指南，帮助你在 Mac 上本地运行 Hermes Knowledge Gateway。

---

## 1. 安装 Git

```bash
# 检查是否已安装
git --version

# 如果没安装，先安装 Xcode Command Line Tools：
xcode-select --install
```

## 2. 安装 Python 3.12

**方法一：Homebrew（推荐）**

```bash
# 先安装 Homebrew（如果没装）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装 Python 3.12
brew install python@3.12

# 验证
python3.12 --version
```

**方法二：官网下载**

前往 https://www.python.org/downloads/ 下载 Python 3.12 安装包并安装。

## 3. 克隆项目

```bash
# 进入到你想放项目的目录（比如 ~/Documents）
cd ~/Documents

# 克隆仓库
git clone <你的仓库地址>
cd hermes-knowledge-gateway
```

## 4. 执行一键安装脚本

```bash
# 给脚本执行权限（只需一次）
chmod +x scripts/setup_mac.sh

# 执行安装
./scripts/setup_mac.sh
```

这个脚本会自动：
- 检查 Python 版本
- 创建虚拟环境 `.venv`
- 安装所有依赖
- 从 `.env.example` 创建 `.env` 文件（如果不存在）
- 创建 `data/` 和 `logs/` 目录

## 5. 配置环境变量

编辑 `.env` 文件：

```bash
# 用文本编辑器打开
open -e .env
```

关键配置项：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | 数据库连接地址 | `postgresql://hermes:hermes@localhost:5432/hermes_gateway` |
| `REDIS_URL` | Redis 连接地址 | `redis://localhost:6379/0` |
| `RAGFLOW_BASE_URL` | RAGFlow 地址（可选） | `http://localhost:9380` |
| `MODEL_BASE_URL` | 模型 API 地址（可选） | `http://localhost:8001/v1` |
| `HOST` | 监听地址 | `127.0.0.1` |
| `PORT` | 监听端口 | `8000` |

> **提示**：如果没有 PostgreSQL，服务仍可启动，但数据库功能不可用。
> **提示**：RAGFlow 和模型 API 不是必须的，服务可以在没有它们的情况下启动。

## 6. 启动服务

```bash
# 默认端口 8000
./scripts/start_mac.sh

# 或者指定端口
./scripts/start_mac.sh 8080
```

## 7. 访问服务

打开浏览器访问：

- **首页**：http://127.0.0.1:8000
- **API 文档**：http://127.0.0.1:8000/docs
- **健康检查**：http://127.0.0.1:8000/health

看到 JSON 响应说明服务运行正常。

## 8. 停止服务

在终端按 `Ctrl + C` 即可停止。

## 9. 常见错误处理

### "Python 3 未安装"

```bash
# 安装 Python 3.12
brew install python@3.12
```

### "端口已被占用"

```bash
# 查看谁占用了端口
lsof -i :8000

# 使用其他端口启动
./scripts/start_mac.sh 8080
```

### "数据库连接失败"

日志中会出现 `Database initialization deferred`，这是正常的。服务可以在没有数据库的情况下启动，只是数据库相关的 API 不可用。

### "ModuleNotFoundError"

```bash
# 重新安装依赖
source .venv/bin/activate
pip install -r requirements-mac.txt
```

### "Permission denied"

```bash
# 给脚本加执行权限
chmod +x scripts/*.sh
```

## 10. 验证安装

```bash
# 运行检查脚本
./scripts/check_mac.sh

# 完整检查（包含启动服务测试）
./scripts/check_mac.sh --full
```
