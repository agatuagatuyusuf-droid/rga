# Hermes Knowledge Gateway 项目计划

## 项目目标

开发一个可本地部署的 Hermes Knowledge Gateway，作为 Hermes 和本地知识库之间的中间层，为企业员工提供安全、可靠、上下文感知的智能问答服务。

## 最终链路

```
员工 → Hermes → Hermes Knowledge Gateway → RAGFlow → 本地大模型 Qwen 27B
```

## 开发阶段

| 阶段 | 内容 | 状态 |
|------|------|------|
| Phase 01 | 项目骨架和文档 | ✅ 完成 |
| Phase 02 | 数据库模型 | ✅ 完成 |
| Phase 03 | 企业/员工/权限 API | ✅ 完成 |
| Phase 04 | Context Manager 和 Summary Service | ✅ 完成 |
| Phase 05 | RAGFlow Client | ✅ 完成 |
| Phase 06 | Model Client | ✅ 完成 |
| Phase 07 | Prompt Builder | ✅ 完成 |
| Phase 08 | Chat API | ✅ 完成 |
| Phase 09 | 知识库管理 API | ✅ 完成 |
| Phase 10 | 日志审计 | ✅ 完成 |
| Phase 11 | Docker 部署 | ✅ 完成 |
| Phase 12 | 测试和最终验收 | 🔄 进行中 |

## 技术栈

- 后端: FastAPI / Python
- 数据库: PostgreSQL
- 缓存/队列: Redis
- 知识库底座: RAGFlow
- 本地模型: OpenAI-compatible API
- 部署: Docker Compose
- 测试: pytest

## 项目结构

详见 README.md 或直接查看项目文件。
