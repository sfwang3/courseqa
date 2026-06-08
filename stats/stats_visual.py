# stats/stats_visual.py

import plotly.graph_objects as go
from stats.history_stats import (
    load_flat_history,
    get_daily_counts,
    get_top_questions,
    get_subject_counts,
    filter_history_by_range
)


def visualize_history(start_date=None, end_date=None):
    """
    读取历史记录，并生成三类可视化图表。

    图表包括：
        1. 每日提问量柱状图
        2. Top20 高频问题水平条形图
        3. 科目分类饼图 / 环形图
    """

    history = load_flat_history()

    if start_date or end_date:
        history = filter_history_by_range(history, start_date, end_date)
        print(f"--- 已开启时间筛选: {start_date or '不限'} 至 {end_date or '不限'} ---")
        print(f"--- 筛选后记录条数: {len(history)} ---")

    if not history:
        print("没有历史记录")
        return

    # 1. 每日提问量柱状图
    daily_df = get_daily_counts(history)

    if not daily_df.empty:
        fig_daily = go.Figure(
            go.Bar(
                x=daily_df["date"],
                y=daily_df["count"],
                name="每日提问量",
                text=daily_df["count"],
                textposition='auto',
                marker_color='royalblue',
                hovertemplate="<b>日期</b>: %{x}<br><b>提问数</b>: %{y}次<extra></extra>"
            )
        )

        fig_daily.update_layout(
            title={
                'text': "CourseQA 系统活跃度分析 (每日提问趋势)",
                'y': 0.9,
                'x': 0.5,
                'xanchor': 'center',
                'yanchor': 'top'
            },
            xaxis_title="日期 (YYYY-MM-DD)",
            yaxis_title="提问量 (次)",
            template="plotly_white",
            bargap=0.3
        )

        fig_daily.show()

    # 2. Top20 高频问题水平条形图
    top_df = get_top_questions(history)

    if not top_df.empty:
        fig_top20 = go.Figure(
            go.Bar(
                x=top_df["count"],
                y=top_df["question"],
                orientation="h",
                name="Top20问题"
            )
        )

        fig_top20.update_layout(
            title="Top20 高频问题",
            xaxis_title="次数",
            yaxis_title="问题"
        )

        fig_top20.show()

    # 3. 科目分类统计环形图
    subject_df = get_subject_counts(history)

    if not subject_df.empty:
        fig_subject = go.Figure(
            go.Pie(
                labels=subject_df["subject"],
                values=subject_df["count"],
                hole=0.4,
                textinfo='percent+label',
                marker=dict(line=dict(color='#000000', width=1)),
                hovertemplate="<b>科目</b>: %{label}<br><b>数量</b>: %{value}个<br><b>占比</b>: %{percent}<extra></extra>"
            )
        )

        fig_subject.update_layout(
            title={
                'text': "课程问答数据分布 (按科目分类)",
                'y': 0.9,
                'x': 0.5,
                'xanchor': 'center',
                'yanchor': 'top'
            },
            legend_title="科目列表",
            template="plotly_white"
        )

        fig_subject.show()


if __name__ == "__main__":
    import sys

    start = None
    end = None

    if len(sys.argv) >= 2:
        start = sys.argv[1]
    if len(sys.argv) >= 3:
        end = sys.argv[2]

    visualize_history(start_date=start, end_date=end)
