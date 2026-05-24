# -*-coding: utf-8-*-
# 标题: tray_icon
# 说明: 系统托盘图标管理模块，提供右键菜单和状态显示
# 时间: 2026-05-23
# @author: zhoujunyu

import os
import sys
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog
import pystray
from PIL import Image
import config
import notifier
import ocr_router


def _get_icon_path() -> str:
    """
    获取图标文件路径（兼容开发环境和PyInstaller打包后的路径）
    :return: 图标文件绝对路径
    """
    if getattr(sys, "frozen", False):
        # PyInstaller 打包后，资源文件在 sys._MEIPASS 目录下
        base_dir = sys._MEIPASS
    else:
        # 开发环境
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, "assets", "icon.ico")


def _load_icon_image() -> Image.Image:
    """
    加载托盘图标图片
    :return: PIL Image对象
    """
    icon_path = _get_icon_path()
    if os.path.exists(icon_path):
        return Image.open(icon_path)
    # 若图标不存在，生成一个简单的彩色方块作为默认图标
    img = Image.new("RGB", (64, 64), color=(30, 80, 180))
    return img


# 全局托盘实例
_tray = None


def _toggle_enabled(icon, item):
    """
    切换启用/暂停监听状态
    :param icon: pystray图标对象
    :param item: 菜单项
    """
    current = config.get("enabled", True)
    config.set("enabled", not current)
    _update_menu(icon)
    state = "已启用" if not current else "已暂停"
    notifier.notify_info(f"监听{state}")


def _toggle_notification(icon, item):
    """
    切换通知开关
    :param icon: pystray图标对象
    :param item: 菜单项
    """
    current = config.get("show_notification", True)
    config.set("show_notification", not current)
    _update_menu(icon)


def _open_settings(icon, item):
    """
    弹出设置窗口，支持两种认证方式配置
    :param icon: pystray图标对象
    :param item: 菜单项
    """
    def _show():
        root = tk.Tk()
        root.withdraw()  # 隐藏主窗口

        # 询问用户选择哪种认证方式
        choice = messagebox.askquestion(
            "认证方式",
            "使用 Bearer Token 方式配置？\n\n"
            "是(Yes)：输入 Bearer Token（bce-v3/ALTAK-... 格式）\n"
            "否(No)：输入 API Key + Secret Key",
            parent=root,
        )

        if choice == "yes":
            # Bearer Token 方式
            bearer = simpledialog.askstring(
                "设置 - Bearer Token",
                "请输入百度云 Bearer Token\n（格式：bce-v3/ALTAK-...）：",
                initialvalue=config.get("baidu_bearer_token", ""),
                parent=root,
            )
            if bearer is not None:
                config.set("baidu_bearer_token", bearer.strip())
                messagebox.showinfo("设置已保存", "Bearer Token 已保存！", parent=root)
        else:
            # API Key + Secret Key 方式
            api_key = simpledialog.askstring(
                "设置 - API Key",
                "请输入百度 OCR API Key：",
                initialvalue=config.get("baidu_api_key", ""),
                parent=root,
            )
            if api_key is not None:
                config.set("baidu_api_key", api_key.strip())

            secret_key = simpledialog.askstring(
                "设置 - Secret Key",
                "请输入百度 OCR Secret Key：",
                initialvalue=config.get("baidu_secret_key", ""),
                parent=root,
            )
            if secret_key is not None:
                config.set("baidu_secret_key", secret_key.strip())

            messagebox.showinfo("设置已保存", "API Key 已保存，下次识别时生效。", parent=root)

        root.destroy()

    t = threading.Thread(target=_show, daemon=True)
    t.start()


