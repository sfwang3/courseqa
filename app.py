# app.py

import os

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel

from api.stats_api import stats_router

from config.settings import DEFAULT_TOP_K, DEFAULT_TAG, DATA_DIR, MD_DIR
from core.qa_engine import (
    read_markdown_documents,
    split_into_chunks,
    build_tfidf_index,
    search_tfidf,
    search_count,
    prepare_bm25,
    search_bm25,
)
from api.history_api import (
    add_history,
    get_all_history,
    search_history,
    filter_history_by_time,
    delete_history,
    clear_history,
    search_history_by_tag
)
from utils.file_handler import export_history_to_csv
from utils.logger import logger

# ============================================================
# 1. 创建 FastAPI 应用
# ============================================================

app = FastAPI(
    title="CourseQA API",
    description="课程问答系统：基于 Markdown 知识库的问答检索系统，"
                "提供检索、历史记录、日志、统计与可视化功能",
    version="12.0"
)

app.include_router(stats_router)

app.mount("/static", StaticFiles(directory="static"), name="static")

# ============================================================
# 2. 全局变量
# ============================================================

chunks = []
tfidf_vectorizer = None
tfidf_matrix = None
bm25_idf = None
bm25_avgdl = None
bm25_tokenized_texts = None

# ============================================================
# 3. 请求体模型
# ============================================================

class QueryRequest(BaseModel):
    query: str
    top_k: int = DEFAULT_TOP_K
    tag: str = DEFAULT_TAG
    method: str = "tfidf"
    min_score: float = 0.0


class BatchQueryRequest(BaseModel):
    queries: list[str]
    top_k: int = DEFAULT_TOP_K
    method: str = "tfidf"
    min_score: float = 0.0

# ============================================================
# 4. 启动时加载索引
# ============================================================

def load_index():
    """
    启动服务时预加载 Markdown 文档与 TF-IDF 索引。
    完整流程：Markdown 文件 → 读取文本 → 切分 chunks → 构建 TF-IDF index
    """

    global chunks, tfidf_vectorizer, tfidf_matrix

    logger.info("开始加载 CourseQA 索引")

    documents = read_markdown_documents()
    chunks = split_into_chunks(documents)
    tfidf_vectorizer, tfidf_matrix = build_tfidf_index(chunks)
    bm25_result = prepare_bm25(chunks)
    globals()["bm25_idf"], globals()["bm25_avgdl"], globals()["bm25_tokenized_texts"] = bm25_result

    if tfidf_vectorizer is not None and tfidf_matrix is not None:
        logger.info("CourseQA 索引加载成功")
    else:
        logger.warning("CourseQA 索引加载失败或数据为空")

load_index()

logger.info("CourseQA 服务启动成功")

# ============================================================
# 5. 通用查询函数
# ============================================================

METHODS = {"tfidf", "count", "bm25"}

def run_search(query_text: str, top_k: int, method: str = "tfidf", min_score: float = 0.0):
    """
    通用检索函数，支持 TF-IDF / Count / BM25 三种方法。
    流程：输入 query → 计算相似度 → 返回 TopK → API 输出
    """

    if tfidf_vectorizer is None or tfidf_matrix is None:
        logger.error("索引未加载，无法执行查询")
        raise HTTPException(
            status_code=500,
            detail="索引未加载，请检查 data/md/ 目录中是否有 Markdown 文件"
        )

    query_text = query_text.strip()

    if not query_text:
        logger.warning("用户提交了空 query")
        raise HTTPException(
            status_code=400,
            detail="query 不能为空"
        )

    if top_k <= 0:
        logger.warning(f"非法 top_k：{top_k}")
        raise HTTPException(
            status_code=400,
            detail="top_k 必须是大于 0 的整数"
        )

    if method not in METHODS:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的检索方法: {method}，可选: {', '.join(sorted(METHODS))}"
        )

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
            return {
                "query": query_text,
                "top_k": top_k,
                "method": method,
                "min_score": min_score,
                "hit_count": 0,
                "hits": [],
                "message": msg
            }

        logger.info(f"查询完成，返回 {len(hits)} 条结果")
        return {
            "query": query_text,
            "top_k": top_k,
            "method": method,
            "min_score": min_score,
            "hit_count": len(hits),
            "hits": hits
        }

    except ValueError as e:
        logger.error(f"查询参数错误：{e}")
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

    except Exception as e:
        logger.error(f"检索异常：{e}")
        raise HTTPException(
            status_code=500,
            detail="检索失败"
        )

# ============================================================
# 6. 根路径
# ============================================================

@app.get("/")
def root():
    return {
        "message": "欢迎使用 CourseQA API — 基于 Markdown 知识库的问答检索系统",
        "docs": "/docs"
    }

# ============================================================
# 7. 健康检查接口
# ============================================================

@app.get("/health")
def health():
    """
    健康检查接口。
    返回服务运行状态、索引加载状态和 chunk 数量。
    """

    return {
        "ok": True,
        "index_loaded": tfidf_vectorizer is not None and tfidf_matrix is not None,
        "chunk_count": len(chunks)
    }

# ============================================================
# 8. 知识库文件列表
# ============================================================

