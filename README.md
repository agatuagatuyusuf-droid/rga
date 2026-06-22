# Hermes Knowledge Gateway

企业级知识库网关，连接 Hermes（企业通信/协作平台）、RAGFlow（知识库引擎）和本地大语言模型（如 Qwen 27B），为企业员工提供安全、可靠、上下文感知的智能问答服务。

## 系统架构

```
员工
  │
  ▼
Hermes (已部署)
  │
  ▼
Hermes Knowledge Gateway (本系统)
  │
  ├── PostgreSQL (企业/员工/权限/会话数据)
  ├── Redis (缓存/队列)
  │
  ├── RAGFlow (文档解析/向量化/检索)
  │
  └── Local LLM (OpenAI-compatible API, e.g. Qwen 27B)
```

## 快速启动

### 前提条件

- Docker 和 Docker Compose
- RAGFlow 服务（已部署或外部可达）
- 本地大模型（OpenAI-compatible API）

### 1. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入实际配置
```

关键配置项：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | PostgreSQL 连接串 | `postgresql://hermes:hermes@postgres:5432/hermes_gateway` |
| `REDIS_URL` | Redis 连接串 | `redis://redis:6379/0` |
| `RAGFLOW_BASE_URL` | RAGFlow 服务地址 | `http://ragflow:9380` |
| `RAGFLOW_API_KEY` | RAGFlow API 密钥 | （必填） |
| `MODEL_BASE_URL` | 本地模型 API 地址 | `http://localhost:8001/v1` |
| `MODEL_NAME` | 模型名称 | `qwen-27b-chat` |
| `MAX_CONTEXT_TOKENS` | 最大上下文 Token 数 | `8192` |

### 2. 启动服务

```bash
docker compose up -d
```

服务将在 `http://localhost:8000` 启动。

### 3. 验证部署

```bash
# 健康检查
curl http://localhost:8000/health

# 数据库检查
curl http://localhost:8000/health/db
```

## Hermes 如何调用

Hermes 调用 Gateway 的 POST `/api/v1/chat` 接口：

```bash
curl -X POST http://localhost:8000/api/v1/chat \
  -H "Content-Type: application/json" \
  -d '{
    "tenant_id": "company_001",
    "user_id": "user_001",
    "session_id": "session_001",
    "message": "公司的报销流程是什么？"
  }'
```

响应示例：

```json
{
  "answer": "根据知识库中的《报销制度》，员工需要先提交报销单和发票...",
  "sources": [
    {
      "title": "报销制度.pdf",
      "page": 3,
      "chunk_id": "chunk_xxx"
    }
  ],
  "session_id": "session_001",
  "trace_id": "trace_xxx"
}
```

## RAGFlow 配置

1. 部署 RAGFlow 后，创建数据集（Dataset）
2. 在 RAGFlow 中上传文档并解析
3. 在 Gateway 管理后台创建知识库映射，关联 RAGFlow 数据集 ID
4. 配置员工角色的权限，关联知识库

## 本地模型配置

支持任何 OpenAI-compatible API：

- vLLM: `http://localhost:8000/v1`
- Ollama: `http://localhost:11434/v1`
- LM Studio: `http://localhost:1234/v1`
- 本地 Qwen: 通过 vLLM 或 LMDeploy 部署

配置示例 (`.env`)：

```
MODEL_BASE_URL=http://localhost:8001/v1
MODEL_API_KEY=
MODEL_NAME=qwen-27b-chat
MODEL_TIMEOUT=120
```

## 管理 API

### 企业管理

```bash
# 创建企业
curl -X POST http://localhost:8000/api/v1/admin/tenants \
  -H "Content-Type: application/json" \
  -d '{"tenant_id": "company_001", "name": "示例企业"}'
```

### 员工管理

```bash
# 创建员工
curl -X POST http://localhost:8000/api/v1/admin/users \
  -H "Content-Type: application/json" \
  -d '{"user_id": "user_001", "tenant_id": "company_001", "name": "张三", "department_id": "dept_001", "role_id": "role_001"}'
```

### 知识库管理

```bash
# 创建知识库映射
curl -X POST http://localhost:8000/api/v1/admin/knowledge/bases \
  -H "Content-Type: application/json" \
  -d '{"kb_id": "kb_001", "tenant_id": "company_001", "name": "公司制度", "ragflow_dataset_id": "dataset_xxx"}'
```

