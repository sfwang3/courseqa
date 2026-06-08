# app_ui.py
# CourseQA Gradio 前端界面
# 启动方式: python app_ui.py
# 或嵌入 FastAPI: 访问 http://127.0.0.1:7860

import gradio as gr
from core.qa_engine import (
    read_markdown_documents,
    split_into_chunks,
    build_tfidf_index,
    search_tfidf,
    search_count,
    prepare_bm25,
    search_bm25,
    shorten_text,
)

# ============================================================
# 1. 全局索引（启动时一次性加载）
# ============================================================

chunks = []
tfidf_vectorizer = None
tfidf_matrix = None
bm25_idf = None
bm25_avgdl = None
bm25_tokenized_texts = None


def load_index():
    global chunks, tfidf_vectorizer, tfidf_matrix
    global bm25_idf, bm25_avgdl, bm25_tokenized_texts

    documents = read_markdown_documents()
    chunks = split_into_chunks(documents)
    tfidf_vectorizer, tfidf_matrix = build_tfidf_index(chunks)
    bm25_idf, bm25_avgdl, bm25_tokenized_texts = prepare_bm25(chunks)

    return f"索引加载完成，共 {len(chunks)} 个文本块"


# ============================================================
# 2. 单条检索
# ============================================================

def single_search(query, method, top_k, min_score):
    if not query.strip():
        return "请输入查询问题"

    try:
        if method == "TF-IDF":
            hits = search_tfidf(query, tfidf_vectorizer, tfidf_matrix, chunks, top_k, min_score)
        elif method == "Count":
            hits = search_count(query, chunks, top_k, min_score)
        elif method == "BM25":
            hits = search_bm25(query, bm25_idf, bm25_avgdl, bm25_tokenized_texts, chunks, top_k, min_score)

        if not hits:
            if min_score > 0:
                return "## 知识库中可能没有相关内容\n\n（相似度低于阈值）"
            return "未找到相关结果"

        # 构建 Markdown 格式的结果
        md = f"## {method} 检索结果（命中 {len(hits)} 条）\n\n"
        for i, h in enumerate(hits, 1):
            score_str = f"{h['score']:.4f}" if isinstance(h['score'], float) else str(h['score'])
            md += f"### [{i}] 分数: {score_str}\n"
            md += f"**来源:** {h['doc']} 第 {h['pid']} 段\n\n"
            md += f"{h['text']}\n\n---\n\n"

        return md

    except Exception as e:
        return f"检索出错: {str(e)}"


# ============================================================
# 3. 三种方法对比
# ============================================================

def compare_search(query, top_k, min_score):
    if not query.strip():
        return "请输入查询问题"

    results = {}
    for method_name, search_fn in [
        ("TF-IDF", lambda q, k, s: search_tfidf(q, tfidf_vectorizer, tfidf_matrix, chunks, k, s)),
        ("Count", lambda q, k, s: search_count(q, chunks, k, s)),
        ("BM25", lambda q, k, s: search_bm25(q, bm25_idf, bm25_avgdl, bm25_tokenized_texts, chunks, k, s)),
    ]:
        try:
            hits = search_fn(query, top_k, min_score)
            results[method_name] = hits
        except Exception as e:
            results[method_name] = [{"error": str(e)}]

    # 构建对比 Markdown
    md = f"## 三种方法对比结果\n\n"
    md += f"**查询:** {query}\n\n"

    for method_name in ["TF-IDF", "Count", "BM25"]:
        hits = results[method_name]
        md += f"### {method_name}\n\n"
        if not hits:
            md += "无结果\n\n"
        elif isinstance(hits[0], dict) and "error" in hits[0]:
            md += f"错误: {hits[0]['error']}\n\n"
        else:
            md += f"| 排名 | 分数 | 来源 | 内容预览 |\n"
            md += f"|------|------|------|----------|\n"
            for i, h in enumerate(hits[:5], 1):
                score_str = f"{h['score']:.4f}" if isinstance(h['score'], float) else str(h['score'])
                text_preview = h['text'][:60].replace("|", "\\|")
                md += f"| {i} | {score_str} | {h['doc']}#{h['pid']} | {text_preview}... |\n"
            md += "\n"

    return md


# ============================================================
# 4. 批量检索
# ============================================================

