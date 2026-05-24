# -*-coding: utf-8-*-
"""
/**
 * 标题: ocr_router
 * 说明: 多引擎OCR路由器，统一 recognize() 调用入口，支持三种引擎切换策略
 * 时间: 2026-05-24
 * @author: zhoujunyu
 */
"""

import config
import logger
import ocr_engine as baidu_engine
import ocr_engine_tesseract as tesseract_engine
from PIL import Image

_log = logger.get_logger(__name__)

# 引擎名称常量
ENGINE_BAIDU = "baidu"
ENGINE_TESSERACT = "tesseract"
ENGINE_AUTO = "auto"


def _get_current_engine() -> str:
    """
    获取当前配置的引擎模式
    :return: 引擎名称（'baidu' / 'tesseract' / 'auto'）
    """
    return config.get("ocr_engine", ENGINE_AUTO)


def recognize(image: Image.Image) -> str:
    """
    统一识别入口，根据配置选择引擎：
      - 'baidu'     : 只走百度云在线引擎
      - 'tesseract' : 只走本地 Tesseract 离线引擎
      - 'auto'      : 优先本地 Tesseract，若失败则自动降级到百度云
    :param image: PIL Image 对象（从剪贴板获取）
    :return: 识别出的文字字符串
    :raises: ValueError / RuntimeError 识别失败时抛出
    """
    engine = _get_current_engine()
    _log.info("OCR路由: 当前引擎模式 = %s", engine)

    if engine == ENGINE_BAIDU:
        return _recognize_baidu(image)
    elif engine == ENGINE_TESSERACT:
        return _recognize_tesseract(image)
    else:
        return _recognize_auto(image)


def _recognize_baidu(image: Image.Image) -> str:
    """
    调用百度云 OCR 引擎
    :param image: PIL Image 对象
    :return: 识别文字
    """
    _log.info("使用百度云OCR引擎")
    if not baidu_engine.is_configured():
        _log.error("百度云OCR未配置，缺少 API Key")
        raise ValueError(
            "百度OCR未配置认证信息\n"
            "请右键托盘图标 → ⚙ 设置 API Key\n"
            "或切换引擎为【本地 Tesseract（离线）】"
        )
    result = baidu_engine.recognize(image)
    _log.info("百度云OCR识别成功，字符数=%d", len(result))
    return result


def _recognize_tesseract(image: Image.Image) -> str:
    """
    调用本地 Tesseract 引擎
    :param image: PIL Image 对象
    :return: 识别文字
    """
    _log.info("使用本地Tesseract引擎")
    if not tesseract_engine.is_configured():
        _log.error("Tesseract未安装，请参考 tesseract/README.md")
        raise RuntimeError(
            "未找到 Tesseract OCR\n"
            "请参考 tesseract/README.md 安装 Tesseract\n"
            "或切换引擎为【百度云 OCR（在线）】"
        )
    result = tesseract_engine.recognize(image)
    _log.info("Tesseract识别成功，字符数=%d", len(result))
    return result


def _recognize_auto(image: Image.Image) -> str:
    """
    自动模式：优先本地 Tesseract，失败后降级到百度云
    :param image: PIL Image 对象
    :return: 识别文字
    """
    _log.info("AUTO模式: 优先本地Tesseract")

    # 尝试本地引擎
    if tesseract_engine.is_configured():
        try:
            result = tesseract_engine.recognize(image)
            _log.info("AUTO模式: Tesseract识别成功")
            return result
        except Exception as e:
            _log.warning("AUTO模式: Tesseract失败，降级到百度云。原因: %s", e)
    else:
        _log.info("AUTO模式: Tesseract未安装，直接使用百度云")

    # 降级到百度云
    if baidu_engine.is_configured():
        _log.info("AUTO模式: 使用百度云OCR")
        result = baidu_engine.recognize(image)
        _log.info("AUTO模式: 百度云识别成功")
        return result

    _log.error("AUTO模式: 所有引擎均不可用")
    raise RuntimeError(
        "所有OCR引擎均不可用\n"
        "请安装 Tesseract OCR 或配置百度云 API Key\n"
        "参考 tesseract/README.md"
    )


def is_any_configured() -> bool:
    """
    检查是否至少有一种引擎可用
    :return: True 表示至少一种引擎已配置
    """
    return baidu_engine.is_configured() or tesseract_engine.is_configured()


def get_engine_status() -> dict:
    """
    获取当前所有引擎的状态信息（用于 UI 展示）
    :return: 包含各引擎状态的字典
    """
    return {
        "current": _get_current_engine(),
        "baidu_ready": baidu_engine.is_configured(),
        "tesseract_ready": tesseract_engine.is_configured(),
    }
