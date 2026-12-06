"""网页版本：streamlit run app.py"""
import streamlit as st

from agent import Agent
from config import get_client
from rag import Retriever

st.title("电商售后助手")

if "agent" not in st.session_state:
    client = get_client()
    st.session_state.agent = Agent(client, Retriever(client))
    st.session_state.history = []
agent = st.session_state.agent
history = st.session_state.history

if text := st.chat_input("例如：订单 A1001 的耳机能退吗？"):
    history.append(("user", text))
    reply = agent.chat(text)
    if agent.trace:
        reply += f"\n\n（调用工具：{', '.join(agent.trace)}）"
    history.append(("assistant", reply))

for role, content in history:
    st.chat_message(role).write(content)

if agent.pending:
    st.warning(f"待确认工单：{agent.pending}")
    yes, no = st.columns(2)
    if yes.button("确认创建"):
        history.append(("assistant", agent.confirm(True)))
        st.rerun()
    if no.button("取消"):
        history.append(("assistant", agent.confirm(False)))
        st.rerun()