@app.get("/documents")
def list_documents():
    """显示当前 data/md/ 目录下有哪些 Markdown 文件。"""
    if not os.path.exists(MD_DIR):
        return {"files": [], "count": 0, "message": "知识库目录不存在"}
    files = []
    for f in sorted(os.listdir(MD_DIR)):
        if f.endswith(".md"):
            fpath = os.path.join(MD_DIR, f)
            size = os.path.getsize(fpath)
            files.append({"filename": f, "size_bytes": size})
    return {"files": files, "count": len(files)}

# ============================================================
# 9. GET 查询接口
# ============================================================

@app.get("/query")
def get_query(query: str, top_k: int = DEFAULT_TOP_K, method: str = "tfidf", min_score: float = 0.0):
    """
    GET 查询接口。
    示例：/query?query=Python&top_k=3&method=tfidf&min_score=0.0
    """

    logger.info(f"收到查询：{query} (method={method}, min_score={min_score})")

    result = run_search(
        query_text=query,
        top_k=top_k,
        method=method,
        min_score=min_score
    )

    success, limit_warning = add_history(
        query=query,
        top_k=top_k,
        result=result,
        tag=DEFAULT_TAG
    )

    if limit_warning:
        result["warning"] = limit_warning

    return result

# ============================================================
# 10. POST 查询接口
# ============================================================

@app.post("/query")
def post_query(query_request: QueryRequest):
    """
    POST 查询接口。
    请求体示例：
    {
        "query": "FastAPI 是什么？",
        "top_k": 3,
        "tag": "Python"
    }
    """

    query = query_request.query
    top_k = query_request.top_k
    tag = query_request.tag

    logger.info(f"收到用户查询：{query}")

    result = run_search(
        query_text=query,
        top_k=top_k,
        method=query_request.method,
        min_score=query_request.min_score
    )

    add_history(
        query=query,
        top_k=top_k,
        result=result,
        tag=tag
    )

    return result

# ============================================================
# 11. 批量查询接口
# ============================================================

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

# ============================================================
# 12. 方法对比接口
# ============================================================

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

# ============================================================
# 13. 重建索引接口
# ============================================================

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

# ============================================================
# 14. 查看全部历史记录
# ============================================================

@app.get("/history")
def history():
    """
    查看全部历史记录。
    """

    all_history = get_all_history()

    return {
        "count": len(all_history),
        "history": all_history
    }

# ============================================================
# 14. 按关键词查询历史记录
# ============================================================

@app.get("/history/search")
def history_search(keyword: str):
    """
    按关键词查询历史记录。
    示例：/history/search?keyword=FastAPI
    """

    results = search_history(keyword)

    return {
        "keyword": keyword,
        "count": len(results),
        "results": results
    }

# ============================================================
# 15. 按时间筛选历史记录
# ============================================================

@app.get("/history/time")
def history_time(start_time: str, end_time: str):
    """
    按时间范围筛选历史记录。
    时间格式：2026-03-15 14:30:00
    """

    results = filter_history_by_time(
        start_time=start_time,
        end_time=end_time
    )

    return {
        "start_time": start_time,
        "end_time": end_time,
        "count": len(results),
        "results": results
    }

# ============================================================
# 16. 按标签查询历史记录 (升级功能)
# ============================================================

@app.get("/history/tag")
def history_tag_search(tag: str):
    """
    按标签查询历史记录。
    示例：/history/tag?tag=Python
    """
    results = search_history_by_tag(tag)

    return {
        "tag": tag,
        "count": len(results),
        "results": results
    }

# ============================================================
# 17. 导出历史记录为 CSV (升级功能)
# ============================================================

@app.get("/history/export")
def history_export():
    """
    导出所有历史记录为 CSV 文件。
    """
    all_history = get_all_history()
    export_file_path = os.path.join(DATA_DIR, "history_export.csv")

    if not all_history:
        return {
            "ok": False,
            "message": "历史记录为空，无法导出"
        }

    success = export_history_to_csv(all_history, export_file_path)

    if success:
        return {
            "ok": True,
            "message": f"历史记录已成功导出到 {export_file_path}",
            "path": export_file_path
        }

    raise HTTPException(
        status_code=500,
        detail="历史记录导出失败"
    )

# ============================================================
# 18. 删除单条历史记录
# ============================================================

@app.delete("/history/{record_id}")
def history_delete(record_id: int):
    """
    根据 id 删除单条历史记录。
    """

    success = delete_history(record_id)

    if success:
        return {
            "message": f"历史记录 {record_id} 已删除"
        }

    raise HTTPException(
        status_code=404,
        detail="未找到该历史记录"
    )

# ============================================================
# 19. 清空全部历史记录
# ============================================================

@app.delete("/history")
def history_clear():
    """
    清空全部历史记录。
    """

    success = clear_history()

    if success:
        return {
            "message": "全部历史记录已清空"
        }

    raise HTTPException(
        status_code=500,
        detail="清空历史记录失败"
    )

# ============================================================
# 20. 前端页面
# ============================================================

@app.get("/ui")
def frontend():
    """返回前端问答页面。"""
    return FileResponse("static/index.html")
