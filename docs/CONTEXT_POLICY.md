# 上下文管理策略

## 问题背景

大语言模型在处理长上下文时会出现"降智"现象——随着输入 token 数增加，模型对中间内容的关注度下降，回答质量降低。Hermes Knowledge Gateway 通过多层上下文管理机制解决此问题。

## 上下文预算分配

总预算 = `MAX_CONTEXT_TOKENS` (默认 8192)

| 组成部分 | 默认比例 | 默认 Token 数 | 说明 |
|---------|---------|--------------|------|
| System Prompt | 10% | 819 | 系统指令，固定不变 |
| 用户身份 | 5% | 410 | 企业信息 + 员工身份 + 权限 |
| 会话摘要 | 15% | 1229 | 压缩后的历史摘要 |
| 最近消息 | 20% | 1638 | 最近 N 条对话 |
| 检索知识 | 45% | 3686 | RAGFlow 检索结果 |
| 安全余量 | 5% | 410 | 防止超出硬限制 |

## 会话摘要规则

### 触发条件

当同一个会话的消息数超过 `SUMMARY_TRIGGER_MESSAGE_COUNT` (默认 12) 时，自动生成或更新摘要。

### 摘要内容

摘要只包含：
- 任务目标
- 已确认事实
- 用户偏好
- 未解决问题

摘要不包含：
- 寒暄内容
- 重复信息
- 与任务无关的对话

### 原始消息保留

原始消息**不会**被删除。摘要只是用于 prompt 压缩，完整的对话历史始终保存在数据库中。

## Prompt 组装规则

每次调用模型时，prompt 只包含以下内容：

1. **System Prompt** — 系统指令，始终保留
2. **Tenant Context** — 当前企业基本信息
3. **User Context** — 当前员工身份和权限摘要
4. **Session Summary** — 当前会话摘要（如有）
5. **Recent Messages** — 最近 N 条消息（默认 8 条）
6. **Retrieved Knowledge** — RAGFlow 检索出来的知识片段
7. **User Question** — 用户最新问题

## 明确禁止

- ❌ 禁止把全部历史聊天塞进 prompt
- ❌ 禁止把全部知识库塞进 prompt
- ❌ 禁止超过 MAX_CONTEXT_TOKENS
- ❌ 禁止没有来源时编造答案

## 裁剪优先级

当内容超过 Token 预算时，按以下顺序裁剪：

1. **优先裁剪较旧 recent_messages** — 只保留最新消息
2. **再压缩 chat_summary** — 缩短摘要文本
3. **再减少 retrieved_knowledge 数量** — 保留最相关的片段
4. **必须保留用户最新问题** — 永不裁剪
5. **必须保留系统安全规则** — 永不裁剪

## 配置参数

所有预算比例和环境变量都可配置：

```
MAX_CONTEXT_TOKENS=8192
CONTEXT_BUDGET_SYSTEM=10
CONTEXT_BUDGET_USER_IDENTITY=5
CONTEXT_BUDGET_SUMMARY=15
CONTEXT_BUDGET_RECENT_MESSAGES=20
CONTEXT_BUDGET_KNOWLEDGE=45
CONTEXT_BUDGET_SAFETY_MARGIN=5
RECENT_MESSAGE_LIMIT=8
SUMMARY_TRIGGER_MESSAGE_COUNT=12
```
