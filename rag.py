"""RAG 的检索部分：切分文档 -> 向量化 -> 关键词 + 向量混合检索。"""
import math
import re
from collections import Counter

from config import BASE_DIR, EMBED_MODEL


def load_chunks(folder=BASE_DIR / "data"):
    """按二级标题切分，每个小节是一个片段。"""
    chunks = []
    for path in sorted(folder.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for section in re.split(r"^## ", text, flags=re.M)[1:]:
            title, _, body = section.partition("\n")
            chunks.append({"source": f"{path.stem}/{title.strip()}",
                           "text": f"{title.strip()}\n{body.strip()}"})
    return chunks


def tokenize(text):
    """中文取相邻两个字，英文和数字按单词。"""
    words = re.findall(r"[a-z0-9]+", text.lower())
    for seg in re.findall(r"[一-鿿]+", text):
        words += [seg[i:i + 2] for i in range(len(seg) - 1)] or [seg]
    return words


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


class Retriever:
    def __init__(self, client, chunks=None):
        self.client = client
        self.chunks = chunks or load_chunks()
        self.docs = [Counter(tokenize(c["text"])) for c in self.chunks]
        self.avg_len = sum(sum(d.values()) for d in self.docs) / len(self.docs)
        self.vectors = self.embed([c["text"] for c in self.chunks])

    def embed(self, texts):
        vectors = []
        for i in range(0, len(texts), 10):  # 分批请求
            resp = self.client.embeddings.create(model=EMBED_MODEL, input=texts[i:i + 10])
            vectors += [d.embedding for d in resp.data]
        return vectors

    def keyword_rank(self, query, k1=1.5, b=0.75):
        """BM25 关键词检索，返回按得分排序的片段下标。"""
        scores = [0.0] * len(self.docs)
        for term in set(tokenize(query)):
            df = sum(term in d for d in self.docs)
            if not df:
                continue
            idf = math.log(1 + (len(self.docs) - df + 0.5) / (df + 0.5))
            for i, doc in enumerate(self.docs):
                tf = doc[term]
                length = sum(doc.values())
                scores[i] += idf * tf * (k1 + 1) / (tf + k1 * (1 - b + b * length / self.avg_len))
        order = sorted(range(len(scores)), key=lambda i: -scores[i])
        return [i for i in order if scores[i] > 0]

    def vector_rank(self, query):
        q = self.embed([query])[0]
        return sorted(range(len(self.vectors)), key=lambda i: -cosine(q, self.vectors[i]))

    def search(self, query, top_k=3, mode="hybrid"):
        ranks = []
        if mode in ("keyword", "hybrid"):
            ranks.append(self.keyword_rank(query))
        if mode in ("vector", "hybrid"):
            ranks.append(self.vector_rank(query))
        # RRF 融合：在各路结果里排名越靠前，得分越高
        fused = Counter()
        for rank in ranks:
            for position, index in enumerate(rank):
                fused[index] += 1 / (60 + position + 1)
        return [self.chunks[i] for i, _ in fused.most_common(top_k)]
