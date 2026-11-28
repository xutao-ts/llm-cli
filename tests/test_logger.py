"""日志初始化单测：完整流程写文件，stderr 只保留警告与错误。"""

from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from llm_cli.logger import BACKUP_COUNT, MAX_BYTES, setup_logger


def _reset_logger() -> None:
    logger = logging.getLogger("llm_cli")
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def test_info_written_to_file_only(tmp_path, capsys):
    _reset_logger()
    log_file = tmp_path / "nested" / "cli.log"
    logger = setup_logger("INFO", str(log_file))
    try:
        logger.info("request content")
        for handler in logger.handlers:
            handler.flush()
    finally:
        _reset_logger()

    assert log_file.exists()
    content = log_file.read_text(encoding="utf-8")
    assert "INFO" in content
    assert "request content" in content
    assert capsys.readouterr().err == ""


def test_error_written_to_file_and_stderr(tmp_path, capsys):
    _reset_logger()
    log_file = tmp_path / "cli.log"
    logger = setup_logger("INFO", str(log_file))
    try:
        logger.error("boom 401")
        for handler in logger.handlers:
            handler.flush()
    finally:
        _reset_logger()

    assert "boom 401" in log_file.read_text(encoding="utf-8")
    assert "boom 401" in capsys.readouterr().err


def test_rotating_file_handler_config(tmp_path):
    _reset_logger()
    logger = setup_logger("DEBUG", str(tmp_path / "cli.log"))
    try:
        assert logger.level == logging.DEBUG
        file_handlers = [
            handler for handler in logger.handlers if isinstance(handler, RotatingFileHandler)
        ]
        assert len(file_handlers) == 1
        assert file_handlers[0].maxBytes == MAX_BYTES == 5 * 1024 * 1024
        assert file_handlers[0].backupCount == BACKUP_COUNT == 5
    finally:
        _reset_logger()


def test_empty_log_file_keeps_stderr_errors_only(tmp_path, capsys):
    _reset_logger()
    logger = setup_logger("INFO", "")
    try:
        logger.info("silent info")
        logger.error("visible error")
        for handler in logger.handlers:
            handler.flush()
    finally:
        _reset_logger()

    assert all(not isinstance(h, RotatingFileHandler) for h in logger.handlers)
    err = capsys.readouterr().err
    assert "visible error" in err
    assert "silent info" not in err
