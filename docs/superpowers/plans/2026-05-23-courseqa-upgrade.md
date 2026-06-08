# CourseQA 升级任务 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 CourseQA 系统新增 10 项升级功能：多检索方法切换、阈值过滤、文件列表、重建索引、对比接口、前端页面、批量查询、高质量知识库

**Architecture:** 在现有 12-最终 项目基础上增量修改。核心引擎 `core/qa_engine.py` 增加 Count 和 BM25 检索方法；`app.py` 新增 5 个 API 端点；新建 `static/index.html` 前端页面；扩充 `data/md/` 知识库内容。

**Tech Stack:** FastAPI, scikit-learn (TfidfVectorizer, CountVectorizer), HTML/JS (前端)

---

## 文件变更总览

| 操作 | 文件 | 说明 |
|------|------|------|
| 修改 | `core/qa_engine.py` | 新增 search_count、prepare_bm25、search_bm25，hits 增加 min_score 过滤 |
| 修改 | `app.py` | 新增 5 个端点 + 改造 query 接口支持 method 参数 |
| 修改 | `config/settings.py` | 新增 MIN_SCORE_DEFAULT 配置项 |
| 创建 | `static/index.html` | 前端问答页面 |
| 创建 | `static/app.js` | 前端 JavaScript 逻辑 |
| 创建 | `static/style.css` | 前端样式 |
| 创建 | `data/md/python_basics.md` | Python 基础知识库 |
| 创建 | `data/md/fastapi_qa.md` | FastAPI 常见问答 |

---

### Task 1: 核心引擎 — 新增 Count 和 BM25 检索

**Files:**
- Modify: `core/qa_engine.py`

- [ ] **Step 1: 在 qa_engine.py 中添加 import math 和 CountVectorizer**

```python
import math
from sklearn.feature_extraction.text import CountVectorizer
```

- [ ] **Step 2: 添加 search_count() 函数（基于 CountVectorizer + 余弦相似度）**

```python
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
```

- [ ] **Step 3: 添加 prepare_bm25() 和 search_bm25()（从 courseqa_core.py 同名函数移植）**

```python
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
```

- [ ] **Step 4: 修改 search_tfidf 增加 min_score 参数**

```python
def search_tfidf(query, vectorizer, tfidf_matrix, chunks, top_k, min_score=0.0):
    # ... 同前 ... 
    for index in top_indices:
        score = float(scores[index])
        if score < min_score:
            continue
        # ... 同前 ...
```

---

### Task 2: 配置文件 — 新增默认阈值

**Files:**
- Modify: `config/settings.py`

- [ ] **Step 1: 添加 MIN_SCORE_DEFAULT**

在 `DEFAULT_TOP_K = 5` 之后添加：
```python
# 默认最小相似度阈值（低于此值不返回结果）
MIN_SCORE_DEFAULT = 0.0
```

---

### Task 3: API — 改造查询接口 + 新增端点

**Files:**
- Modify: `app.py`

- [ ] **Step 1: 更新 imports，新增 Count 和 BM25 导入**

```python
from core.qa_engine import (
    read_markdown_documents,
    split_into_chunks,
    build_tfidf_index,
    search_tfidf,
    search_count,
    prepare_bm25,
    search_bm25,
)
```

- [ ] **Step 2: 全局变量增加 BM25 参数缓存**

```python
chunks = []
tfidf_vectorizer = None
tfidf_matrix = None
bm25_idf = None
bm25_avgdl = None
bm25_tokenized_texts = None
```

- [ ] **Step 3: load_index() 增加 BM25 预计算**

在 `build_tfidf_index(chunks)` 之后：
```python
    bm25_result = prepare_bm25(chunks)
    globals()["bm25_idf"], globals()["bm25_avgdl"], globals()["bm25_tokenized_texts"] = bm25_result
```

- [ ] **Step 4: 重构 run_search() 支持 method 参数和 min_score**

```python
METHODS = {"tfidf", "count", "bm25"}

def run_search(query_text: str, top_k: int, method: str = "tfidf", min_score: float = 0.0):
    if tfidf_vectorizer is None or tfidf_matrix is None:
        raise HTTPException(status_code=500, detail="索引未加载")
    
    query_text = query_text.strip()
    if not query_text:
        raise HTTPException(status_code=400, detail="query 不能为空")
    if top_k <= 0:
        raise HTTPException(status_code=400, detail="top_k 必须是大于 0 的整数")
    if method not in METHODS:
        raise HTTPException(status_code=400, detail=f"不支持的检索方法: {method}，可选: {METHODS}")

    try:
        if method == "tfidf":
            hits = search_tfidf(query_text, tfidf_vectorizer, tfidf_matrix, chunks, top_k, min_score)
        elif method == "count":
            hits = search_count(query_text, chunks, top_k, min_score)
        elif method == "bm25":
            hits = search_bm25(query_text, bm25_idf, bm25_avgdl, bm25_tokenized_texts, chunks, top_k, min_score)

        if len(hits) == 0:
            if min_score > 0:
                msg = "知识库中可能没有相关内容（相似度低于阈值）"
            else:
                msg = "没有找到相关结果"
            logger.warning(f"{msg}：{query_text}")
            return {"query": query_text, "top_k": top_k, "method": method, "min_score": min_score, "hit_count": 0, "hits": [], "message": msg}
        else:
            logger.info(f"查询完成，返回 {len(hits)} 条结果")

        return {"query": query_text, "top_k": top_k, "method": method, "min_score": min_score, "hit_count": len(hits), "hits": hits}

    except Exception as e:
        logger.error(f"检索异常：{e}")
        raise HTTPException(status_code=500, detail="检索失败")
```

- [ ] **Step 5: 改造 GET /query 增加 method 和 min_score 参数**

