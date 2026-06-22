# RAGFlow 集成文档

## 集成方式

Hermes Knowledge Gateway 通过 REST API 与 RAGFlow 集成。Gateway 是 RAGFlow 的唯一调用方，Hermes 不直接调用 RAGFlow。

### 配置

```env
RAGFLOW_BASE_URL=http://ragflow:9380
RAGFLOW_API_KEY=your_ragflow_api_key
```

### API 调用

Gateway 通过 `ragflow_client.py` 封装了 RAGFlow 的 API 调用：

- `search()` — 搜索知识库
- `list_datasets()` — 列出数据集
- `is_available()` — 健康检查

## 数据映射

```
Gateway                    RAGFlow
──────────                ──────────
KnowledgeBase ──────────▶ Dataset (数据集)
Document     ──────────▶ Document (文档)
Chunk        ◌────────── Chunk (片段)
```

Gateway 只存储映射关系，文档解析、向量化、索引全部由 RAGFlow 完成。

## 权限过滤策略

采用**双层过滤**策略：

### 第一层：RAGFlow 数据集级别过滤

Gateway 根据用户权限，只向 RAGFlow 请求用户有权访问的数据集。

- 用户角色的 Permission 定义了可访问的知识库
- 知识库映射到 RAGFlow 数据集
- 只将有权限的数据集 ID 传给 RAGFlow 的检索 API

### 第二层：Gateway 二次过滤

如果 RAGFlow 不支持细粒度的标签过滤，Gateway 在收到检索结果后会做二次过滤：

- 检查检索结果的数据集 ID 是否在用户权限范围内
- 移除无权限的结果

## 失败处理

### RAGFlow 不可达

1. Gateway 捕获 HTTP 异常和超时
2. 记录错误日志（含 trace_id）
3. 返回友好错误消息："知识库检索服务暂时不可用，请稍后再试。"
4. 不暴露 RAGFlow 原始错误给用户

### 检索无结果

1. 正常返回空结果
2. Prompt 中知识部分显示"（当前检索未找到相关知识）"
3. 模型根据规则回答"知识库中没有找到明确依据"

### 部分结果

即使 RAGFlow 返回部分结果，Gateway 也会：
1. 记录已成功检索的内容
2. 记录失败的详细信息到 retrieval_logs
3. 继续使用已有结果生成回答

## API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/v1/admin/knowledge/test-retrieval` | POST | 测试 RAGFlow 检索 |
| `/api/v1/admin/knowledge/sync-ragflow` | POST | 同步 RAGFlow 数据集信息 |

## RAGFlow 版本兼容

当前实现兼容 RAGFlow 的 `/api/v1/retrieval` 接口。如果 RAGFlow 版本不同，需要调整 `ragflow_client.py` 中的 API 路径和响应解析逻辑。
