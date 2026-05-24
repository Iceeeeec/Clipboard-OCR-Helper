@echo off
chcp 65001 > nul
echo ================================================
echo   截图OCR助手 - 一键打包脚本
echo ================================================
echo.

:: 检查虚拟环境
if not exist "venv" (
    echo [1/4] 创建虚拟环境...
    python -m venv venv
)

echo [2/4] 安装依赖...
call venv\Scripts\activate.bat
pip install -r requirements.txt -q

echo [3/4] 开始打包...
python -m PyInstaller build.spec --clean --noconfirm

echo [4/4] 完成！
echo.
if exist "dist\截图OCR助手.exe" (
    echo ✅ 打包成功：dist\截图OCR助手.exe
    for %%A in ("dist\截图OCR助手.exe") do echo 文件大小：%%~zA 字节
) else (
    echo ❌ 打包失败，请检查错误信息
)
echo.
pause
