"""命令行版本：先运行这个，确认流程能走通。"""
from agent import Agent
from config import get_client
from rag import Retriever


def main():
    client = get_client()
    agent = Agent(client, Retriever(client))
    print("售后助手已启动（输入 q 退出）")
    while True:
        text = input("\n你：").strip()
        if text.lower() == "q":
            break
        if not text:
            continue
        reply = agent.chat(text)
        print("调用工具：", agent.trace or "无")
        print("助手：", reply)
        if agent.pending:
            answer = input(f"确认创建工单 {agent.pending} 吗？(y/n)：")
            print("助手：", agent.confirm(answer.strip().lower() == "y"))


if __name__ == "__main__":
    main()
