# -*-coding: utf-8-*-
# 标题: clipboard_monitor
# 说明: 剪贴板监听模块，使用Win32 API事件驱动监听截图复制操作
# 时间: 2026-05-23
# @author: zhoujunyu

import threading
import ctypes
import win32gui
import win32con
import win32clipboard
from PIL import ImageGrab
import ocr_router
import notifier
import config
import logger

_log = logger.get_logger(__name__)

# WM_CLIPBOARDUPDATE 消息码（Win Vista+）
WM_CLIPBOARDUPDATE = 0x031D

# 全局状态
_is_processing = False     # 防止并发重复处理
_clipboard_lock = threading.Lock()
_last_image_hash = None    # 记录上次图片hash，避免重复识别


def _get_clipboard_image():
    """
    从剪贴板获取图片，返回PIL Image或None
    :return: PIL.Image 或 None
    """
    try:
        image = ImageGrab.grabclipboard()
        if image is not None and hasattr(image, "size"):
            return image
    except Exception:
        pass
    return None


def _image_hash(image) -> int:
    """
    计算图片简单hash用于去重（取图片字节的hash）
    :param image: PIL Image对象
    :return: hash值
    """
    import io
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    return hash(buf.getvalue())


def _on_clipboard_changed():
    """
    剪贴板变化处理函数，在独立线程中执行OCR
    """
    global _is_processing, _last_image_hash

    _log.debug("剪贴板变化事件触发")

    # 未启用则跳过
    if not config.get("enabled", True):
        _log.debug("监听已暂停，跳过本次事件")
        return

    # 未配置任何引擎则提示
    if not ocr_router.is_any_configured():
        notifier.notify_info("请安装 Tesseract 或配置百度OCR API Key")
        return

    # 防止并发
    with _clipboard_lock:
        if _is_processing:
            return
        _is_processing = True

    def _run():
        global _is_processing, _last_image_hash
        try:
            image = _get_clipboard_image()
            if image is None:
                _log.debug("剪贴板内容不是图片，跳过")
                return

            # 去重：避免OCR结果写回剪贴板又触发一次
            img_hash = _image_hash(image)
            if img_hash == _last_image_hash:
                _log.debug("图片与上次相同（hash重复），跳过")
                return
            _last_image_hash = img_hash

            _log.info("检测到新图片（size=%s, mode=%s），开始OCR识别", image.size, image.mode)

            # 检测到图片，立即通知用户正在识别
            notifier.notify_processing()

            # 通过路由器调用对应引擎（百度云/Tesseract/auto）
            text = ocr_router.recognize(image)
            if not text.strip():
                _log.warning("OCR识别结果为空")
                notifier.notify_info("未识别到文字")
                return

            # 将识别结果写回剪贴板
            _set_clipboard_text(text)
            # 保存最后一次结果，供托盘菜单查看
            config.set("last_result", text)
            _log.info("OCR识别成功，共 %d 个字符，已写入剪贴板", len(text))
            notifier.notify_success(len(text))

        except ValueError as e:
            _log.error("OCR识别失败（配置错误）: %s", e)
            notifier.notify_error(str(e))
        except Exception as e:
            _log.exception("OCR识别发生异常")
            notifier.notify_error(f"发生异常: {str(e)}")
        finally:
            with _clipboard_lock:
                _is_processing = False
            _log.debug("OCR处理完毕，释放处理锁")

    t = threading.Thread(target=_run, daemon=True)
    t.start()


def _set_clipboard_text(text: str):
    """
    将文本写入剪贴板
    :param text: 要写入的文字
    """
    import win32con
    win32clipboard.OpenClipboard()
    try:
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardText(text, win32con.CF_UNICODETEXT)
    finally:
        win32clipboard.CloseClipboard()


# ---------- Win32 窗口消息循环 ----------

def _wnd_proc(hWnd, message, wParam, lParam):
    """
    Win32窗口消息处理函数
    """
    if message == WM_CLIPBOARDUPDATE:
        _on_clipboard_changed()
        return 0
    elif message == win32con.WM_DESTROY:
        win32gui.PostQuitMessage(0)
        return 0
    return win32gui.DefWindowProc(hWnd, message, wParam, lParam)


_hwnd = None  # 隐藏窗口句柄


def start():
    """
    启动剪贴板监听（阻塞式消息循环，应在独立线程中调用）
    """
    global _hwnd
    _log.info("剪贴板监听启动")

    # 注册窗口类
    wc = win32gui.WNDCLASS()
    wc.lpfnWndProc = _wnd_proc
    wc.lpszClassName = "ClipboardOCRListener"
    try:
        class_atom = win32gui.RegisterClass(wc)
        _log.debug("Win32窗口类注册成功，class_atom=%s", class_atom)
    except Exception as e:
        _log.warning("Win32窗口类注册异常（可能重复注册）: %s", e)
        class_atom = None

    # 创建隐藏窗口
    _hwnd = win32gui.CreateWindow(
        wc.lpszClassName, "ClipboardOCRListener",
        0, 0, 0, 0, 0, 0, 0, 0, None
    )
    _log.debug("隐藏窗口创建成功，hwnd=%s", _hwnd)

    # 注册剪贴板变化监听
    ctypes.windll.user32.AddClipboardFormatListener(_hwnd)
    _log.info("剪贴板变化监听已注册，进入消息循环")

    # 进入消息循环（阻塞）
    win32gui.PumpMessages()


def stop():
    """
    停止剪贴板监听，销毁隐藏窗口
    """
    global _hwnd
    if _hwnd:
        ctypes.windll.user32.RemoveClipboardFormatListener(_hwnd)
        win32gui.PostMessage(_hwnd, win32con.WM_DESTROY, 0, 0)
        _hwnd = None
