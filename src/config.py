# -*-coding: utf-8-*-
# 标题: config
# 说明: 配置管理模块，负责读写应用配置（API Key、语言、通知开关等）
# 时间: 2026-05-23
# @author: zhoujunyu

import json
import os

# 配置文件存放在用户目录下，避免打包后权限问题
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".clipboard_ocr")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# 默认配置
DEFAULT_CONFIG = {
    # ============ 百度OCR API 认证配置（二选一）============
    # 方式一：直接填写 Bearer Token（bce-v3/ALTAK-... 格式，从百度云控制台获取）
    # 优先级更高，填了此项则忽略下方的 API Key
    "baidu_bearer_token": "",
    # 方式二：填写 API Key + Secret Key（程序自动换取 access_token）
    "baidu_api_key": "",
    "baidu_secret_key": "",
    # =====================================================
    # OCR接口地址（general_basic = 通用文字识别标准版）
    "ocr_url": "https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic",
    # Token获取地址（OAuth2模式使用）
    "token_url": "https://aip.baidubce.com/oauth/2.0/token",
    # 功能开关
    "auto_start": False,       # 开机自启
    "show_notification": True, # 识别完成后显示系统通知
    "enabled": True,           # 是否启用监听
    # 识别语言（CHN_ENG=中英混合，ENG=纯英文，JAP=日文等）
    "language_type": "CHN_ENG",
    # 上次识别结果（供托盘菜单查看）
    "last_result": "",
    # ============ OCR 引擎选择 ============
    # 可选值：
    #   "auto"       → 优先本地 Tesseract，失败后自动降级到百度云（推荐）
    #   "tesseract"  → 只使用本地 Tesseract（完全离线）
    #   "baidu"      → 只使用百度云 OCR（在线）
    "ocr_engine": "auto",
    # ============ Tesseract 本地引擎配置 ============
    # tesseract.exe 路径，留空则自动探测
    "tesseract_path": "",
    # tessdata 语言包目录，留空则自动探测
    "tessdata_dir": "",
    # 识别语言，多语言用 + 连接（chi_sim=中文简体，eng=英文）
    "tesseract_lang": "chi_sim+eng",
}


def ensure_config_dir():
    """确保配置目录存在"""
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_config() -> dict:
    """
    加载配置文件，若不存在则返回默认配置
    :return: 配置字典
    """
    ensure_config_dir()
    if not os.path.exists(CONFIG_FILE):
        return DEFAULT_CONFIG.copy()
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 合并默认值，保证新增字段有默认值
        config = DEFAULT_CONFIG.copy()
        config.update(data)
        return config
    except Exception:
        return DEFAULT_CONFIG.copy()


def save_config(config: dict):
    """
    保存配置到文件
    :param config: 配置字典
    """
    ensure_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get(key: str, default=None):
    """
    获取单个配置项
    :param key: 配置键名
    :param default: 默认值
    :return: 配置值
    """
    config = load_config()
    return config.get(key, default)


def set(key: str, value):
    """
    设置单个配置项并持久化
    :param key: 配置键名
    :param value: 配置值
    """
    config = load_config()
    config[key] = value
    save_config(config)