## 上下文防降智策略

Gateway 实现了多层上下文管理机制，防止长对话导致模型降智：

1. **预算分配**：按比例分配 system/identity/summary/messages/knowledge 的 token 预算
2. **最近N条消息**：默认只保留最近 8 条消息
3. **会话摘要**：超过 12 条消息自动生成摘要
4. **渐进裁剪**：超预算时优先裁剪旧消息，再压缩摘要，最后减少知识
5. **用户问题保护**：用户最新问题永远不会被裁剪

详见 [docs/CONTEXT_POLICY.md](docs/CONTEXT_POLICY.md)

## 项目结构

```
hermes-knowledge-gateway/
├── app/                    # 应用代码
│   ├── main.py            # FastAPI 入口
│   ├── config.py          # 配置管理
│   ├── database.py        # 数据库连接
│   ├── models/            # SQLAlchemy 模型
│   ├── schemas/           # Pydantic 模型
│   ├── services/          # 业务逻辑
│   ├── routers/           # API 路由
│   └── utils/             # 工具函数
├── docs/                  # 文档
├── tests/                 # 测试
├── docker-compose.yml     # Docker 部署
├── Dockerfile             # 镜像构建
└── .env.example           # 环境变量示例
```

## 开发

```bash
# 安装依赖
pip install -r requirements.txt

# 启动开发服务
uvicorn app.main:app --reload --port 8000

# 运行测试
pytest
```

## macOS 部署

Hermes Knowledge Gateway 完全支持 macOS 本机运行（无需 Docker）。

### 前置要求

- Python 3.11+（推荐 3.12）
- pip

### 一键安装（推荐）

```bash
# 1. 运行 macOS 安装脚本
./scripts/setup_mac.sh

# 2. 启动服务
./scripts/start_mac.sh

# 3. 打开浏览器访问
open http://127.0.0.1:8000
```

### macOS 快速命令

```bash
# 设置（首次运行）
./scripts/setup_mac.sh

# 启动（之后每次运行）
./scripts/start_mac.sh

# 启动自定义端口
./scripts/start_mac.sh 8080

# 检查环境
./scripts/check_mac.sh
```

### macOS 环境检查

```bash
# 检查所有前置条件
./scripts/check_mac.sh

# 完整检查（包含启动服务验证）
./scripts/check_mac.sh --full
```

### 平台能力差异

| 功能 | Docker | macOS 本机 | Windows |
|------|--------|------------|---------|
| Web 服务 | ✅ | ✅ | ✅ |
| 健康检查 | ✅ | ✅ | ✅ |
| 聊天 API | ✅ | ✅ | ✅ |
| PostgreSQL | ✅ | ✅（需本地安装） | ✅ |
| Redis | ✅ | ✅（需本地安装） | ✅ |
| RAGFlow 集成 | ✅ | ✅ | ✅ |
| 模型 API | ✅ | ✅ | ✅ |
| macOS 脚本 | N/A | ✅ | N/A |
| Windows 脚本 | N/A | N/A | ✅ |

### macOS 常见问题

**Q: 需要 PostgreSQL 吗？**
A: 服务可以没有 PostgreSQL 启动，但数据库相关 API 将不可用。本地开发建议使用 Docker Desktop 运行 PostgreSQL。

**Q: 需要 API Key 吗？**
A: 不需要。服务可以在没有 API Key 的情况下启动，调用模型时才会提示配置。

**Q: Mac M1/M2/M3 芯片兼容吗？**
A: 完全兼容。psycopg2-binary 支持 Apple Silicon。

## 常见问题

**Q: 数据库连接失败？**
A: 确保 PostgreSQL 已启动，检查 `DATABASE_URL` 配置。

**Q: RAGFlow 不可达？**
A: 检查 `RAGFLOW_BASE_URL` 和 `RAGFLOW_API_KEY` 配置，确认 RAGFlow 服务已启动。

**Q: 模型调用超时？**
A: 增大 `MODEL_TIMEOUT` 值，或检查模型服务负载。

**Q: 如何添加新知识？**
A: 在 RAGFlow 中上传文档并解析，然后在 Gateway 中创建知识库映射关联 RAGFlow 数据集。
