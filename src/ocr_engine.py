# -*-coding: utf-8-*-
# 标题: ocr_engine
# 说明: 百度云OCR API封装模块，负责图片识别和Token管理
# 时间: 2026-05-23
# @author: zhoujunyu

import base64
import time
import urllib.parse
import requests
from PIL import Image
import io
import config


# Token缓存（access_token, 过期时间戳）
_token_cache = {"access_token": "", "expires_at": 0}


def _get_access_token() -> str:
    """
    获取百度API访问Token，支持两种模式：
      1. Bearer Token 模式：直接使用 baidu_bearer_token 配置（用户提供的 bce-v3/ALTAK-... 格式）
      2. OAuth2 模式：使用 baidu_api_key + baidu_secret_key 自动换取（标准应用认证）
    :return: access_token 或 Bearer Token 字符串
    :raises: ValueError 若未配置认证信息
    """
    # 优先使用直接配置的 Bearer Token
    bearer_token = config.get("baidu_bearer_token", "")
    if bearer_token:
        return bearer_token  # 直接返回，不走缓存（Bearer Token 由用户自行管理有效期）

    # OAuth2 模式：API Key + Secret Key 换取 access_token（带缓存）
    now = time.time()
    if _token_cache["access_token"] and now < _token_cache["expires_at"]:
        return _token_cache["access_token"]

    api_key = config.get("baidu_api_key", "")
    secret_key = config.get("baidu_secret_key", "")

    if not api_key or not secret_key:
        raise ValueError(
            "百度OCR未配置认证信息\n"
            "请右键托盘图标 → ⚙ 设置 API Key\n"
            "填写 API Key 和 Secret Key"
        )

    token_url = config.get("token_url")
    params = {
        "grant_type": "client_credentials",
        "client_id": api_key,
        "client_secret": secret_key,
    }
    resp = requests.post(token_url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()

    if "access_token" not in data:
        raise ValueError(f"获取Token失败: {data.get('error_description', data)}")

    # 缓存Token，提前1小时过期（百度Token有效期约30天）
    _token_cache["access_token"] = data["access_token"]
    _token_cache["expires_at"] = now + data.get("expires_in", 2592000) - 3600

    return _token_cache["access_token"]


def _image_to_base64_urlencoded(image: Image.Image) -> str:
    """
    将PIL图片转为URL编码的Base64字符串（百度API body参数要求）
    :param image: PIL Image对象
    :return: URL编码后的Base64字符串
    """
    # 转为RGB（去除透明通道，PNG透明会导致识别异常）
    if image.mode in ("RGBA", "LA", "P"):
        image = image.convert("RGB")
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return urllib.parse.quote_plus(b64)


def _build_headers(use_bearer: bool, bearer_token: str) -> dict:
    """
    构建请求头
    :param use_bearer: 是否使用 Bearer Token 模式
    :param bearer_token: Bearer Token 字符串
    :return: 请求头字典
    """
    headers = {
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
    }
    if use_bearer:
        headers["Authorization"] = f"Bearer {bearer_token}"
    return headers


def recognize(image: Image.Image) -> str:
    """
    调用百度OCR API识别图片中的文字
    :param image: PIL Image对象（从剪贴板获取）
    :return: 识别出的文字字符串（多行以换行符分隔）
    :raises: ValueError 若API调用失败或未配置
    """
    bearer_token = config.get("baidu_bearer_token", "")
    use_bearer = bool(bearer_token)

    token = _get_access_token()
    ocr_url = config.get("ocr_url")
    language_type = config.get("language_type", "CHN_ENG")

    image_b64 = _image_to_base64_urlencoded(image)
    payload = (
        f"image={image_b64}"
        f"&language_type={language_type}"
        f"&detect_direction=false"
        f"&paragraph=false"
        f"&probability=false"
    )

    headers = _build_headers(use_bearer, token if use_bearer else "")

    # Bearer模式：Token放Authorization Header，不放URL参数
    # OAuth2模式：access_token放URL参数
    if use_bearer:
        full_url = ocr_url
    else:
        full_url = f"{ocr_url}?access_token={token}"

    resp = requests.post(
        full_url,
        headers=headers,
        data=payload.encode("utf-8"),
        timeout=30,
    )
    resp.encoding = "utf-8"
    resp.raise_for_status()

    data = resp.json()

    # 百度API错误处理
    if "error_code" in data:
        raise ValueError(f"OCR识别失败 [{data['error_code']}]: {data.get('error_msg', '')}")

    # 提取所有识别到的文字行，拼接为字符串
    words_result = data.get("words_result", [])
    lines = [item["words"] for item in words_result if item.get("words")]
    return "\n".join(lines)


def is_configured() -> bool:
    """
    检查是否已配置任意一种认证方式
    :return: True表示已配置（Bearer Token 或 API Key+Secret Key）
    """
    bearer_token = config.get("baidu_bearer_token", "")
    api_key = config.get("baidu_api_key", "")
    secret_key = config.get("baidu_secret_key", "")
    return bool(bearer_token) or bool(api_key and secret_key)
