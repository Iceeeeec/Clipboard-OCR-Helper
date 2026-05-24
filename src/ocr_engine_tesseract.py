# -*-coding: utf-8-*-
"""
/**
 * 标题: ocr_engine_tesseract
 * 说明: Tesseract 本地离线OCR引擎封装，接口与 ocr_engine.py 保持一致
 * 时间: 2026-05-24
 * @author: zhoujunyu
 */
"""

import os
import sys
import shutil
import config
import logger
from PIL import Image, ImageFilter, ImageEnhance

_log = logger.get_logger(__name__)

# ────────────────────────────────────────────────
# Tesseract 路径探测优先级：
#   1. config 中手动配置的路径
#   2. 绿色便携版（项目目录 tesseract/bin/tesseract.exe）
#   3. 系统 PATH（shutil.which）
#   4. Windows 默认安装路径
# ────────────────────────────────────────────────


def _get_project_root() -> str:
    """
    获取项目根目录路径（兼容开发环境和PyInstaller打包）
    :return: 项目根目录绝对路径
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _find_tesseract_path() -> str:
    """
    自动探测 Tesseract 可执行文件路径（按优先级顺序），并记录每一步探测日志
    :return: tesseract.exe 的完整路径，未找到则返回空字符串
    """
    # 1. 读取用户手动配置
    manual_path = config.get("tesseract_path", "")
    if manual_path:
        if os.path.isfile(manual_path):
            _log.debug("Tesseract路径 [手动配置]: %s", manual_path)
            return manual_path
        else:
            _log.warning("手动配置的 tesseract_path 文件不存在: %s", manual_path)

    # 2. 项目内绿色便携版
    root = _get_project_root()
    portable_path = os.path.join(root, "tesseract", "bin", "tesseract.exe")
    _log.debug("探测绿色便携版路径: %s → %s", portable_path, "存在" if os.path.isfile(portable_path) else "不存在")
    if os.path.isfile(portable_path):
        _log.info("Tesseract路径 [绿色便携版]: %s", portable_path)
        return portable_path

    # 3. 系统 PATH 中查找
    which_path = shutil.which("tesseract")
    _log.debug("探测系统PATH: %s", which_path or "未找到")
    if which_path:
        _log.info("Tesseract路径 [系统PATH]: %s", which_path)
        return which_path

    # 4. Windows 默认安装路径
    default_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Tesseract-OCR", "tesseract.exe"),
    ]
    for path in default_paths:
        exists = os.path.isfile(path)
        _log.debug("探测默认安装路径: %s → %s", path, "存在" if exists else "不存在")
        if exists:
            _log.info("Tesseract路径 [默认安装]: %s", path)
            return path

    _log.warning(
        "未找到 Tesseract 可执行文件！\n"
        "  请安装 Tesseract OCR: https://github.com/UB-Mannheim/tesseract/wiki\n"
        "  或将 tesseract.exe 放入: %s",
        os.path.join(root, "tesseract", "bin"),
    )
    return ""


def _find_tessdata_dir() -> str:
    """
    自动探测 tessdata 语言数据包目录，并记录探测日志
    :return: tessdata 目录路径，未找到则返回空字符串
    """
    # 1. 读取用户手动配置
    manual_dir = config.get("tessdata_dir", "")
    if manual_dir:
        if os.path.isdir(manual_dir):
            _log.debug("tessdata目录 [手动配置]: %s", manual_dir)
            return manual_dir
        else:
            _log.warning("手动配置的 tessdata_dir 目录不存在: %s", manual_dir)

    # 2. 项目内 tessdata 目录
    root = _get_project_root()
    project_tessdata = os.path.join(root, "tesseract", "tessdata")
    if os.path.isdir(project_tessdata):
        trained_files = [f for f in os.listdir(project_tessdata) if f.endswith(".traineddata")]
        _log.debug("探测项目tessdata: %s → 找到语言包: %s", project_tessdata, trained_files or "无")
        if trained_files:
            _log.info("tessdata目录 [项目内]: %s，语言包: %s", project_tessdata, trained_files)
            return project_tessdata
        else:
            _log.warning("项目tessdata目录存在但无 .traineddata 文件，请下载语言包放入: %s", project_tessdata)

    # 3. 绿色便携版自带的 tessdata
    portable_tessdata = os.path.join(root, "tesseract", "bin", "tessdata")
    _log.debug("探测便携版tessdata: %s → %s", portable_tessdata, "存在" if os.path.isdir(portable_tessdata) else "不存在")
    if os.path.isdir(portable_tessdata):
        _log.info("tessdata目录 [便携版]: %s", portable_tessdata)
        return portable_tessdata

    # 4. Tesseract 安装目录下的 tessdata
    tesseract_exe = _find_tesseract_path()
    if tesseract_exe:
        install_tessdata = os.path.join(os.path.dirname(tesseract_exe), "tessdata")
        _log.debug("探测安装目录tessdata: %s → %s", install_tessdata, "存在" if os.path.isdir(install_tessdata) else "不存在")
        if os.path.isdir(install_tessdata):
            _log.info("tessdata目录 [安装目录]: %s", install_tessdata)
            return install_tessdata

    _log.warning("未找到 tessdata 目录，将使用 Tesseract 默认路径（可能失败）")
    return ""


def _preprocess_image(image: Image.Image) -> Image.Image:
    """
    图片预处理，提升 Tesseract 对低质量截图的识别率：
    - 转灰度图（消除颜色干扰）
    - 适度放大（小字体识别更准确）
    - 锐化增强边缘清晰度
    :param image: 原始 PIL Image
    :return: 预处理后的 PIL Image
    """
    original_size = image.size
    original_mode = image.mode

    # 转为 RGB（去除透明通道）
    if image.mode in ("RGBA", "LA", "P"):
        bg = Image.new("RGB", image.size, (255, 255, 255))
        if image.mode == "P":
            image = image.convert("RGBA")
        bg.paste(image, mask=image.split()[-1] if image.mode in ("RGBA", "LA") else None)
        image = bg
    elif image.mode != "RGB":
        image = image.convert("RGB")

    # 转灰度
    image = image.convert("L")

    # 小图适度放大
    w, h = image.size
    if w < 800:
        scale = 800 / w
        image = image.resize((int(w * scale), int(h * scale)), Image.LANCZOS)
        _log.debug("图片放大: %s → %s (scale=%.2f)", original_size, image.size, scale)

    # 锐化
    image = image.filter(ImageFilter.SHARPEN)

    _log.debug("图片预处理完成: 原始(%s, mode=%s) → 处理后(%s, mode=%s)",
               original_size, original_mode, image.size, image.mode)
    return image


def recognize(image: Image.Image) -> str:
    """
    使用本地 Tesseract 引擎识别图片中的文字
    :param image: PIL Image 对象（从剪贴板获取）
    :return: 识别出的文字字符串（多行以换行符分隔）
    :raises: RuntimeError 若 Tesseract 未安装或语言包缺失
    :raises: ImportError 若 pytesseract 未安装
    """
    _log.info("开始本地OCR识别（Tesseract）")

    try:
        import pytesseract
    except ImportError:
        _log.error("pytesseract 未安装，请执行: pip install pytesseract")
        raise ImportError(
            "pytesseract 未安装\n"
            "请执行: pip install pytesseract"
        )

    # 探测 Tesseract 路径并注入
    tess_path = _find_tesseract_path()
    if not tess_path:
        _log.error("Tesseract 可执行文件未找到，识别中止")
        raise RuntimeError(
            "未找到 Tesseract 可执行文件\n"
            "请安装 Tesseract OCR 或将 tesseract.exe 放入 tesseract/bin/ 目录\n"
            "下载地址: https://github.com/UB-Mannheim/tesseract/wiki"
        )
    pytesseract.pytesseract.tesseract_cmd = tess_path
    _log.debug("pytesseract.tesseract_cmd = %s", tess_path)

    # 探测 tessdata 目录
    tessdata_dir = _find_tessdata_dir()
    lang = config.get("tesseract_lang", "chi_sim+eng")
    _log.info("识别参数: lang=%s | tessdata=%s", lang, tessdata_dir or "默认")

    # ✅ 修复：Windows 路径含空格时 --tessdata-dir 引号会被 Tesseract 解析为路径的一部分
    # 正确做法：通过环境变量 TESSDATA_PREFIX 传入，不走命令行参数
    import os
    if tessdata_dir:
        os.environ["TESSDATA_PREFIX"] = tessdata_dir
        _log.debug("TESSDATA_PREFIX = %s", tessdata_dir)

    custom_config = "--oem 3 --psm 6"
    _log.debug("Tesseract config: %s", custom_config)

    # 预处理图片
    processed = _preprocess_image(image)

    # 调用 Tesseract 识别
    import time
    t0 = time.time()
    text = pytesseract.image_to_string(processed, lang=lang, config=custom_config)
    elapsed = time.time() - t0

    # 清理多余空白行
    lines = [line.rstrip() for line in text.splitlines()]
    lines = [line for line in lines if line.strip()]
    result = "\n".join(lines)

    _log.info("Tesseract识别完成: 耗时=%.2fs | 字符数=%d", elapsed, len(result))
    _log.debug("识别结果预览: %s", result[:100] + "..." if len(result) > 100 else result)

    return result


def is_configured() -> bool:
    """
    检查 Tesseract 是否可用（找到可执行文件即视为已配置）
    :return: True 表示 Tesseract 可用
    """
    result = bool(_find_tesseract_path())
    _log.debug("Tesseract is_configured = %s", result)
    return result
