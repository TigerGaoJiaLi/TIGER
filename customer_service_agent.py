from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass
class Message:
    role: str
    content: str


@dataclass
class SessionState:
    user_id: str
    history: List[Message] = field(default_factory=list)

    def add_user_message(self, text: str) -> None:
        self.history.append(Message(role="user", content=text))

    def add_agent_message(self, text: str) -> None:
        self.history.append(Message(role="assistant", content=text))

    def latest_user_message(self) -> Optional[str]:
        for msg in reversed(self.history):
            if msg.role == "user":
                return msg.content
        return None


class IntentRouter:
    """简单意图路由：关键词规则，可替换为 LLM/NLU 模型。"""

    ORDER_QUERY = "order_query"
    REFUND_REQUEST = "refund_request"
    HUMAN_HANDOFF = "human_handoff"
    FAQ = "faq"
    UNKNOWN = "unknown"

    def route(self, text: str) -> str:
        t = text.lower()

        if any(k in t for k in ["订单", "物流", "快递", "什么时候到", "未到"]):
            return self.ORDER_QUERY
        if any(k in t for k in ["退款", "退货", "退钱", "不想要了"]):
            return self.REFUND_REQUEST
        if any(k in t for k in ["人工", "转人工", "客服", "真人"]):
            return self.HUMAN_HANDOFF
        if any(k in t for k in ["怎么", "如何", "可以", "吗", "发票", "会员", "地址"]):
            return self.FAQ
        return self.UNKNOWN


class KnowledgeBase:
    def __init__(self, kb_path: Path) -> None:
        with kb_path.open("r", encoding="utf-8") as f:
            self.entries: List[Dict[str, object]] = json.load(f)

    def search(self, query: str) -> Optional[str]:
        query = query.lower()
        best_score = 0
        best_answer = None

        for item in self.entries:
            keywords = item.get("keywords", [])
            score = sum(1 for kw in keywords if str(kw).lower() in query)
            if score > best_score:
                best_score = score
                best_answer = item.get("answer")

        return str(best_answer) if best_answer and best_score > 0 else None


class ServiceTools:
    def query_order_status(self, user_text: str) -> str:
        mock_status = random.choice([
            "您的订单正在仓库打包，预计 24 小时内发出。",
            "您的订单已发货，预计 1-2 天送达。",
            "物流显示正在派送中，请保持电话畅通。",
        ])
        return f"已为您查询订单：{mock_status}"

    def create_refund(self, user_text: str) -> str:
        ticket_id = f"RF{random.randint(100000, 999999)}"
        return (
            f"已为您提交退款申请，工单号：{ticket_id}。"
            "通常会在 1-3 个工作日内原路退回，请您耐心等待。"
        )

    def handoff_to_human(self) -> str:
        queue = random.randint(1, 8)
        return f"已为您转接人工客服，当前前方排队 {queue} 人，请稍候。"


class CustomerServiceAgent:
    def __init__(self, kb_path: str = "knowledge_base.json") -> None:
        self.router = IntentRouter()
        self.kb = KnowledgeBase(Path(kb_path))
        self.tools = ServiceTools()

    def reply(self, session: SessionState, user_text: str) -> str:
        session.add_user_message(user_text)
        intent = self.router.route(user_text)

        if intent == IntentRouter.ORDER_QUERY:
            response = self.tools.query_order_status(user_text)
        elif intent == IntentRouter.REFUND_REQUEST:
            response = self.tools.create_refund(user_text)
        elif intent == IntentRouter.HUMAN_HANDOFF:
            response = self.tools.handoff_to_human()
        elif intent == IntentRouter.FAQ:
            faq_answer = self.kb.search(user_text)
            response = faq_answer or "我找到了相近问题，但信息不足。请补充更具体的描述，我来继续帮您。"
        else:
            faq_answer = self.kb.search(user_text)
            response = (
                faq_answer
                if faq_answer
                else "抱歉，我暂时没完全理解您的问题。您可以换个说法，或输入“转人工”。"
            )

        session.add_agent_message(response)
        return response


def run_cli() -> None:
    print("欢迎使用智能客服 AI Agent（输入“退出”结束）")
    agent = CustomerServiceAgent()
    session = SessionState(user_id="demo_user")

    while True:
        user_text = input("你：").strip()
        if not user_text:
            print("客服：请输入您的问题，我会尽力帮您。")
            continue
        if user_text in {"退出", "exit", "quit"}:
            print("客服：感谢咨询，祝您生活愉快！")
            break

        answer = agent.reply(session, user_text)
        print(f"客服：{answer}")


if __name__ == "__main__":
    run_cli()
