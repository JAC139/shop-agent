"""Agent 主循环：模型决定调用哪个工具 -> 程序执行 -> 结果交还模型 -> 直到给出回答。"""
import json
from datetime import date

import tools
from config import CHAT_MODEL

SYSTEM_PROMPT = """你是电商售后客服。今天是 {today}。
规则：
1.1. 只要问题涉及产品使用、故障排查、退换货、保修、退款或运费，必须先调用 search_knowledge，再回答或追问。
   即使你认为自己知道答案、或用户没说型号，也要先检索。只依据检索结果回答，不得用常识补充，并在末尾注明“来源：xxx”。
2. 涉及订单，调用 query_order，不要编造订单信息；缺订单号就向用户询问。
3. 用户要退换货或报修时，先查订单和政策，符合条件再调用 request_ticket。
4. 资料里没有的内容，直接说不知道，建议转人工。"""


class Agent:
    def __init__(self, client, retriever, user_id="u001"):
        self.client, self.retriever, self.user_id = client, retriever, user_id
        self.messages = [{"role": "system", "content": SYSTEM_PROMPT.format(today=date.today())}]
        self.pending = None  # 等待用户确认的工单
        self.trace = []      # 本轮调用过的工具，便于展示和调试

    def run_tool(self, name, args):
        if name == "search_knowledge":
            return self.retriever.search(args["query"])
        if name == "query_order":
            return tools.query_order(self.user_id, args["order_id"])
        if name == "request_ticket":
            order = tools.query_order(self.user_id, args["order_id"])
            if "error" in order:
                return order
            self.pending = {"order_id": args["order_id"], "reason": args["reason"]}
            return {"status": "等待用户确认，工单尚未创建"}
        return {"error": f"未知工具 {name}"}

    def chat(self, text, max_steps=5):
        self.trace, self.pending = [], None
        self.messages.append({"role": "user", "content": text})
        for _ in range(max_steps):  # 限制步数，防止死循环
            msg = self.client.chat.completions.create(
                model=CHAT_MODEL, messages=self.messages,
                tools=tools.TOOL_SCHEMAS, temperature=0.1,
            ).choices[0].message
            self.messages.append(msg.model_dump(exclude_none=True))
            if not msg.tool_calls:
                return msg.content
            for call in msg.tool_calls:
                try:
                    args = json.loads(call.function.arguments)
                    result = self.run_tool(call.function.name, args)
                except (json.JSONDecodeError, KeyError) as e:
                    result = {"error": f"参数错误: {e}"}
                self.trace.append(call.function.name)
                self.messages.append({"role": "tool", "tool_call_id": call.id,
                                      "content": json.dumps(result, ensure_ascii=False)})
        return "这个问题我处理不了，建议转人工客服。"

    def confirm(self, yes):
        """真正写工单的操作只在这里发生，由用户决定，而不是模型决定。"""
        if not self.pending:
            return "当前没有待确认的工单。"
        if yes:
            reply = f"工单已创建，编号 {tools.create_ticket(**self.pending)}。"
        else:
            reply = "已取消，没有创建工单。"
        self.pending = None
        self.messages.append({"role": "assistant", "content": reply})
        return reply
