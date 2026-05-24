# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller 打包配置
运行方式: pyinstaller build.spec
"""

import os

block_cipher = None

# 项目根目录
ROOT = os.path.dirname(os.path.abspath(SPEC))

a = Analysis(
    [os.path.join(ROOT, 'src', 'main.py')],
    pathex=[os.path.join(ROOT, 'src')],
    binaries=[],
    datas=[
        # 将 assets 目录打入包中
        (os.path.join(ROOT, 'assets'), 'assets'),
        # 将 tesseract/tessdata 语言包打入包中（若目录存在且含有数据文件）
        (os.path.join(ROOT, 'tesseract', 'tessdata'), os.path.join('tesseract', 'tessdata')),
    ],
    hiddenimports=[
        'win32gui',
        'win32con',
        'win32clipboard',
        'pystray',
        'PIL',
        'PIL.Image',
        'PIL.ImageGrab',
        'PIL.ImageFilter',
        'PIL.ImageEnhance',
        'plyer',
        'plyer.platforms.win.notification',
        'requests',
        'tkinter',
        'tkinter.messagebox',
        'tkinter.simpledialog',
        'pytesseract',
        'ocr_router',
        'ocr_engine_tesseract',
        # 修复：pkg_resources 运行时键依赖的 jaraco 子模块
        'jaraco.text',
        'jaraco.functools',
        'jaraco.context',
        'jaraco.collections',
        # setuptools 内部 vendor 版本（PyInstaller 在某些版本会创建别名）
        'setuptools._vendor.jaraco.text',
        'setuptools._vendor.jaraco.functools',
        'setuptools._vendor.jaraco.context',
        'pkg_resources',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # 排除不需要的大型库
        # 注意：setuptools 不能排除！pkg_resources 运行时键依赖其中的 jaraco.* 子模块
        'matplotlib',
        'scipy',
        'numpy',
        'pandas',
        'IPython',
        'jupyter',
        'pytest',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='截图OCR助手',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,           # 启用UPX压缩（需安装UPX）
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,      # 不显示控制台窗口
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ROOT, 'assets', 'icon.ico'),  # 设置exe图标
    uac_admin=False,
)
