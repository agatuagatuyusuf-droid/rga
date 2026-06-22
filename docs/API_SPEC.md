# API 规范文档

## 基础信息

- Base URL: `http://localhost:8000`
- 所有请求和响应均为 JSON 格式
- 时间戳格式: ISO 8601

---

## 1. 健康检查

### GET /health

**响应:**
```json
{
  "status": "ok",
  "service": "hermes-knowledge-gateway"
}
```

### GET /health/db

**响应:**
```json
{
  "status": "ok",
  "database": "connected"
}
```

---

## 2. 聊天 API

### POST /api/v1/chat

主要接口，供 Hermes 调用。

**请求:**
```json
{
  "tenant_id": "company_001",
  "user_id": "user_001",
  "session_id": "session_001",
  "message": "公司的报销流程是什么？"
}
```

**响应 (200):**
```json
{
  "answer": "根据知识库中的《报销制度》，员工需要先提交报销单和发票，由部门负责人审批后交财务处理。",
  "sources": [
    {
      "title": "报销制度.pdf",
      "page": 3,
      "chunk_id": "chunk_xxx"
    }
  ],
  "session_id": "session_001",
  "trace_id": "trace_20240101_123456_abc123"
}
```

**错误响应 (400):**
```json
{
  "detail": "企业 company_001 不存在或已停用"
}
```

### GET /api/v1/chat/history

获取会话历史。

**请求参数:**
- `session_id` (必填)
- `tenant_id` (必填)
- `user_id` (必填)

**响应:**
```json
{
  "session_id": "session_001",
  "messages": [
    {
      "role": "user",
      "content": "公司的报销流程是什么？"
    },
    {
      "role": "assistant",
      "content": "根据知识库中的《报销制度》..."
    }
  ],
  "summary": "已确认事实: 报销需要提交报销单和发票"
}
```

---

## 3. 企业管理 API

### POST /api/v1/admin/tenants

创建企业。

**请求:**
```json
{
  "tenant_id": "company_001",
  "name": "示例企业",
  "description": "这是示例企业",
  "contact_email": "admin@example.com"
}
```

**响应:**
```json
{
  "tenant_id": "company_001",
  "name": "示例企业",
  "description": "这是示例企业",
  "contact_email": "admin@example.com",
  "status": "active",
  "created_at": "2024-01-01T00:00:00+00:00",
  "updated_at": "2024-01-01T00:00:00+00:00"
}
```

### GET /api/v1/admin/tenants

列出所有企业。

**查询参数:** `skip` (default 0), `limit` (default 100)

### GET /api/v1/admin/tenants/{tenant_id}

获取企业详情。

### PUT /api/v1/admin/tenants/{tenant_id}

更新企业。

### POST /api/v1/admin/tenants/{tenant_id}/departments

创建部门。

**参数:** `department_id`, `name`, `description` (可选), `parent_department_id` (可选)

### GET /api/v1/admin/tenants/{tenant_id}/departments

列出部门。

### POST /api/v1/admin/tenants/{tenant_id}/roles

创建角色。

**参数:** `role_id`, `name`, `description` (可选)

### GET /api/v1/admin/tenants/{tenant_id}/roles

列出角色。

---

## 4. 员工管理 API

### POST /api/v1/admin/users

创建员工。

**请求:**
```json
{
  "user_id": "user_001",
  "tenant_id": "company_001",
  "department_id": "dept_001",
  "role_id": "role_001",
  "name": "张三",
  "email": "zhangsan@example.com"
}
```

### GET /api/v1/admin/users

列出员工。**参数:** `tenant_id` (必填), `skip`, `limit`

### GET /api/v1/admin/users/{user_id}

获取员工详情。**参数:** `tenant_id` (必填)

### PUT /api/v1/admin/users/{user_id}

更新员工。**参数:** `tenant_id` (必填)

### POST /api/v1/admin/permissions

创建权限。

**参数:**
- `permission_id` (必填)
- `tenant_id` (必填)
- `role_id` (必填)
- `knowledge_base_id` (可选)
- `action`: `read`, `write`, `admin` (默认 `read`)
- `scope`: `all`, `department`, `role`, `specific` (默认 `all`)
- `scope_department_id` (可选)

---

## 5. 知识库管理 API

### POST /api/v1/admin/knowledge/bases

创建知识库映射。

**请求:**
```json
{
  "kb_id": "kb_001",
  "tenant_id": "company_001",
  "name": "公司制度",
  "description": "公司内部制度文档",
  "ragflow_dataset_id": "dataset_xxx",
  "visibility": "tenant",
  "department_id": null
}
```

### GET /api/v1/admin/knowledge/bases

列出知识库。**参数:** `tenant_id` (必填)

### GET /api/v1/admin/knowledge/bases/{kb_id}

获取知识库详情。

### POST /api/v1/admin/knowledge/documents

创建文档记录。

**请求:**
```json
{
  "doc_id": "doc_001",
  "kb_id": "kb_001",
  "tenant_id": "company_001",
  "title": "报销制度.pdf",
  "file_type": "pdf",
  "ragflow_doc_id": "ragflow_doc_xxx"
}
```

### GET /api/v1/admin/knowledge/documents

列出文档。**参数:** `kb_id` (必填)

### POST /api/v1/admin/knowledge/sync-ragflow

同步 RAGFlow 数据集。

**请求:**
```json
{
  "tenant_id": "company_001",
  "kb_id": "kb_001"
}
```

### POST /api/v1/admin/knowledge/test-retrieval

测试 RAGFlow 检索。

**请求:**
```json
{
  "tenant_id": "company_001",
  "user_id": "user_001",
  "query": "报销流程",
  "kb_ids": ["kb_001"]
}
```

---

## 6. 调试 API

### GET /api/v1/debug/config

查看非敏感配置信息。

### GET /api/v1/debug/ragflow-check

检查 RAGFlow 连接状态。
