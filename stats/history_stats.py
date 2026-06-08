# stats/history_stats.py

import json
import os
import pandas as pd
from collections import Counter

# 从集中配置读取历史记录文件路径（绝对路径，不依赖 CWD）
from config.settings import HISTORY_FILE_PATH as HISTORY_FILE


def load_flat_history():
    """
    读取最新格式的历史记录列表

    返回：
        list: 历史记录，每个元素是一个字典
    """
    if not os.path.exists(HISTORY_FILE):
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            history = json.load(f)
    except Exception as e:
        print(f"读取历史失败: {e}")
        return []

    return history


def get_daily_counts(history):
    """
    按天统计每日提问量

    参数：
        history (list): 历史记录列表，每条记录包含 time 字段

    返回：
        pd.DataFrame: 两列 DataFrame，date 表示日期，count 表示该天提问次数
    """
    dates = [record["time"][:10] for record in history]
    counter = Counter(dates)
    df = pd.DataFrame(sorted(counter.items()), columns=["date", "count"])
    return df


def get_top_questions(history, top_n=20):
    """
    统计 TopN 高频问题

    参数：
        history (list): 历史记录列表，每条记录包含 query 字段
        top_n (int): 返回出现次数最多的前 N 个问题

    返回：
        pd.DataFrame: 两列 DataFrame，question 表示问题文本，count 表示出现次数
    """
    queries = [record["query"] for record in history]
    counter = Counter(queries)
    df = pd.DataFrame(counter.most_common(top_n), columns=["question", "count"])
    return df


def filter_history_by_range(history, start_date=None, end_date=None):
    """
    按日期范围筛选历史记录

    参数：
        history (list): 原始历史记录
        start_date (str): 开始日期，如 "2026-05-01"
        end_date (str): 结束日期，如 "2026-05-10"

    返回：
        list: 筛选后的历史记录
    """
    if not start_date and not end_date:
        return history

    filtered = []
    for record in history:
        record_date = record["time"][:10]

        if start_date and record_date < start_date:
            continue
        if end_date and record_date > end_date:
            continue

        filtered.append(record)

    return filtered


def get_subject_counts(history):
    """
    统计各科目分布

    参数：
        history (list): 历史记录列表，每条记录包含 tag 字段

    返回：
        pd.DataFrame: 两列 DataFrame，subject 表示科目名称，count 表示该科目出现次数
    """
    tags = [record.get("tag", "未知") for record in history]
    counter = Counter(tags)
    df = pd.DataFrame(counter.items(), columns=["subject", "count"])
    return df
