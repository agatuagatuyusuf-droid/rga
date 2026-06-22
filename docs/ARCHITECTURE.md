# 系统架构文档

## 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Hermes (已部署)                           │
│             企业员工通过 Hermes 提问                         │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTP POST /api/v1/chat
                         ▼
┌─────────────────────────────────────────────────────────────┐
│              Hermes Knowledge Gateway                       │
│                                                             │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐               │
│  │ Chat API  │  │  Admin    │  │  Debug    │               │
│  │           │  │  API      │  │  API      │               │
│  └─────┬─────┘  └─────┬─────┘  └─────┬─────┘               │
│        │              │              │                       │
│  ┌─────┴──────────────┴──────────────┴─────┐                │
│  │            Services Layer                │               │
│  │                                          │               │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ │               │
│  │  │  Chat    │ │  Auth    │ │ Permission│ │               │
│  │  │  Service │ │  Service │ │  Service  │ │               │
│  │  └────┬─────┘ └──────────┘ └──────────┘ │               │
│  │       │                                   │               │
│  │  ┌────┴─────────────────────┐             │               │
│  │  │  Context Manager         │             │               │
│  │  │  + Summary Service       │             │               │
│  │  │  + Prompt Builder        │             │               │
│  │  └────┬─────────────────────┘             │               │
│  │       │                                   │               │
│  │  ┌────┴──────────┐  ┌──────────┐         │               │
│  │  │ RAGFlow Client│  │Model     │         │               │
│  │  │               │  │Client    │         │               │
│  │  └────┬──────────┘  └────┬─────┘         │               │
│  │       │                  │                │               │
│  └───────┼──────────────────┼────────────────┘               │
│          │                  │                                │
│  ┌───────┴──────────┐  ┌───┴─────────────┐                  │
│  │    PostgreSQL    │  │      Redis      │                  │
│  │  - 企业/用户/权限 │  │  - 缓存         │                  │
│  │  - 会话/消息/摘要  │  │  - 队列         │                  │
│  │  - 知识库/文档    │  │                 │                  │
│  │  - 审计日志       │  │                 │                  │
│  └──────────────────┘  └─────────────────┘                  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
┌──────────────────┐    ┌──────────────────────────┐
│    RAGFlow       │    │   Local LLM              │
│  - 文档解析       │    │   (OpenAI-compatible)    │
│  - 向量化         │    │   - Qwen 27B             │
│  - 知识检索       │    │   - vLLM / Ollama        │
└──────────────────┘    └──────────────────────────┘
```

## 调用链路

### 正常问答流程

1. **Hermes** 发送 POST `/api/v1/chat` 请求到 Gateway
2. **Chat Router** 接收请求，调用 `chat_service.handle_chat()`
3. **Auth Service** 验证 tenant 和 user 是否有效
4. **User Service** 获取用户的部门、角色信息
5. **Permission Service** 获取用户有权访问的知识库列表
6. **RAGFlow Client** 向 RAGFlow 发起检索请求
7. **Context Manager** 组装带预算约束的 prompt
8. **Prompt Builder** 格式化完整 prompt
9. **Model Client** 调用本地大模型
10. **Chat Service** 保存消息、记录日志、更新摘要
11. 返回答案和 sources 给 Hermes

### 权限过滤流程

```
用户提问
  │
  ▼
查询用户 → 获取 role_id, department_id
  │
  ▼
查询 role 的 permissions
  │
  ▼
根据 scope 过滤知识库
  ├── scope=all → 所有知识库
  ├── scope=department → 仅限部门知识库
  └── scope=specific → 仅限指定知识库
  │
  ▼
获取对应 RAGFlow dataset_ids
  │
  ▼
调用 RAGFlow 检索（dataset 级过滤）
  │
  ▼
Gateway 二次过滤
```

### 上下文管理流程

```
用户消息
  │
  ▼
检查会话消息数
  ├── > 12 条 → 触发摘要更新
  └── ≤ 12 条 → 跳过摘要
  │
  ▼
获取最近 N 条消息 (默认 8 条)
  │
  ▼
获取会话摘要
  │
  ▼
组装 prompt：
  1. System Prompt (固定)
  2. 企业信息
  3. 员工身份 + 权限
  4. 会话摘要 (如有)
  5. 最近 N 条消息
  6. 检索到的知识片段
  7. 用户最新问题
  │
  ▼
Token 预算检查
  ├── 超预算 → 裁剪旧消息 → 压缩摘要 → 减少知识
  └── 合规 → 发送到模型
```

## 模块职责

| 模块 | 职责 |
|------|------|
| `config.py` | 统一配置管理，环境变量加载 |
| `database.py` | 数据库引擎、会话管理、表创建 |
| `models/` | SQLAlchemy ORM 模型定义 |
| `schemas/` | Pydantic 请求/响应模型 |
| `services/auth_service.py` | 企业和用户认证 |
| `services/tenant_service.py` | 企业管理 CRUD |
| `services/user_service.py` | 员工管理 CRUD |
| `services/permission_service.py` | 权限管理和过滤 |
| `services/context_manager.py` | 上下文预算和组装 |
| `services/summary_service.py` | 会话摘要生成和管理 |
| `services/ragflow_client.py` | RAGFlow API 客户端 |
| `services/model_client.py` | 本地模型 API 客户端 |
| `services/prompt_builder.py` | Prompt 构建和格式化 |
| `services/chat_service.py` | 核心聊天编排逻辑 |
| `services/audit_service.py` | 审计日志记录 |
| `routers/` | API 路由定义 |
| `utils/token_budget.py` | Token 估算和预算计算 |
| `utils/id_generator.py` | 唯一 ID 生成 |
| `utils/logger.py` | 日志配置 |
