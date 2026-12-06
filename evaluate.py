"""评测检索效果：比较关键词、向量、混合三种方式。"""
from config import get_client
from rag import Retriever

# (问题, 正确片段的来源)
CASES = [
    ("买了东西不想要了几天内能退", "售后政策/七天无理由退货"),
    ("拆封了还能无理由退吗", "售后政策/七天无理由退货"),
    ("收到就是坏的可以换新吗", "售后政策/质量问题换货"),
    ("用了半个月出故障怎么办", "售后政策/保修期限"),
    ("保修多长时间", "售后政策/保修期限"),
    ("钱什么时候退回来", "售后政策/退款到账时间"),
    ("寄回去的运费谁出", "售后政策/运费承担"),
    ("耳机连不上手机", "产品手册/蓝牙耳机配对"),
    ("耳机能听多久", "产品手册/蓝牙耳机续航"),
    ("键盘有几个键没反应", "产品手册/机械键盘按键失灵"),
    ("充电宝能带上飞机吗", "产品手册/充电宝乘机说明"),
]


def evaluate(retriever, mode, k):
    hits = sum(source in [c["source"] for c in retriever.search(q, top_k=k, mode=mode)]
               for q, source in CASES)
    return hits / len(CASES)


if __name__ == "__main__":
    retriever = Retriever(get_client())
    print(f"测试问题数：{len(CASES)}")
    for mode in ("keyword", "vector", "hybrid"):
        print(f"{mode:8s} Top1={evaluate(retriever, mode, 1):.0%}  Top3={evaluate(retriever, mode, 3):.0%}")
