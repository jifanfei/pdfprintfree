# PDF Print Free

[English](README.md) | [中文](README_zh.md)

## Introduction

Due to work requirements to frequently print PDF invoices, I couldn't find a free tool that supports printing multiple PDFs and images at once. So I built this using Python and PyQt.

## Features

- Support for PDF, XPS, and image files (JPG, PNG, BMP, GIF, TIFF, WebP)
- Page selection via checkbox or Enter key
- Drag and drop files to add
- Automatic page layout calculation
- Configurable rows, columns, paper size (A4/A3), orientation
- Adjustable page margins and element margins
- Auto-rotate pages to fit cells
- Bilingual UI (Chinese/English based on system language)
- Single executable, no installation required

## System Requirements

- Windows 10/11
- No additional dependencies needed (standalone executable)

## Usage

1. Download the latest release from [Releases](https://github.com/jifanfei/pdfprintfree/releases)
2. Run `PdfPrintFree.exe`
3. Drag and drop PDF/image files or click Open
4. Select pages by checking the checkbox or pressing Enter
5. Adjust layout settings on the right panel
6. Click Print to print

### Layout Settings

- **Rows/Columns**: Number of pages per sheet
- **Paper**: A4 or A3
- **Orientation**: Portrait or Landscape
- **Page Margin**: Outer margin of the paper
- **Element Margin**: Spacing between pages on the same sheet
- **Auto Rotate**: Automatically rotate pages to fit cells

## Build from Source

```bash
# Install dependencies
pip install PyQt6 PyMuPDF

# Run directly
python src_py/main.py

# Build executable
pip install pyinstaller
python -m PyInstaller PdfPrintFree.spec --clean
```

## License

MIT License