def _show_last_result(icon, item):
    """
    显示上次识别结果
    :param icon: pystray图标对象
    :param item: 菜单项
    """
    last = config.get("last_result", "")
    def _show():
        root = tk.Tk()
        root.withdraw()
        if last:
            messagebox.showinfo("上次识别结果", last[:500] + ("..." if len(last) > 500 else ""), parent=root)
        else:
            messagebox.showinfo("上次识别结果", "暂无识别记录", parent=root)
        root.destroy()
    t = threading.Thread(target=_show, daemon=True)
    t.start()


def _switch_engine(engine_name: str):
    """
    切换OCR引擎工厂函数，返回对应引擎的切换处理函数
    :param engine_name: 引擎名称（'auto'/'baidu'/'tesseract'）
    :return: pystray 菜单回调函数
    """
    def _handler(icon, item):
        config.set("ocr_engine", engine_name)
        _update_menu(icon)
        label_map = {
            "auto": "🔄 自动（优先本地）",
            "baidu": "☁ 百度云 OCR（在线）",
            "tesseract": "💻 本地 Tesseract（离线）",
        }
        notifier.notify_info(f"已切换引擎：{label_map.get(engine_name, engine_name)}")
    return _handler


def _quit_app(icon, item):
    """
    退出应用
    :param icon: pystray图标对象
    :param item: 菜单项
    """
    icon.stop()
    # 停止剪贴板监听
    import clipboard_monitor
    clipboard_monitor.stop()


def _build_engine_submenu() -> pystray.Menu:
    """
    构建引擎切换子菜单，当前激活引擎显示 ✓ 标记
    :return: pystray.Menu 对象
    """
    current = config.get("ocr_engine", "auto")
    status = ocr_router.get_engine_status()

    # 可用状态标识
    tess_label = "💻 本地 Tesseract（离线）" + ("" if status["tesseract_ready"] else " [未安装]")
    baidu_label = "☁ 百度云 OCR（在线）" + ("" if status["baidu_ready"] else " [未配置]")

    return pystray.Menu(
        pystray.MenuItem(
            "🔄 自动（优先本地）",
            _switch_engine("auto"),
            checked=lambda item: config.get("ocr_engine", "auto") == "auto",
            radio=True,
        ),
        pystray.MenuItem(
            tess_label,
            _switch_engine("tesseract"),
            checked=lambda item: config.get("ocr_engine", "auto") == "tesseract",
            radio=True,
        ),
        pystray.MenuItem(
            baidu_label,
            _switch_engine("baidu"),
            checked=lambda item: config.get("ocr_engine", "auto") == "baidu",
            radio=True,
        ),
    )


def _build_menu() -> pystray.Menu:
    """
    构建右键菜单
    :return: pystray.Menu对象
    """
    enabled = config.get("enabled", True)
    show_notif = config.get("show_notification", True)
    current_engine = config.get("ocr_engine", "auto")
    engine_label_map = {
        "auto": "🔄 自动",
        "baidu": "☁ 百度云",
        "tesseract": "💻 本地",
    }
    engine_label = engine_label_map.get(current_engine, current_engine)

    return pystray.Menu(
        pystray.MenuItem(
            "✅ 监听中" if enabled else "⏸ 已暂停",
            _toggle_enabled,
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("📋 上次识别结果", _show_last_result),
        pystray.MenuItem(
            "🔔 显示通知" if show_notif else "🔕 显示通知",
            _toggle_notification,
            checked=lambda item: config.get("show_notification", True),
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(f"🔧 切换引擎（{engine_label}）", _build_engine_submenu()),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("⚙ 设置 API Key", _open_settings),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("❌ 退出", _quit_app),
    )


def _update_menu(icon):
    """
    动态刷新右键菜单（更新状态文字）
    :param icon: pystray图标对象
    """
    icon.menu = _build_menu()


def start():
    """
    启动系统托盘图标（阻塞，应在主线程或独立线程中调用）
    """
    global _tray
    icon_image = _load_icon_image()
    _tray = pystray.Icon(
        name="ClipboardOCR",
        icon=icon_image,
        title="截图OCR助手",
        menu=_build_menu(),
    )
    _tray.run()
