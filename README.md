# 智能客服 AI Agent

这是一个可直接运行的智能客服 AI Agent 示例，包含：

- 意图识别（订单查询 / 退款申请 / 人工转接 / 常见问题）
- 基于知识库的 FAQ 检索
- 多轮会话上下文（记忆用户最近问题）
- 可扩展的工具调用接口（如后续接入 CRM、订单系统）

## 目录

- `customer_service_agent.py`：主程序（可直接运行）
- `knowledge_base.json`：内置 FAQ 知识库

## 快速开始

```bash
python3 customer_service_agent.py
```

示例输入：

- `我的订单还没到`
- `我想退款`
- `怎么修改收货地址`
- `转人工`

输入 `退出` 结束对话。

## 设计说明

1. **IntentRouter**：基于关键词+规则实现意图分类，适合冷启动。
2. **KnowledgeBase**：通过简单匹配从 FAQ 返回最相关答案。
3. **ServiceTools**：模拟订单状态查询、退款创建、转人工。
4. **CustomerServiceAgent**：统一编排，支持会话上下文和回复策略。

## 可扩展建议

- 接入 LLM（如通过 API 增强语义理解）
- 将关键词匹配替换为向量检索（RAG）
- 接入真实订单/工单系统
- 新增情绪识别与优先级路由
