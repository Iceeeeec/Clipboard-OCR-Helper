# Tesseract OCR 本地离线识别 — 配置说明

本文件夹用于存放 Tesseract OCR 的语言数据包，以及（可选）绿色便携版 Tesseract 可执行文件。

---

## 一、安装 Tesseract 可执行程序

### 方式A：系统安装（推荐入门使用）

1. 下载 Tesseract Windows 安装包：  
   https://github.com/UB-Mannheim/tesseract/wiki

2. 安装时勾选所需语言包（中文简体 `chi_sim`、英文 `eng`）

3. 安装完成后，程序会自动检测系统安装路径  
   （通常为 `C:\Program Files\Tesseract-OCR\tesseract.exe`）

### 方式B：绿色便携版（适合打包分发）

1. 将 Tesseract 安装目录的全部文件复制到本目录的 `bin\` 子文件夹：

   ```
   tesseract\
   └── bin\
       ├── tesseract.exe       ← 主程序
       ├── tessdata\           ← 语言包（也可使用外层的 tessdata\）
       └── ...（其他依赖 dll）
   ```

2. 程序会优先读取此路径，无需系统安装

---

## 二、语言数据包（tessdata）

### 下载地址

| 语言 | 文件名 | 下载链接 |
|------|--------|----------|
| 中文简体 | `chi_sim.traineddata` | https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata |
| 中文繁体 | `chi_tra.traineddata` | https://github.com/tesseract-ocr/tessdata/raw/main/chi_tra.traineddata |
| 英文 | `eng.traineddata` | https://github.com/tesseract-ocr/tessdata/raw/main/eng.traineddata |

> 也可使用更高精度的 `tessdata_best`：  
> https://github.com/tesseract-ocr/tessdata_best

### 放置位置

下载后将 `.traineddata` 文件放入本目录下的 `tessdata\` 子文件夹：

```
tesseract\
└── tessdata\
    ├── chi_sim.traineddata   ← 中文简体（必须）
    ├── eng.traineddata       ← 英文（必须）
    └── chi_tra.traineddata   ← 中文繁体（可选）
```

---

## 三、程序配置

程序托盘右键菜单 → **🔧 切换识别引擎** 可在以下模式间切换：

| 模式 | 说明 |
|------|------|
| 🔄 自动（优先本地） | 优先使用 Tesseract 本地识别，失败后自动切换到百度云 |
| 💻 本地 Tesseract（离线） | 只使用本地引擎，完全离线，无需 API Key |
| ☁ 百度云 OCR（在线） | 只使用百度云 API，需要网络和 API Key |

---

## 四、Tesseract 路径手动配置

若程序无法自动检测到 Tesseract，可通过配置文件手动指定路径。  
配置文件位于：`C:\Users\<用户名>\.clipboard_ocr\config.json`

```json
{
  "tesseract_path": "C:\\Program Files\\Tesseract-OCR\\tesseract.exe",
  "tessdata_dir": "",
  "tesseract_lang": "chi_sim+eng"
}
```

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `tesseract_path` | tesseract.exe 完整路径，留空则自动检测 | `""` |
| `tessdata_dir` | tessdata 文件夹路径，留空则自动检测 | `""` |
| `tesseract_lang` | 识别语言，`+` 分隔多语言 | `"chi_sim+eng"` |
| `ocr_engine` | 引擎模式：`auto` / `tesseract` / `baidu` | `"auto"` |
