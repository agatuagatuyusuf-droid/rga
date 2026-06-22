# macOS 兼容性报告

## 概述

Hermes Knowledge Gateway 是一个基于 FastAPI 的纯 Python Web 应用，本身**不包含任何 Windows 专属代码**。这意味着 macOS 兼容性天生良好。

本报告记录了对该项目的 macOS 兼容性审计结果。

---

## 1. Windows-only 依赖列表

**无。** 原 `requirements.txt` 中的所有依赖都是跨平台的：

- fastapi
- uvicorn
- sqlalchemy
- psycopg2-binary
- alembic
- redis
- httpx
- pydantic / pydantic-settings
- python-dotenv
- python-json-logger
- tenacity
- pytest / pytest-asyncio / pytest-cov

## 2. macOS 可用依赖列表

同等依赖已移入 `requirements-mac.txt`，完全兼容 macOS。

## 3. 被拆分为 optional 的依赖

以下依赖不是启动必需，已放入 `requirements-optional.txt`：

| 依赖 | 说明 | 拆分原因 |
|------|------|----------|
| aiosqlite | SQLite 异步支持 | 可选存储后端 |
| asyncpg | 异步 PostgreSQL | 性能优化，非必需 |
| python-docx | Word 文档解析 | 功能扩展，非必需 |
| PyPDF2 | PDF 文档解析 | 功能扩展，非必需 |

## 4. 被禁用的功能

本项目中**没有任何功能被禁用**。所有功能在 macOS 上均可正常工作。

如果将来引入以下功能，需要注意：

| 功能 | 状态 | 说明 |
|------|------|------|
| Windows COM 自动化 | N/A | 本项目不依赖 COM |
| Win32 桌面自动化 | N/A | 本项目不涉及桌面自动化 |
| 微信 Windows 桥接 | N/A | 本项目不包含微信桥接 |
| keyboard 全局键盘监听 | N/A | 本项目是 Web 服务 |

## 5. 已兼容的功能

| 功能 | macOS | 说明 |
|------|-------|------|
| FastAPI Web 服务 | ✅ | 原生支持 |
| 健康检查 /health | ✅ | 不需要数据库 |
| 首页 / | ✅ | 静态信息 |
| API 文档 /docs | ✅ | FastAPI 自动生成 |
| 聊天 API | ✅ | 依赖外部模型 API |
| RAGFlow 集成 | ✅ | 纯 HTTP 调用 |
| PostgreSQL 数据库 | ✅ | psycopg2-binary 跨平台 |
| Redis 缓存 | ✅ | redis-py 跨平台 |
| 上下文管理 | ✅ | 纯 Python 逻辑 |
| 会话摘要 | ✅ | 纯 Python 逻辑 |
| Docker 部署 | ✅ | macOS Docker Desktop |

## 6. 平台兼容层

新增 `core/platform/runtime.py` 提供：

| 函数 | 说明 |
|------|------|
| `is_windows()` | 检测是否为 Windows |
| `is_macos()` | 检测是否为 macOS |
| `is_linux()` | 检测是否为 Linux |
| `current_platform()` | 返回当前平台名 |
| `safe_import()` | 安全导入，失败返回 None |
| `windows_only()` | 装饰器标记 Windows-only 函数 |
| `feature_unavailable_message()` | 功能不可用时显示提示 |

## 7. 风险和后续建议

### 当前风险

- **无已知风险**。项目代码完全跨平台。

### 后续建议

1. **CI/CD**：建议在 GitHub Actions 中添加 macOS 和 Linux 测试。
2. **数据库**：对于本地开发，可考虑添加 SQLite 支持作为 PostgreSQL 的轻量替代。
3. **Docker**：macOS 用户可以使用 Docker Desktop 或 OrbStack 来运行 PostgreSQL 和 Redis。
4. **测试**：建议在所有平台上运行 `pytest` 确保兼容性。
