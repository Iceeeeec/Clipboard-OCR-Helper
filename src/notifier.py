# -*-coding: utf-8-*-
# 标题: notifier
# 说明: Windows系统通知模块，显示OCR识别结果状态
# 时间: 2026-05-23
# @author: zhoujunyu

import threading
from plyer import notification
import config

# 应用名称
APP_NAME = "截图OCR助手"


def _notify(title: str, message: str, timeout: int = 4):
    """
    在后台线程中发送系统通知（避免阻塞主线程）
    :param title: 通知标题
    :param message: 通知内容
    :param timeout: 通知显示时长（秒）
    """
    if not config.get("show_notification", True):
        return

    def _send():
        try:
            notification.notify(
                title=title,
                message=message,
                app_name=APP_NAME,
                timeout=timeout,
            )
        except Exception:
            pass  # 通知失败不影响主流程

    t = threading.Thread(target=_send, daemon=True)
    t.start()


def notify_processing():
    """
    OCR识别开始通知（API有网络延迟，立即告知用户"正在处理"）
    """
    _notify(
        title=f"🔍 {APP_NAME}",
        message="检测到截图，正在识别文字...",
        timeout=3,
    )


def notify_success(char_count: int):
    """
    OCR识别成功通知
    :param char_count: 识别到的字符数
    """
    _notify(
        title=f"✅ {APP_NAME}",
        message=f"识别完成！共 {char_count} 个字符，已复制到剪贴板",
    )


def notify_error(error_msg: str):
    """
    OCR识别失败通知
    :param error_msg: 错误信息
    """
    _notify(
        title=f"❌ {APP_NAME}",
        message=f"识别失败: {error_msg[:80]}",
    )


def notify_info(message: str):
    """
    普通信息通知
    :param message: 通知内容
    """
    _notify(title=APP_NAME, message=message)
