# PDF Print Free

[English](README.md) | [中文](README_zh.md)

## 简介

因为工作需要经常打印 PDF 发票，居然找不到一个免费的、支持一次打印多份 PDF 和图片的工具。我用 Python 和 PyQt 做了这个工具。

## 功能特点

- 支持 PDF、XPS 和图片文件（JPG、PNG、BMP、GIF、TIFF、WebP）
- 勾选或按回车键选择页面
- 拖放文件添加
- 自动计算页面布局
- 可配置行数、列数、纸张大小（A4/A3）、方向
- 可调整页边距和元素边距
- 自动旋转页面以适应单元格
- 双语界面（根据系统语言自动切换中文/英文）
- 单文件可执行程序，无需安装

## 系统要求

- Windows 10/11
- 无需额外依赖（独立可执行文件）

## 使用方法

1. 从 [Releases](https://github.com/jifanfei/pdfprintfree/releases) 下载最新版本
2. 运行 `PdfPrintFree.exe`
3. 拖放 PDF/图片文件或点击"打开"
4. 通过勾选复选框或按回车键选择页面
5. 在右侧面板调整布局设置
6. 点击"打印"开始打印

### 布局设置

- **行数/列数**: 每张纸打印的页数
- **纸张**: A4 或 A3
- **方向**: 纵向或横向
- **页边距**: 纸张外边距
- **元素边距**: 同一纸张上页面之间的间距
- **自动旋转**: 自动旋转页面以适应单元格

## 从源码构建

```bash
# 安装依赖
pip install PyQt6 PyMuPDF

# 直接运行
python src_py/main.py

# 构建可执行文件
pip install pyinstaller
python -m PyInstaller PdfPrintFree.spec --clean
```

## 许可证

MIT License
