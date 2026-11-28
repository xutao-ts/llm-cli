"""日志初始化：完整请求/回复流程只写文件，stderr 仅保留警告与错误。"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

MAX_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 5


def setup_logger(
    level: str = "INFO",
    log_file: str | None = "logs/llm_cli.log",
) -> logging.Logger:
    """初始化 logger，避免重复添加 handler。

    - 文件 handler：记录 ``level`` 及以上的完整流程（请求、状态码、回复内容）；
    - stderr handler：仅输出 WARNING 及以上，避免干扰 CLI 正常输出。

    ``log_file`` 为空时只保留 stderr（仅警告与错误）。
    """
    logger = logging.getLogger("llm_cli")
    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    stream_handler = logging.StreamHandler(stream=sys.stderr)
    stream_handler.setLevel(logging.WARNING)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    if log_file:
        path = Path(log_file)
        path.parent.mkdir(parents=True, exist_ok=True)
        file_handler = RotatingFileHandler(
            path,
            maxBytes=MAX_BYTES,
            backupCount=BACKUP_COUNT,
            encoding="utf-8",
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    logger.setLevel(level.upper())
    logger.propagate = False
    return logger
