# utils/logger.py

import logging
import os

from config.settings import LOG_DIR, LOG_FILE_PATH, LOG_LEVEL

# ============================================================
# 1. 确保日志目录存在
# ============================================================

os.makedirs(LOG_DIR, exist_ok=True)

# ============================================================
# 2. 创建项目统一使用的 logger
# ============================================================

logger = logging.getLogger("courseqa")

# ============================================================
# 3. 设置日志等级
# ============================================================

logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

# ============================================================
# 4. 避免重复添加 handler
# ============================================================

if not logger.handlers:

    # 日志格式（包含文件名和行号，便于调试）
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s"
    )

    # 写入日志文件
    file_handler = logging.FileHandler(
        LOG_FILE_PATH,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    # 同时输出到控制台
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # 添加到 logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