```python
@app.get("/query")
def get_query(query: str, top_k: int = DEFAULT_TOP_K, method: str = "tfidf", min_score: float = 0.0):
    logger.info(f"收到查询：{query} (method={method}, min_score={min_score})")
    result = run_search(query_text=query, top_k=top_k, method=method, min_score=min_score)
    # 保存历史...
```

- [ ] **Step 6: 新增 GET /query/compare 对比接口**

```python
@app.get("/query/compare")
def compare_methods(query: str, top_k: int = DEFAULT_TOP_K, min_score: float = 0.0):
    """
    使用同一问题，分别展示 TF-IDF、Count、BM25 的返回结果。
    """
    results = {}
    for method in ["tfidf", "count", "bm25"]:
        try:
            r = run_search(query_text=query, top_k=top_k, method=method, min_score=min_score)
            results[method] = {"hit_count": r["hit_count"], "hits": r["hits"]}
        except Exception as e:
            results[method] = {"error": str(e)}
    return {"query": query, "top_k": top_k, "min_score": min_score, "results": results}
```

- [ ] **Step 7: 新增 GET /documents 文件列表接口**

```python
@app.get("/documents")
def list_documents():
    """显示当前 data/md/ 目录下有哪些 Markdown 文件。"""
    md_dir = MD_DIR
    if not os.path.exists(md_dir):
        return {"files": [], "count": 0, "message": "知识库目录不存在"}
    files = []
    for f in sorted(os.listdir(md_dir)):
        if f.endswith(".md"):
            fpath = os.path.join(md_dir, f)
            size = os.path.getsize(fpath)
            files.append({"filename": f, "size_bytes": size})
    return {"files": files, "count": len(files)}
```

- [ ] **Step 8: 新增 POST /reindex 重建索引接口**

```python
@app.post("/reindex")
def reindex():
    """重新加载知识库、重建索引，无需重启项目。"""
    try:
        load_index()
        logger.info("索引已手动重新加载")
        return {"ok": True, "message": "索引重建成功", "chunk_count": len(chunks)}
    except Exception as e:
        logger.error(f"重新加载索引失败：{e}")
        raise HTTPException(status_code=500, detail=f"索引重建失败：{str(e)}")
```

- [ ] **Step 9: 新增 POST /query/batch 批量查询接口**

```python
class BatchQueryRequest(BaseModel):
    queries: list[str]
    top_k: int = DEFAULT_TOP_K
    method: str = "tfidf"
    min_score: float = 0.0

@app.post("/query/batch")
def batch_query(request: BatchQueryRequest):
    """一次输入多个问题，批量返回检索结果。"""
    if not request.queries:
        raise HTTPException(status_code=400, detail="queries 不能为空")
    results = []
    for q in request.queries:
        try:
            r = run_search(query_text=q, top_k=request.top_k, method=request.method, min_score=request.min_score)
            results.append({"query": q, "hit_count": r["hit_count"], "hits": r["hits"]})
        except Exception as e:
            results.append({"query": q, "error": str(e)})
    return {"total": len(results), "results": results}
```

---

### Task 4: 前端页面

**Files:**
- Create: `static/index.html`
- Create: `static/app.js`
- Create: `static/style.css`

- [ ] **Step 1: 创建 static/index.html — 问答页面，含方法选择和 top_k 设置**

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>CourseQA 问答系统</title>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>CourseQA 问答检索系统</h1>
            <p>基于 Markdown 知识库的智能问答</p>
        </header>
        <!-- 具体结构见 static/index.html 文件 -->
    </div>
    <script src="/static/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: 创建 static/style.css**

简洁现代风格，响应式布局。

- [ ] **Step 3: 创建 static/app.js**

实现：输入 query → 选择 method → 设置 top_k → 调用 `/query` 接口 → 渲染结果。
包含方法选择下拉框 (tfidf / count / bm25)。

- [ ] **Step 4: 在 app.py 中挂载静态文件服务**

```python
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")
```

- [ ] **Step 5: 在 app.py 添加前端页面路由**

```python
from fastapi.responses import FileResponse

@app.get("/ui")
def frontend():
    return FileResponse("static/index.html")
```

---

### Task 5: 知识库扩充

**Files:**
- Create: `data/md/python_basics.md` — Python 基础（变量、函数、类、模块）
- Create: `data/md/fastapi_qa.md` — FastAPI 常见问题（路由、依赖注入、中间件）

内容要求：每个文件 10+ 段落，按空行分隔，覆盖常见问答场景。

---

### Task 6: POST 查询接口改造

- [ ] **Step 1: 更新 QueryRequest 模型，增加 method 和 min_score**

```python
class QueryRequest(BaseModel):
    query: str
    top_k: int = DEFAULT_TOP_K
    tag: str = DEFAULT_TAG
    method: str = "tfidf"
    min_score: float = 0.0
```

- [ ] **Step 2: 改造 POST /query 传入 method 和 min_score**

```python
@app.post("/query")
def post_query(query_request: QueryRequest):
    result = run_search(
        query_text=query_request.query,
        top_k=query_request.top_k,
        method=query_request.method,
        min_score=query_request.min_score
    )
    # ... 保存历史 ...
```

---

### 执行顺序

```
Task 2 (settings) ──┐
                     ├──→ Task 1 (qa_engine) ──→ Task 3 (app.py) ──→ Task 6 (POST改造)
Task 5 (知识库) ────┘                              │
                                                   └──→ Task 4 (前端页面)
```

**依赖关系：**
- Task 1 无依赖
- Task 2 无依赖（可并行）
- Task 3 依赖 Task 1 + Task 2
- Task 4 依赖 Task 3
- Task 5 无依赖（可并行）
- Task 6 依赖 Task 3
