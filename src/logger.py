# -*-coding: utf-8-*-
"""
/**
 * 标题: logger
 * 说明: 全局日志模块，统一配置日志格式、级别和输出目标（控制台 + 文件滚动）
 * 时间: 2026-05-24
 * @author: zhoujunyu
 */
"""

import logging
import os
import sys
import io
from logging.handlers import RotatingFileHandler

# 日志文件存放在与 config.json 相同的用户目录下
_LOG_DIR = os.path.join(os.path.expanduser("~"), ".clipboard_ocr")
_LOG_FILE = os.path.join(_LOG_DIR, "app.log")

# 日志格式：时间 | 级别 | 模块名 | 消息
_LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s"
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# 是否已初始化（防止重复配置）
_initialized = False


def init(level: int = logging.DEBUG):
    """
    初始化全局日志系统（程序启动时调用一次）
    - 控制台：INFO 及以上
    - 文件：DEBUG 及以上，最大 2MB，保留 3 个备份
    :param level: 根日志级别，默认 DEBUG
    """
    global _initialized
    if _initialized:
        return
    _initialized = True

    # 确保日志目录存在
    os.makedirs(_LOG_DIR, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)

    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_DATE_FORMAT)

    # ── 控制台 Handler（INFO+，便于开发时实时查看）
    # 强制 UTF-8 输出，避免 Windows cmd/PowerShell 中文乱码
    try:
        utf8_stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    except AttributeError:
        # 已经是 TextIOWrapper（某些 IDE 环境）
        utf8_stdout = sys.stdout
    console_handler = logging.StreamHandler(utf8_stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    # ── 文件 Handler（DEBUG+，滚动写入，单文件最大 2MB，保留 3 份）
    file_handler = RotatingFileHandler(
        _LOG_FILE,
        maxBytes=2 * 1024 * 1024,  # 2 MB
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """
    获取指定名称的子日志器（各模块使用此方法获取自己的 logger）
    :param name: 模块名，通常传入 __name__
    :return: logging.Logger 实例
    """
    return logging.getLogger(name)


def get_log_path() -> str:
    """
    返回当前日志文件的完整路径（供 UI 展示或外部访问）
    :return: 日志文件绝对路径
    """
    return _LOG_FILE
