# core/qa_engine.py

import os
import re
import math

from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from config.settings import MD_DIR, MAX_PREVIEW_CHARS
from utils.file_handler import read_text_file
from utils.logger import logger


def read_markdown_documents(md_dir=MD_DIR):
    """
    读取 data/md/ 目录下的所有 Markdown 文件。

    返回：
    [
        {"doc": "lesson1.md", "text": "文档内容"},
        ...
    ]
    """

    documents = []

    if not os.path.exists(md_dir):
        logger.error(f"Markdown 目录不存在：{md_dir}")
        return documents

    for filename in os.listdir(md_dir):

        if not filename.endswith(".md"):
            continue

        file_path = os.path.join(md_dir, filename)
        text = read_text_file(file_path)

        if text.strip():
            documents.append({
                "doc": filename,
                "text": text
            })

    logger.info(f"成功读取 Markdown 文档数量：{len(documents)}")
    return documents


def split_into_chunks(documents):
    """
    将 Markdown 文档按空行切分为多个文本块。

    返回：
    [
        {"doc": "lesson1.md", "pid": 1, "text": "第一段内容"},
        ...
    ]
    """

    chunks = []

    for doc in documents:
        doc_name = doc["doc"]
        text = doc["text"]

        paragraphs = re.split(r"\n\s*\n+", text)

        pid = 1

        for paragraph in paragraphs:
            paragraph = paragraph.strip()

            if not paragraph:
                continue

            chunks.append({
                "doc": doc_name,
                "pid": pid,
                "text": paragraph
            })

            pid += 1

    logger.info(f"成功切分文本块数量：{len(chunks)}")
    return chunks


def build_tfidf_index(chunks):
    """
    构建 TF-IDF 索引。

    返回：
    vectorizer, tfidf_matrix
    """

    if not chunks:
        logger.warning("chunks 为空，无法构建 TF-IDF 索引")
        return None, None

    texts = [chunk["text"] for chunk in chunks]

    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(texts)

    logger.info("TF-IDF 索引构建完成")
    return vectorizer, tfidf_matrix


def shorten_text(text, max_chars=MAX_PREVIEW_CHARS):
    """
    截断文本，避免接口返回内容过长。
    """

    if len(text) <= max_chars:
        return text

    return text[:max_chars] + "..."


def search_tfidf(query, vectorizer, tfidf_matrix, chunks, top_k, min_score=0.0):
    """
    使用 TF-IDF 执行检索。
    """

    if vectorizer is None or tfidf_matrix is None:
        raise ValueError("TF-IDF 索引未加载")

    query = query.strip()

    if not query:
        raise ValueError("query 不能为空")

    if top_k <= 0:
        raise ValueError("top_k 必须大于 0")

    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(query_vector, tfidf_matrix).flatten()

    top_k = min(top_k, len(chunks))
    top_indices = scores.argsort()[-top_k:][::-1]

    hits = []

    for index in top_indices:
        score = float(scores[index])
        if score < min_score:
            continue
        chunk = chunks[index]

        hits.append({
            "score": score,
            "doc": chunk["doc"],
            "pid": chunk["pid"],
            "text": shorten_text(chunk["text"])
        })

    logger.info(f"TF-IDF 查询完成，返回 {len(hits)} 条结果")
    return hits


def search_count(query, chunks, top_k, min_score=0.0):
    """
    使用 CountVectorizer 进行词频统计检索。
    计算 query 与各 chunk 的词频向量的余弦相似度。
    """
    if not chunks:
        raise ValueError("chunks 为空")

    query = query.strip()
    if not query:
        raise ValueError("query 不能为空")
    if top_k <= 0:
        raise ValueError("top_k 必须大于 0")

    texts = [chunk["text"] for chunk in chunks]
    vectorizer = CountVectorizer()
    count_matrix = vectorizer.fit_transform(texts)
    query_vector = vectorizer.transform([query])
    scores = cosine_similarity(query_vector, count_matrix).flatten()

    top_k = min(top_k, len(chunks))
    top_indices = scores.argsort()[-top_k:][::-1]

    hits = []
    for index in top_indices:
        score = float(scores[index])
        if score < min_score:
            continue
        chunk = chunks[index]
        hits.append({
            "score": score,
            "doc": chunk["doc"],
            "pid": chunk["pid"],
            "text": shorten_text(chunk["text"])
        })

    logger.info(f"Count 检索完成，返回 {len(hits)} 条结果")
    return hits


def prepare_bm25(chunks):
    """
    预计算 BM25 所需的全局参数：IDF 和平均文档长度。
    """
    texts = [c["text"].lower().split() for c in chunks]
    num_docs = len(texts)
    if num_docs == 0:
        return {}, 0, []
    avgdl = sum(len(d) for d in texts) / num_docs

    idf = {}
    doc_counts = {}
    for doc in texts:
        unique_words = set(doc)
        for word in unique_words:
            doc_counts[word] = doc_counts.get(word, 0) + 1

    for word, count in doc_counts.items():
        idf[word] = math.log((num_docs - count + 0.5) / (count + 0.5) + 1)

    return idf, avgdl, texts


def search_bm25(query, idf, avgdl, tokenized_texts, chunks, top_k, min_score=0.0, k1=1.5, b=0.75):
    """
    使用 BM25 算法进行检索。
    """
    query_words = query.lower().strip().split()
    if not query_words:
        return []

    scores = []
    for i, doc in enumerate(tokenized_texts):
        score = 0
        doc_len = len(doc)
        for word in query_words:
            if word not in idf:
                continue
            f_qi_D = doc.count(word)
            numerator = f_qi_D * (k1 + 1)
            denominator = f_qi_D + k1 * (1 - b + b * (doc_len / avgdl))
            score += idf[word] * (numerator / denominator)

        if score > min_score:
            scores.append({
                "score": score,
                "doc": chunks[i]["doc"],
                "pid": chunks[i]["pid"],
                "text": shorten_text(chunks[i]["text"])
            })

    scores.sort(key=lambda x: x["score"], reverse=True)
    return scores[:top_k]
