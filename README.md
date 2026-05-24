# 🔍 截图 OCR 助手 (Clipboard OCR Helper)

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()
[![License](https://img.shields.io/badge/license-MIT-green.svg)]()

**截图 OCR 助手** 是一款专为 Windows 用户设计的极简、高效、智能的剪贴板图片文字识别工具。

只需通过任意截图工具（如微信截图 `Alt+A`、QQ截图、Snipaste 或 Windows 自带的 `Win+Shift+S`）截取屏幕并复制到剪贴板，本工具将**自动感知**并进行 OCR 识别，最终把识别后的文字**自动复制回剪贴板**，且弹出系统气泡通知。你只需直接 `Ctrl+V` 即可使用！

---

## ✨ 核心亮点

- **🚀 剪贴板无感监听**：常驻系统托盘，后台毫秒级捕获剪贴板图片变更，无需手动上传，无任何打扰。
- **🤖 智能多引擎路由 (AUTO 模式)**：
  - **本地离线引擎（优先）**：基于高效的 `Tesseract OCR` 引擎，速度极快、完全离线运行、不消耗网络流量，确保 100% 数据隐私安全。
  - **云端在线引擎（降级备用）**：基于 `百度智能云 OCR` 通用文字识别高精度 API，提供极其精准的识别体验。
  - **自动平滑降级**：当本地 Tesseract 未部署或初始化失败时，程序将自动、无缝地降级使用在线百度云接口，保障 OCR 服务的持续可用。
- **🎨 现代科技风设计**：全新设计的深海蓝科技感应用图标，内置流畅的 Windows 通知反馈系统。
- **⚙️ 便捷的托盘设置**：右键常驻托盘图标可展开丰富的快捷功能：
  - **快捷引擎切换**：自由选择“自动路由/仅本地离线/仅百度云”。
  - **一键设置百度云 API**：图形化弹窗，直接贴入 Key 即可完成初始化。
  - **查看上次识别结果**：随时召回上一次的文字内容。
  - **功能开关**：支持一键暂停监听、开启/关闭系统通知、设置开机自启动。
- **🧹 绿色轻量与独立打包**：
  - 核心配置和运行日志自动保存在用户目录 `~/.clipboard_ocr/` 下，实现软件目录的**绿色便携**。
  - 已解决 PyInstaller 打包时 `pkg_resources` 与 `jaraco.text` 的版本兼容性 Bug，输出仅 ~21MB 的纯单文件 `.exe`。

---

## 📂 项目文件架构

```text
clipboard-ocr/
├── assets/
│   └── icon.ico             # 重新设计的深海蓝科技风应用图标
├── tesseract/               # 本地离线引擎专区
│   ├── bin/                 # 存放绿色便携版 Tesseract 可执行文件（可选）
│   └── tessdata/            # 存放本地离线识别语言包（如 chi_sim.traineddata）
├── src/                     # 源代码目录
│   ├── main.py              # 程序入口，负责线程管理和托盘初始化
│   ├── clipboard_monitor.py # 剪贴板监听器，通过 Win32 API 捕获新图片
│   ├── ocr_router.py        # 智能引擎路由分配中心
│   ├── ocr_engine.py        # 百度智能云 OCR (在线) 接口调用封装
│   ├── ocr_engine_tesseract.py # Tesseract OCR (离线) 接口调用与路径探测封装
│   ├── config.py            # 全局配置管理模块，处理 ~/.clipboard_ocr/config.json 的读写
│   ├── notifier.py          # Windows 系统气泡通知模块
│   └── logger.py            # 全局日志系统（控制台 UTF-8 + 本地滚动文件）
├── requirements.txt         # Python 依赖声明
├── build.spec               # PyInstaller 专业打包配置文件（含兼容性修复）
└── build.bat                # 一键虚拟环境隔离打包脚本
```

---

## 🛠️ 安装与配置指南

### 第一步：获取软件

#### 方式 1：直接运行打包版（最简单）
直接双击运行位于 `dist/截图OCR助手.exe` 的可执行文件。

#### 方式 2：从源码运行
确保本地安装了 **Python 3.8+**，在项目根目录下执行：
```bash
# 安装所需依赖
pip install -r requirements.txt

# 启动程序
python src/main.py
```

---

### 第二步：配置 OCR 引擎（二选一或结合使用）

#### 选项 A：配置本地离线 Tesseract 引擎（推荐，完全免费）

本程序提供智能化的路径探测机制，会按照以下优先级自动寻找 Tesseract 引擎：
1. **用户配置文件** 中的自定义路径 `tesseract_path`。
2. **绿色便携路径**：即存放在程序同级目录的 `tesseract/bin/tesseract.exe`。
3. **系统的 PATH 环境变量**。
4. **Windows 默认安装目录**（如 `C:\Program Files\Tesseract-OCR\tesseract.exe`）。

##### 📋 配置步骤（以下两种方式选其一）：

* **方案 1：系统常规安装（推荐）**
  1. 下载 Windows 平台 Tesseract-OCR 安装包：[UB-Mannheim/tesseract/wiki](https://github.com/UB-Mannheim/tesseract/wiki)（推荐下载 64 位 `tesseract-ocr-w64-setup-5.x.x.exe`）。
  2. **重要**：在安装过程中，勾选 **Additional language data** 下的 **Chinese (Simplified)**，或在安装后手动下载。
  3. 安装完成后，程序启动时会自动检测到 `C:\Program Files\Tesseract-OCR\` 路径并加载。

* **方案 2：绿色便携版（免安装）**
  1. 将解压出来的 Tesseract 绿色包中所有程序文件放入项目根目录下的 `tesseract/bin/` 文件夹下（即保证 `tesseract/bin/tesseract.exe` 存在）。
  2. 将语言包放入 `tesseract/tessdata/`。

##### 🌐 离线语言包下载地址：
离线引擎必须搭配对应的训练语言包才能生效，请手动下载并将语言包文件放入系统的 `tessdata` 目录或项目内的 `tesseract/tessdata/` 中：
- [chi_sim.traineddata (中文简体语言包 - 官方推荐版)](https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata) (~50MB)
- [eng.traineddata (英文语言包 - 官方推荐版)](https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata) (~14MB)

> 💡 **已修复的经典 Bug**：本程序已通过内部设置环境变量 `TESSDATA_PREFIX`，彻底完美修复了因 Windows 系统目录带空格（如 `Program Files`）导致 `--tessdata-dir` 命令行参数引号解析失败的 Bug。

---

#### 选项 B：配置在线百度云 OCR 引擎（在线）

如果你不想在本地部署庞大的 Tesseract，或者需要极高精度的识别，可以使用百度云提供的免费文字识别服务。

##### 📋 获取 Key 步骤：
1. 访问 [百度智能云控制台](https://console.bce.baidu.com/)，免费注册或登录。
2. 进入“产品服务” -> “文字识别”，开通 **通用文字识别（标准版）**（每天有上千次免费额度）。
3. 在应用列表“创建应用”，获取你的 `API Key` 和 `Secret Key`。
4. 启动“截图OCR助手”，在系统托盘右键图标，点击 **“设置百度云 API”**，将获取的 Key 贴入其中，程序会自动换取 `AccessToken` 并持久化保存。

---

## 📦 如何打包

项目内提供了一键自动化隔离环境打包脚本 `build.bat`。

1. 双击运行根目录下的 `build.bat`。
2. 该脚本会自动执行：
   * 检测并创建独立的 `venv` 虚拟环境。
   * 自动安装 `requirements.txt` 内的全部依赖。
   * 基于修正后的 `build.spec` 调用 PyInstaller，以最清洁的安全模式进行编译。
3. 编译完成后，即可在 `dist/` 目录下找到 `截图OCR助手.exe`。

> 💡 **技术兼容修复说明**：
> 针对 PyInstaller 与 Setuptools (pkg_resources) 的打包冲突报错 `ModuleNotFoundError: No module named 'jaraco.text'`，我们已经在 `build.spec` 中完成了底层修复，排除了冲突项并精细补全了 `hiddenimports`，确保生成的单文件 `.exe` 可双击直接完美运行！

---

## ⚙️ 配置文件与日志

- **配置文件**：保存在 `C:\Users\<你的用户名>\.clipboard_ocr\config.json`，包含了全部个性化设置，**已过滤并清除了开发者测试秘钥，保证发布安全**。
- **运行日志**：保存在 `C:\Users\<你的用户名>\.clipboard_ocr\app.log`。
  * 自动启用滚动日志策略（最大 2MB，自动保存 3 份历史日志）。
  * 遇到识别失败等故障，可查阅该文件以排查（如：Tesseract 文件路径缺失、语言包无法定位等问题）。

---

## ❓ 常见问题 FAQ

#### Q1：为什么截图后提示“识别失败”或降级了？
- 打开日志文件 `~/.clipboard_ocr/app.log`。
- 如果提示缺少语言包：请检查 `chi_sim.traineddata` 和 `eng.traineddata` 是否下载正确，并放入了正确的 `tessdata` 目录下。
- 如果托盘中离线引擎显示 `[未安装]`：请检查 Tesseract 主程序路径是否被自动探测到，或在 `config.json` 中配置 `tesseract_path` 指向你的 `tesseract.exe`。

#### Q2：在线模式怎么一直报 Token 错误？
- 确认百度智能云的 `API Key` 和 `Secret Key` 复制粘贴无误，确保没有带前后空格。
- 保证当前系统网络畅通。

---

## 📜 许可证

基于 [MIT License](LICENSE) 许可开源。可自由修改、分发及商用。
"# Clipboard-OCR-Helper" 
"# Clipboard-OCR-Helper" 