def batch_search(queries_text, method, top_k, min_score):
    if not queries_text.strip():
        return "请输入查询问题"

    queries = [q.strip() for q in queries_text.strip().split("\n") if q.strip()]
    if not queries:
        return "没有有效的查询"

    md = f"## 批量检索结果（共 {len(queries)} 个问题）\n\n"

    for i, query in enumerate(queries, 1):
        try:
            if method == "TF-IDF":
                hits = search_tfidf(query, tfidf_vectorizer, tfidf_matrix, chunks, top_k, min_score)
            elif method == "Count":
                hits = search_count(query, chunks, top_k, min_score)
            elif method == "BM25":
                hits = search_bm25(query, bm25_idf, bm25_avgdl, bm25_tokenized_texts, chunks, top_k, min_score)

            md += f"### {i}. {query}\n\n"
            if not hits:
                md += "无结果\n\n"
            else:
                for h in hits[:3]:
                    score_str = f"{h['score']:.4f}" if isinstance(h['score'], float) else str(h['score'])
                    md += f"- **{score_str}** [{h['doc']}#{h['pid']}] {h['text'][:80]}...\n"
                md += "\n"

        except Exception as e:
            md += f"### {i}. {query}\n\n出错: {str(e)}\n\n"

    return md


# ============================================================
# 5. 构建 Gradio 界面
# ============================================================

def build_ui():
    """构建 Gradio 界面"""

    with gr.Blocks(
        title="CourseQA 问答检索系统",
    ) as demo:

        gr.Markdown(
            """
            # CourseQA 问答检索系统
            **基于 Markdown 知识库的多方法智能问答** — 支持 TF-IDF / Count / BM25 三种检索算法
            """
        )

        with gr.Tabs():
            # ---- Tab 1: 单条检索 ----
            with gr.Tab("单条检索"):
                with gr.Row():
                    query_input = gr.Textbox(
                        label="输入问题",
                        placeholder="例如：Python 变量需要声明类型吗？",
                        lines=2,
                    )
                with gr.Row():
                    method_dropdown = gr.Dropdown(
                        choices=["TF-IDF", "Count", "BM25"],
                        value="TF-IDF",
                        label="检索方法",
                    )
                    top_k_slider = gr.Slider(
                        minimum=1, maximum=20, value=5, step=1,
                        label="Top K（返回条数）",
                    )
                    min_score_slider = gr.Slider(
                        minimum=0.0, maximum=1.0, value=0.0, step=0.05,
                        label="最低相似度阈值",
                    )
                search_btn = gr.Button("检索", variant="primary")
                single_output = gr.Markdown(label="检索结果")

                search_btn.click(
                    fn=single_search,
                    inputs=[query_input, method_dropdown, top_k_slider, min_score_slider],
                    outputs=single_output,
                )

            # ---- Tab 2: 三种方法对比 ----
            with gr.Tab("三种方法对比"):
                gr.Markdown("使用同一问题，分别展示 TF-IDF、Count、BM25 的返回结果")
                compare_query = gr.Textbox(
                    label="输入问题",
                    placeholder="例如：FastAPI 是什么？",
                    lines=2,
                )
                with gr.Row():
                    compare_top_k = gr.Slider(
                        minimum=1, maximum=20, value=5, step=1,
                        label="Top K",
                    )
                    compare_min_score = gr.Slider(
                        minimum=0.0, maximum=1.0, value=0.0, step=0.05,
                        label="最低相似度阈值",
                    )
                compare_btn = gr.Button("开始对比", variant="primary")
                compare_output = gr.Markdown(label="对比结果")

                compare_btn.click(
                    fn=compare_search,
                    inputs=[compare_query, compare_top_k, compare_min_score],
                    outputs=compare_output,
                )

            # ---- Tab 3: 批量检索 ----
            with gr.Tab("批量检索"):
                gr.Markdown("每行输入一个问题，支持批量检索")
                batch_input = gr.Textbox(
                    label="输入问题（每行一个）",
                    placeholder="Python 变量需要声明类型吗\nFastAPI 如何定义路由\n什么是列表推导式",
                    lines=6,
                )
                with gr.Row():
                    batch_method = gr.Dropdown(
                        choices=["TF-IDF", "Count", "BM25"],
                        value="TF-IDF",
                        label="检索方法",
                    )
                    batch_top_k = gr.Slider(
                        minimum=1, maximum=20, value=3, step=1,
                        label="Top K",
                    )
                    batch_min_score = gr.Slider(
                        minimum=0.0, maximum=1.0, value=0.0, step=0.05,
                        label="最低相似度阈值",
                    )
                batch_btn = gr.Button("批量检索", variant="primary")
                batch_output = gr.Markdown(label="批量结果")

                batch_btn.click(
                    fn=batch_search,
                    inputs=[batch_input, batch_method, batch_top_k, batch_min_score],
                    outputs=batch_output,
                )

        gr.Markdown(
            """
            ---
            *CourseQA v12.0 — FastAPI + scikit-learn + Gradio*
            """
        )

    return demo


# ============================================================
# 6. 启动入口
# ============================================================

if __name__ == "__main__":
    print("正在加载索引...")
    status = load_index()
    print(status)

    demo = build_ui()
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=False,
        show_error=True,
        theme=gr.themes.Soft(),
    )
