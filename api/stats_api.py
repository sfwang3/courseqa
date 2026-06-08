# api/stats_api.py

from fastapi import APIRouter
from stats.history_stats import (
    load_flat_history,
    get_daily_counts,
    get_top_questions,
    get_subject_counts
)

stats_router = APIRouter()


@stats_router.get("/stats")
def stats_summary():
    """
    返回历史记录的统计数据。
    与 stats_visual.py 的区别：
    - stats_api.py：对外提供 HTTP JSON 接口
    - stats_visual.py：本地读取 history.json 并用 Plotly 绘图
    """
    history = load_flat_history()

    return {
        "total_questions": len(history),
        "daily_counts": get_daily_counts(history).to_dict(orient="records"),
        "top20_questions": get_top_questions(history).to_dict(orient="records"),
        "subject_counts": get_subject_counts(history).to_dict(orient="records")
    }
