# Codex Agents 使用指南

## 开发流程

1. 每次开始前读取 docs/ 目录下的所有文档
2. 检查 TASK_STATE.json 了解当前进度
3. 按 Phase 顺序开发
4. 每个 Phase 完成后更新 TASK_STATE.json 和 PROGRESS_LOG.md
5. 运行对应测试验证

## 关键文件

| 文件 | 用途 |
|------|------|
| `docs/PROJECT_PLAN.md` | 项目计划和阶段划分 |
| `docs/ARCHITECTURE.md` | 系统架构 |
| `docs/CONTEXT_POLICY.md` | 上下文管理策略 |
| `docs/RAGFLOW_INTEGRATION.md` | RAGFlow 集成说明 |
| `docs/API_SPEC.md` | API 规范 |
| `docs/TASK_STATE.json` | 任务完成状态 |
| `docs/PROGRESS_LOG.md` | 开发进度 |
| `docs/DECISIONS.md` | 技术决策 |

## 重要提醒

- 禁止开发 Hermes
- 禁止开发自动化脚本调用
- 禁止从 0 自研完整 RAG 引擎
- 禁止把全部历史聊天塞进 prompt
- 禁止无权限过滤直接检索知识库
- 禁止不同企业数据串库
- 所有 tenant 数据必须隔离
