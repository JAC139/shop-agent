# 电商售后智能助手（Agentic RAG）

模型自行决定检索知识库、查询订单或申请工单；创建工单必须经用户确认。

## 运行
1. 安装依赖：`pip install -r requirements.txt`
2. 设置环境变量
   - `DASHSCOPE_API_KEY`（必填）
   - `DASHSCOPE_BASE_URL`（业务空间密钥填专属地址）
   - `CHAT_MODEL`、`EMBED_MODEL`（可选）
3. 命令行：`python main.py`；网页：`streamlit run app.py`；评测：`python evaluate.py`

## 试一试（默认用户 u001，订单为演示数据）
- 耳机连不上手机怎么办？
- 订单 A1002 到哪了？
- 订单 A1001 的耳机有杂音，我要换货
- 帮我查订单 A1003（别人的订单，应查不到）

## 结构
| 文件 | 作用 |
|---|---|
| rag.py | 切分、向量化、BM25 + 向量混合检索 |
| tools.py | 工具定义与 SQLite 数据 |
| agent.py | 工具调用循环、人工确认 |
| evaluate.py | 检索命中率评测 |

## 可改进
重排序、向量持久化（Chroma）、MySQL、LangGraph、登录鉴权、扩充测试集。
