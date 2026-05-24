# -*-coding: utf-8-*-
# 标题: main
# 说明: 程序入口，初始化并启动剪贴板监听和系统托盘
# 时间: 2026-05-23
# @author: zhoujunyu

import sys
import os
import threading

# 将 src 目录加入模块搜索路径（兼容开发和打包环境）
if getattr(sys, "frozen", False):
    _src_dir = os.path.dirname(sys.executable)
else:
    _src_dir = os.path.dirname(os.path.abspath(__file__))

if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

# ── 最先初始化日志，确保后续所有模块都能写入日志 ──
import logger
logger.init()
_log = logger.get_logger(__name__)

import config
import notifier
import clipboard_monitor
import tray_icon
import ocr_router


def _check_first_run():
    """
    首次运行时检查是否已有可用引擎，给出友好提示
    """
    status = ocr_router.get_engine_status()
    _log.info(
        "引擎状态检查 → current=%s | baidu_ready=%s | tesseract_ready=%s",
        status["current"], status["baidu_ready"], status["tesseract_ready"],
    )

    if not ocr_router.is_any_configured():
        _log.warning("未检测到任何可用OCR引擎，弹出引导提示")
        notifier.notify_info(
            "欢迎使用截图OCR助手！\n"
            "当前为自动模式，可选择以下任一方式开始使用：\n"
            "1. 安装 Tesseract OCR（完全离线）\n"
            "2. 右键托盘图标 → ⚙ 设置 API Key（百度云在线）"
        )
    else:
        _log.info("已检测到可用引擎，程序正常启动")


def main():
    """
    程序主入口：
    1. 在后台线程启动剪贴板监听
    2. 在主线程运行系统托盘（pystray要求在主线程）
    """
    _log.info("=" * 50)
    _log.info("截图OCR助手 启动")
    _log.info("日志文件: %s", logger.get_log_path())
    _log.info("=" * 50)

    # 首次运行提示
    _check_first_run()

    # 在后台线程中启动剪贴板监听（Win32消息循环阻塞）
    _log.info("启动剪贴板监听线程...")
    monitor_thread = threading.Thread(
        target=clipboard_monitor.start,
        daemon=True,
        name="ClipboardMonitor",
    )
    monitor_thread.start()
    _log.info("剪贴板监听线程已启动，PID=%s", os.getpid())

    # 主线程运行系统托盘（阻塞至退出）
    _log.info("启动系统托盘图标（主线程阻塞）")
    tray_icon.start()

    _log.info("程序已退出")


if __name__ == "__main__":
    main()
