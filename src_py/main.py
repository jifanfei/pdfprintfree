import sys
import os
import locale
from pathlib import Path
from dataclasses import dataclass
from typing import List, Optional, Tuple

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QSplitter, QListWidget, QListWidgetItem, QToolBar, QFileDialog,
    QMessageBox, QLabel, QStatusBar, QMenuBar, QMenu,
    QDialog, QDialogButtonBox, QFormLayout, QSpinBox, QDoubleSpinBox,
    QComboBox, QCheckBox, QGroupBox, QGraphicsView, QGraphicsScene,
    QGraphicsRectItem, QGraphicsPixmapItem, QGraphicsTextItem,
    QGraphicsItem, QAbstractItemView, QPushButton, QFrame,
    QTableWidget, QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt, QRectF, QPointF, pyqtSignal, QSize
from PyQt6.QtGui import (
    QAction, QIcon, QPainter, QColor, QPen, QBrush, QFont,
    QKeySequence, QPixmap, QImage, QPageSize, QPageLayout, QTransform
)
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog, QPrinterInfo

import fitz


def get_system_language():
    try:
        lang, _ = locale.getdefaultlocale()
        if lang and lang.startswith('zh'):
            return 'zh'
    except:
        pass
    return 'en'


class I18n:
    def __init__(self):
        self.lang = get_system_language()
        self._texts = {
            'app_title': {'zh': 'PDF Print Free', 'en': 'PDF Print Free'},
            'documents': {'zh': '文件:', 'en': 'Documents:'},
            'pages': {'zh': '页面 (勾选或按回车添加):', 'en': 'Pages (check or press Enter to add):'},
            'layout_settings': {'zh': '布局设置', 'en': 'Layout Settings'},
            'rows': {'zh': '行数:', 'en': 'Rows:'},
            'cols': {'zh': '列数:', 'en': 'Columns:'},
            'paper': {'zh': '纸张:', 'en': 'Paper:'},
            'orientation': {'zh': '方向:', 'en': 'Orientation:'},
            'portrait': {'zh': '纵向', 'en': 'Portrait'},
            'landscape': {'zh': '横向', 'en': 'Landscape'},
            'page_margin': {'zh': '页边距:', 'en': 'Page Margin:'},
            'element_margin': {'zh': '元素边距:', 'en': 'Element Margin:'},
            'auto_rotate': {'zh': '自动旋转', 'en': 'Auto Rotate'},
            'refresh_layout': {'zh': '刷新布局', 'en': 'Refresh Layout'},
            'clear_all': {'zh': '清空全部', 'en': 'Clear All'},
            'file': {'zh': '文件', 'en': 'File'},
            'open': {'zh': '打开', 'en': 'Open'},
            'print': {'zh': '打印', 'en': 'Print'},
            'exit': {'zh': '退出', 'en': 'Exit'},
            'view': {'zh': '视图', 'en': 'View'},
            'zoom_in': {'zh': '放大', 'en': 'Zoom In'},
            'zoom_out': {'zh': '缩小', 'en': 'Zoom Out'},
            'zoom_reset': {'zh': '重置缩放', 'en': 'Reset'},
            'clear': {'zh': '清空', 'en': 'Clear'},
            'ready': {'zh': '就绪', 'en': 'Ready'},
            'loaded': {'zh': '已加载', 'en': 'Loaded'},
            'cleared_all': {'zh': '已清空全部页面', 'en': 'Cleared all pages'},
            'no_pages': {'zh': '没有页面可打印', 'en': 'No pages to print'},
            'print_settings': {'zh': '打印设置', 'en': 'Print Settings'},
            'printer': {'zh': '打印机', 'en': 'Printer'},
            'paper_size': {'zh': '纸张大小:', 'en': 'Paper Size:'},
            'margins': {'zh': '边距', 'en': 'Margins'},
            'left': {'zh': '左:', 'en': 'Left:'},
            'top': {'zh': '上:', 'en': 'Top:'},
            'right': {'zh': '右:', 'en': 'Right:'},
            'bottom': {'zh': '下:', 'en': 'Bottom:'},
            'color_print': {'zh': '彩色打印', 'en': 'Color Print'},
            'duplex_print': {'zh': '双面打印', 'en': 'Duplex Print'},
            'warning': {'zh': '警告', 'en': 'Warning'},
            'could_not_load': {'zh': '无法加载', 'en': 'Could not load'},
            'all_supported': {'zh': '所有支持的格式', 'en': 'All Supported'},
            'pdf_files': {'zh': 'PDF 文件', 'en': 'PDF Files'},
            'xps_files': {'zh': 'XPS 文件', 'en': 'XPS Files'},
            'images': {'zh': '图片', 'en': 'Images'},
            'all_files': {'zh': '所有文件', 'en': 'All Files'},
            'page': {'zh': '页', 'en': 'Page'},
            'printed': {'zh': '已打印', 'en': 'Printed'},
            'pages_suffix': {'zh': '页', 'en': 'page(s)'},
            'row_span': {'zh': '跨行', 'en': 'RowSpan'},
            'col_span': {'zh': '跨列', 'en': 'ColSpan'},
            'page_info': {'zh': '页面', 'en': 'Page'},
        }

    def t(self, key):
        return self._texts.get(key, {}).get(self.lang, key)


i18n = I18n()


@dataclass
class PageSettings:
    rows: int = 3
    cols: int = 1
    page_margin_left: float = 20.0
    page_margin_top: float = 20.0
    page_margin_right: float = 20.0
    page_margin_bottom: float = 20.0
    element_margin: float = 10.0
    auto_rotate: bool = False
    paper_size: str = "A4"
    orientation: str = "portrait"


class PageItem(QGraphicsRectItem):
    def __init__(self, page_index, doc_index, pixmap=None, parent=None):
        super().__init__(0, 0, 100, 100, parent)
        self.page_index = page_index
        self.doc_index = doc_index
        self.source_width = 210.0
        self.source_height = 297.0
        self.setBrush(QBrush(QColor(255, 255, 255)))
        self.setPen(QPen(QColor(128, 128, 128), 1))
        self.setFlags(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable)
        self.setAcceptHoverEvents(True)
        self.setZValue(0)
        self.pixmap_item = None

        if pixmap and not pixmap.isNull():
            self.set_pixmap(pixmap)
        else:
            self.label = QGraphicsTextItem(f"P{page_index + 1}", self)
            self.label.setDefaultTextColor(QColor(128, 128, 128))
            font = QFont()
            font.setPointSize(8)
            self.label.setFont(font)
            self.label.setPos(35, 40)

    def set_pixmap(self, pixmap):
        if self.pixmap_item:
            self.pixmap_item.setPixmap(pixmap)
        else:
            self.pixmap_item = QGraphicsPixmapItem(pixmap, self)
        self.update_size_from_pixmap()

    def update_size_from_pixmap(self):
        if self.pixmap_item and not self.pixmap_item.pixmap().isNull():
            pm = self.pixmap_item.pixmap()
            self.setRect(0, 0, pm.width() + 4, pm.height() + 4)
            self.pixmap_item.setPos(2, 2)
            if hasattr(self, 'label'):
                self.label.setPos(2, pm.height() + 2)
                self.label.setDefaultTextColor(QColor(80, 80, 80))
                font = QFont()
                font.setPointSize(7)
                self.label.setFont(font)

    def set_selected(self, selected):
        if selected:
            self.setPen(QPen(QColor(0, 120, 215), 2))
        else:
            self.setPen(QPen(QColor(128, 128, 128), 1))

    def mousePressEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            self.set_selected(not self.isSelected())
            self.setSelected(not self.isSelected())
        else:
            scene = self.scene()
            if scene:
                for item in scene.selectedItems():
                    if item != self:
                        item.setSelected(False)
                        if isinstance(item, PageItem):
                            item.set_selected(False)
            self.set_selected(True)
            self.setSelected(True)
        super().mousePressEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemSelectedChange:
            self.set_selected(bool(value))
        return super().itemChange(change, value)


class PaperItem(QGraphicsRectItem):
    def __init__(self, width, height, parent=None):
        super().__init__(0, 0, width, height, parent)
        self.setBrush(QBrush(QColor(255, 255, 255)))
        self.setPen(QPen(QColor(180, 180, 180), 2))
        self.setZValue(-1)
        self.setAcceptHoverEvents(False)
        self.setFlags(QGraphicsItem.GraphicsItemFlag(0))


class PreviewCanvas(QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setBackgroundBrush(QBrush(QColor(200, 200, 200)))
        self.setMinimumSize(400, 300)
        self.zoom_factor = 1.0
        self.pages = []
        self.papers = []

    def wheelEvent(self, event):
        if event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            delta = event.angleDelta().y()
            if delta > 0:
                self.zoom_in()
            else:
                self.zoom_out()
        else:
            super().wheelEvent(event)

    def zoom_in(self):
        self.zoom_factor *= 1.1
        self.apply_zoom()

    def zoom_out(self):
        self.zoom_factor /= 1.1
        self.apply_zoom()

    def zoom_reset(self):
        self.zoom_factor = 1.0
        self.apply_zoom()

    def apply_zoom(self):
        self.resetTransform()
        self.scale(self.zoom_factor, self.zoom_factor)

    def fit_to_view(self):
        if not self.pages:
            return
        rect = self.scene.itemsBoundingRect()
        if rect.isEmpty():
            return
        self.fitInView(rect, Qt.AspectRatioMode.KeepAspectRatio)
        transform = self.transform()
        self.zoom_factor = transform.m11()

    def clear_pages(self):
        self.scene.clear()
        self.pages = []
        self.papers = []

    def add_page(self, page_index, doc_index, pixmap=None):
        item = PageItem(page_index, doc_index, pixmap)
        self.scene.addItem(item)
        self.pages.append(item)
        return item

    def add_paper(self, x, y, width, height):
        paper = PaperItem(width, height)
        paper.setPos(x, y)
        self.scene.addItem(paper)
        self.papers.append(paper)
        return paper

    def get_selected_pages(self):
        return [item for item in self.scene.selectedItems() if isinstance(item, PageItem)]

    def delete_selected(self):
        for item in self.get_selected_pages():
            self.scene.removeItem(item)
            if item in self.pages:
                self.pages.remove(item)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete:
            self.delete_selected()
        elif event.key() == Qt.Key.Key_A and event.modifiers() == Qt.KeyboardModifier.ControlModifier:
            for item in self.pages:
                item.setSelected(True)
                item.set_selected(True)
        else:
            super().keyPressEvent(event)


class DocumentItem:
    def __init__(self, file_path):
        self.file_path = file_path
        self.file_name = os.path.basename(file_path)
        self.page_count = 0
        self.pages = []
        self.doc_type = self._detect_type()
        self._doc = None
        self._load_info()

    def _detect_type(self):
        ext = Path(self.file_path).suffix.lower()
        if ext == '.pdf':
            return 'PDF'
        elif ext in ('.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'):
            return 'Image'
        elif ext == '.xps':
            return 'XPS'
        return 'Unknown'

    def _load_info(self):
        if self.doc_type == 'PDF':
            try:
                self._doc = fitz.open(self.file_path)
                self.page_count = len(self._doc)
                for i in range(self.page_count):
                    page = self._doc.load_page(i)
                    rect = page.rect
                    self.pages.append({
                        'width': rect.width * 0.3528,
                        'height': rect.height * 0.3528,
                        'index': i
                    })
            except Exception as e:
                print(f"Error loading PDF: {e}")
                self.page_count = 0
        elif self.doc_type == 'Image':
            try:
                img = QImage(self.file_path)
                if not img.isNull():
                    w_mm = img.width() * 25.4 / 96
                    h_mm = img.height() * 25.4 / 96
                    self.page_count = 1
                    self.pages.append({'width': w_mm, 'height': h_mm, 'index': 0})
                else:
                    self.page_count = 1
                    self.pages.append({'width': 210, 'height': 297, 'index': 0})
            except:
                self.page_count = 1
                self.pages.append({'width': 210, 'height': 297, 'index': 0})
        elif self.doc_type == 'XPS':
            try:
                self._doc = fitz.open(self.file_path)
                self.page_count = len(self._doc)
                for i in range(self.page_count):
                    page = self._doc.load_page(i)
                    rect = page.rect
                    self.pages.append({
                        'width': rect.width * 0.3528,
                        'height': rect.height * 0.3528,
                        'index': i
                    })
            except Exception as e:
                print(f"Error loading XPS: {e}")
                self.page_count = 0
        else:
            self.page_count = 1
            self.pages.append({'width': 210, 'height': 297, 'index': 0})

    def render_page(self, page_index, zoom=2.0):
        if self.doc_type == 'PDF' and self._doc:
            try:
                page = self._doc.load_page(page_index)
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
                return QPixmap.fromImage(img)
            except Exception as e:
                print(f"Render error: {e}")
                return None
        elif self.doc_type == 'Image':
            try:
                img = QImage(self.file_path)
                if not img.isNull():
                    pm = QPixmap.fromImage(img)
                    scaled_pm = pm.scaled(
                        int(pm.width() * zoom), int(pm.height() * zoom),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    )
                    return scaled_pm
            except Exception as e:
                print(f"Image render error: {e}")
            return None
        elif self.doc_type == 'XPS' and self._doc:
            try:
                page = self._doc.load_page(page_index)
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride, QImage.Format.Format_RGB888)
                return QPixmap.fromImage(img)
            except Exception as e:
                print(f"XPS render error: {e}")
                return None
        return None

    def close(self):
        if self._doc:
            try:
                self._doc.close()
            except:
                pass
            self._doc = None


class PrintSettingsDialog(QDialog):
    def __init__(self, settings: PageSettings, parent=None):
        super().__init__(parent)
        self.settings = settings
        self.setWindowTitle(i18n.t('print_settings'))
        self.setMinimumWidth(400)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        printer_group = QGroupBox(i18n.t('printer'))
        printer_layout = QFormLayout()

        self.combo_printer = QComboBox()
        printers = QPrinterInfo.availablePrinters()
        for p in printers:
            self.combo_printer.addItem(p.printerName())
        default = QPrinterInfo.defaultPrinter()
        if default:
            self.combo_printer.setCurrentText(default.printerName())
        printer_layout.addRow(i18n.t('printer') + ":", self.combo_printer)

        self.combo_paper = QComboBox()
        paper_sizes = [
            ("A4", QPageSize.PageSizeId.A4),
            ("A3", QPageSize.PageSizeId.A3),
            ("A5", QPageSize.PageSizeId.A5),
            ("Letter", QPageSize.PageSizeId.Letter),
            ("Legal", QPageSize.PageSizeId.Legal),
        ]
        for name, size in paper_sizes:
            self.combo_paper.addItem(name, size)
        if self.settings.paper_size == "A3":
            self.combo_paper.setCurrentIndex(1)
        elif self.settings.paper_size == "A5":
            self.combo_paper.setCurrentIndex(2)
        else:
            self.combo_paper.setCurrentIndex(0)
        printer_layout.addRow(i18n.t('paper_size'), self.combo_paper)

        self.combo_orientation = QComboBox()
        self.combo_orientation.addItems([i18n.t('portrait'), i18n.t('landscape')])
        if self.settings.orientation == "landscape":
            self.combo_orientation.setCurrentIndex(1)
        printer_layout.addRow(i18n.t('orientation'), self.combo_orientation)

        printer_group.setLayout(printer_layout)
        layout.addWidget(printer_group)

        margin_group = QGroupBox(i18n.t('margins'))
        margin_layout = QGridLayout()

        self.spin_left = QDoubleSpinBox()
        self.spin_left.setRange(0, 50)
        self.spin_left.setValue(self.settings.page_margin_left)
        self.spin_left.setSuffix(" mm")
        margin_layout.addWidget(QLabel(i18n.t('left')), 0, 0)
        margin_layout.addWidget(self.spin_left, 0, 1)

        self.spin_top = QDoubleSpinBox()
        self.spin_top.setRange(0, 50)
        self.spin_top.setValue(self.settings.page_margin_top)
        self.spin_top.setSuffix(" mm")
        margin_layout.addWidget(QLabel(i18n.t('top')), 0, 2)
        margin_layout.addWidget(self.spin_top, 0, 3)

        self.spin_right = QDoubleSpinBox()
        self.spin_right.setRange(0, 50)
        self.spin_right.setValue(self.settings.page_margin_right)
        self.spin_right.setSuffix(" mm")
        margin_layout.addWidget(QLabel(i18n.t('right')), 1, 0)
        margin_layout.addWidget(self.spin_right, 1, 1)

        self.spin_bottom = QDoubleSpinBox()
        self.spin_bottom.setRange(0, 50)
        self.spin_bottom.setValue(self.settings.page_margin_bottom)
        self.spin_bottom.setSuffix(" mm")
        margin_layout.addWidget(QLabel(i18n.t('bottom')), 1, 2)
        margin_layout.addWidget(self.spin_bottom, 1, 3)

        margin_group.setLayout(margin_layout)
        layout.addWidget(margin_group)

        self.chk_color = QCheckBox(i18n.t('color_print'))
        self.chk_color.setChecked(True)
        layout.addWidget(self.chk_color)

        self.chk_duplex = QCheckBox(i18n.t('duplex_print'))
        layout.addWidget(self.chk_duplex)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def get_settings(self):
        paper_text = self.combo_paper.currentText()
        orientation_text = "landscape" if self.combo_orientation.currentIndex() == 1 else "portrait"
        return {
            'printer': self.combo_printer.currentText(),
            'paper_size': self.combo_paper.currentData(),
            'paper_size_text': paper_text,
            'orientation': orientation_text,
            'margin_left': self.spin_left.value(),
            'margin_top': self.spin_top.value(),
            'margin_right': self.spin_right.value(),
            'margin_bottom': self.spin_bottom.value(),
            'color': self.chk_color.isChecked(),
            'duplex': self.chk_duplex.isChecked(),
        }


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.documents = []
        self.settings = PageSettings()
        self.source_pages = []
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle(i18n.t('app_title'))
        self.setGeometry(100, 100, 1024, 768)
        self.center_window()

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(splitter)

        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)

        self.doc_list = QListWidget()
        self.doc_list.setMaximumWidth(320)
        self.doc_list.itemClicked.connect(self.on_doc_selected)
        self.doc_list.setAcceptDrops(True)
        self.doc_list.dragEnterEvent = self.doc_list_drag_enter
        self.doc_list.dragMoveEvent = self.doc_list_drag_move
        self.doc_list.dropEvent = self.doc_list_drop
        left_layout.addWidget(QLabel(i18n.t('documents')))
        left_layout.addWidget(self.doc_list)

        self.page_table = QTableWidget()
        self.page_table.setMaximumWidth(420)
        self.page_table.setColumnCount(4)
        self.page_table.setHorizontalHeaderLabels([
            "", i18n.t('page_info'), i18n.t('row_span'), i18n.t('col_span')
        ])
        self.page_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.page_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.page_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.page_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.page_table.setColumnWidth(0, 30)
        self.page_table.setColumnWidth(2, 60)
        self.page_table.setColumnWidth(3, 60)
        self.page_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.page_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.page_table.verticalHeader().setVisible(False)
        left_layout.addWidget(QLabel(i18n.t('pages')))
        left_layout.addWidget(self.page_table)

        splitter.addWidget(left_panel)

        center_panel = QWidget()
        center_layout = QVBoxLayout(center_panel)
        center_layout.setContentsMargins(5, 5, 5, 5)

        self.canvas = PreviewCanvas()
        center_layout.addWidget(self.canvas)

        splitter.addWidget(center_panel)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(5, 5, 5, 5)

        settings_group = QGroupBox(i18n.t('layout_settings'))
        settings_layout = QFormLayout()

        self.spin_rows = QSpinBox()
        self.spin_rows.setRange(1, 20)
        self.spin_rows.setValue(self.settings.rows)
        self.spin_rows.valueChanged.connect(self.on_settings_changed)
        settings_layout.addRow(i18n.t('rows'), self.spin_rows)

        self.spin_cols = QSpinBox()
        self.spin_cols.setRange(1, 20)
        self.spin_cols.setValue(self.settings.cols)
        self.spin_cols.valueChanged.connect(self.on_settings_changed)
        settings_layout.addRow(i18n.t('cols'), self.spin_cols)

        self.combo_paper = QComboBox()
        self.combo_paper.addItems(["A4", "A3"])
        self.combo_paper.currentTextChanged.connect(self.on_paper_changed)
        settings_layout.addRow(i18n.t('paper'), self.combo_paper)

        self.combo_orientation = QComboBox()
        self.combo_orientation.addItems([i18n.t('portrait'), i18n.t('landscape')])
        self.combo_orientation.currentTextChanged.connect(self.on_orientation_changed)
        settings_layout.addRow(i18n.t('orientation'), self.combo_orientation)

        self.spin_page_margin = QDoubleSpinBox()
        self.spin_page_margin.setRange(0, 100)
        self.spin_page_margin.setValue(self.settings.page_margin_left)
        self.spin_page_margin.setSuffix(" mm")
        self.spin_page_margin.valueChanged.connect(self.on_settings_changed)
        settings_layout.addRow(i18n.t('page_margin'), self.spin_page_margin)

        self.spin_element_margin = QDoubleSpinBox()
        self.spin_element_margin.setRange(0, 50)
        self.spin_element_margin.setValue(self.settings.element_margin)
        self.spin_element_margin.setSuffix(" mm")
        self.spin_element_margin.valueChanged.connect(self.on_settings_changed)
        settings_layout.addRow(i18n.t('element_margin'), self.spin_element_margin)

        self.chk_auto_rotate = QCheckBox(i18n.t('auto_rotate'))
        self.chk_auto_rotate.setChecked(self.settings.auto_rotate)
        self.chk_auto_rotate.stateChanged.connect(self.on_settings_changed)
        settings_layout.addRow(self.chk_auto_rotate)

        settings_group.setLayout(settings_layout)
        right_layout.addWidget(settings_group)

        self.btn_refresh = QPushButton(i18n.t('refresh_layout'))
        self.btn_refresh.clicked.connect(self.refresh_layout)
        right_layout.addWidget(self.btn_refresh)

        self.btn_clear = QPushButton(i18n.t('clear_all'))
        self.btn_clear.clicked.connect(self.clear_all_pages)
        right_layout.addWidget(self.btn_clear)

        right_layout.addStretch()
        splitter.addWidget(right_panel)

        splitter.setSizes([300, 800, 250])

        self.create_toolbar()
        self.create_menu()
        self.create_statusbar()

    def create_toolbar(self):
        toolbar = QToolBar()
        self.addToolBar(toolbar)

        self.act_open = QAction(i18n.t('open'), self)
        self.act_open.setShortcut(QKeySequence.StandardKey.Open)
        self.act_open.triggered.connect(self.open_files)
        toolbar.addAction(self.act_open)

        self.act_print = QAction(i18n.t('print'), self)
        self.act_print.setShortcut(QKeySequence.StandardKey.Print)
        self.act_print.triggered.connect(self.print_layout)
        toolbar.addAction(self.act_print)

        toolbar.addSeparator()

        self.act_zoom_in = QAction(i18n.t('zoom_in'), self)
        self.act_zoom_in.triggered.connect(self.canvas.zoom_in)
        toolbar.addAction(self.act_zoom_in)

        self.act_zoom_out = QAction(i18n.t('zoom_out'), self)
        self.act_zoom_out.triggered.connect(self.canvas.zoom_out)
        toolbar.addAction(self.act_zoom_out)

        self.act_zoom_reset = QAction(i18n.t('zoom_reset'), self)
        self.act_zoom_reset.triggered.connect(self.canvas.zoom_reset)
        toolbar.addAction(self.act_zoom_reset)

        toolbar.addSeparator()

        self.act_clear = QAction(i18n.t('clear'), self)
        self.act_clear.triggered.connect(self.clear_all_pages)
        toolbar.addAction(self.act_clear)

    def create_menu(self):
        menubar = self.menuBar()

        file_menu = menubar.addMenu(i18n.t('file'))
        file_menu.addAction(self.act_open)
        file_menu.addSeparator()
        file_menu.addAction(self.act_print)
        file_menu.addSeparator()

        act_exit = QAction(i18n.t('exit'), self)
        act_exit.triggered.connect(self.close)
        file_menu.addAction(act_exit)

        view_menu = menubar.addMenu(i18n.t('view'))
        view_menu.addAction(self.act_zoom_in)
        view_menu.addAction(self.act_zoom_out)
        view_menu.addAction(self.act_zoom_reset)

    def create_statusbar(self):
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage(i18n.t('ready'))

    def get_paper_size_mm(self):
        if self.settings.paper_size == "A3":
            return 297.0, 420.0
        return 210.0, 297.0

    def on_paper_changed(self, text):
        self.settings.paper_size = text
        self.on_settings_changed()

    def on_orientation_changed(self, text):
        self.settings.orientation = text.lower()
        self.on_settings_changed()

    def on_settings_changed(self):
        old_rows = self.settings.rows
        old_cols = self.settings.cols
        self.settings.rows = self.spin_rows.value()
        self.settings.cols = self.spin_cols.value()
        self.settings.page_margin_left = self.spin_page_margin.value()
        self.settings.page_margin_top = self.spin_page_margin.value()
        self.settings.page_margin_right = self.spin_page_margin.value()
        self.settings.page_margin_bottom = self.spin_page_margin.value()
        self.settings.element_margin = self.spin_element_margin.value()
        self.settings.auto_rotate = self.chk_auto_rotate.isChecked()
        if self.settings.rows < old_rows or self.settings.cols < old_cols:
            for sp in self.source_pages:
                sp['row_span'] = 1
                sp['col_span'] = 1
        self._update_spinbox_ranges()
        self.arrange_pages()

    def _update_spinbox_ranges(self):
        for row in range(self.page_table.rowCount()):
            row_spin = self.page_table.cellWidget(row, 2)
            col_spin = self.page_table.cellWidget(row, 3)
            if row_spin:
                row_spin.blockSignals(True)
                row_spin.setRange(1, self.settings.rows)
                if row_spin.value() > self.settings.rows:
                    row_spin.setValue(1)
                row_spin.blockSignals(False)
            if col_spin:
                col_spin.blockSignals(True)
                col_spin.setRange(1, self.settings.cols)
                if col_spin.value() > self.settings.cols:
                    col_spin.setValue(1)
                col_spin.blockSignals(False)

    def refresh_layout(self):
        self.arrange_pages()

    def arrange_pages(self):
        settings = self.settings
        pw_mm, ph_mm = self.get_paper_size_mm()

        if settings.orientation == "landscape":
            pw_mm, ph_mm = ph_mm, pw_mm

        paper_width = pw_mm * 3.78
        paper_height = ph_mm * 3.78

        margin_left = settings.page_margin_left * 3.78
        margin_top = settings.page_margin_top * 3.78
        margin_right = settings.page_margin_right * 3.78
        margin_bottom = settings.page_margin_bottom * 3.78

        content_width = paper_width - margin_left - margin_right
        content_height = paper_height - margin_top - margin_bottom

        cell_width = (content_width - (settings.cols - 1) * settings.element_margin * 3.78) / settings.cols
        cell_height = (content_height - (settings.rows - 1) * settings.element_margin * 3.78) / settings.rows

        self.canvas.scene.clear()
        self.canvas.pages = []
        self.canvas.papers = []

        papers = []
        current_paper = [[False] * settings.cols for _ in range(settings.rows)]
        papers.append(current_paper)

        for sp in self.source_pages:
            doc_index = sp['doc_index']
            page_index = sp['page_index']
            row_span = sp['row_span']
            col_span = sp['col_span']
            doc = self.documents[doc_index]
            pixmap = doc.render_page(page_index, zoom=2.0)
            page_item = self.canvas.add_page(page_index, doc_index, pixmap)
            page_item.source_width = doc.pages[page_index]['width']
            page_item.source_height = doc.pages[page_index]['height']
            page_item._row_span = row_span
            page_item._col_span = col_span

            placed = False
            for paper_idx, grid in enumerate(papers):
                for r in range(settings.rows - row_span + 1):
                    for c in range(settings.cols - col_span + 1):
                        can_place = True
                        for dr in range(row_span):
                            for dc in range(col_span):
                                if grid[r + dr][c + dc]:
                                    can_place = False
                                    break
                            if not can_place:
                                break
                        if can_place:
                            for dr in range(row_span):
                                for dc in range(col_span):
                                    grid[r + dr][c + dc] = True
                            page_item._paper_idx = paper_idx
                            page_item._grid_row = r
                            page_item._grid_col = c
                            placed = True
                            break
                    if placed:
                        break
                if placed:
                    break

            if not placed:
                new_grid = [[False] * settings.cols for _ in range(settings.rows)]
                papers.append(new_grid)
                for dr in range(row_span):
                    for dc in range(col_span):
                        new_grid[dr][dc] = True
                page_item._paper_idx = len(papers) - 1
                page_item._grid_row = 0
                page_item._grid_col = 0

        for paper_idx in range(len(papers)):
            paper_x = 0
            paper_y = paper_idx * (paper_height + 40)
            self.canvas.add_paper(paper_x, paper_y, paper_width, paper_height)

        for item in self.canvas.pages:
            paper_idx = getattr(item, '_paper_idx', 0)
            r = getattr(item, '_grid_row', 0)
            c = getattr(item, '_grid_col', 0)
            row_span = getattr(item, '_row_span', 1)
            col_span = getattr(item, '_col_span', 1)

            paper_x = 0
            paper_y = paper_idx * (paper_height + 40)

            span_w = col_span * cell_width + (col_span - 1) * settings.element_margin * 3.78
            span_h = row_span * cell_height + (row_span - 1) * settings.element_margin * 3.78

            x = paper_x + margin_left + c * (cell_width + settings.element_margin * 3.78)
            y = paper_y + margin_top + r * (cell_height + settings.element_margin * 3.78)

            item.setPos(x, y)
            item.setVisible(True)

            if item.pixmap_item and not item.pixmap_item.pixmap().isNull():
                pm = item.pixmap_item.pixmap()
                src_w = pm.width()
                src_h = pm.height()

                if settings.auto_rotate:
                    cell_ratio = span_w / span_h
                    page_ratio = src_w / src_h
                    if (cell_ratio > 1 and page_ratio < 1) or (cell_ratio < 1 and page_ratio > 1):
                        src_w, src_h = src_h, src_w
                        pm = pm.transformed(QTransform().rotate(-90))

                scale_w = span_w / src_w
                scale_h = span_h / src_h
                scale = min(scale_w, scale_h)

                new_w = src_w * scale
                new_h = src_h * scale

                offset_x = (span_w - new_w) / 2
                offset_y = (span_h - new_h) / 2

                item.setRect(0, 0, span_w, span_h)
                item.pixmap_item.setPixmap(pm)
                item.pixmap_item.setScale(scale)
                item.pixmap_item.setPos(2 + offset_x, 2 + offset_y)
                if hasattr(item, 'label'):
                    item.label.setPos(2, span_h + 2)

        self.canvas.fit_to_view()

    def clear_all_pages(self):
        self.canvas.clear_pages()
        self.source_pages = []
        self.status.showMessage(i18n.t('cleared_all'))

    def open_files(self):
        files, _ = QFileDialog.getOpenFileNames(
            self,
            i18n.t('open'),
            "",
            f"{i18n.t('all_supported')} (*.pdf *.xps *.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp);;"
            f"{i18n.t('pdf_files')} (*.pdf);;"
            f"{i18n.t('xps_files')} (*.xps);;"
            f"{i18n.t('images')} (*.jpg *.jpeg *.png *.bmp *.gif *.tiff *.webp);;"
            f"{i18n.t('all_files')} (*.*)"
        )
        for f in files:
            self.add_document(f)

    def add_document(self, file_path):
        doc = DocumentItem(file_path)
        if doc.page_count > 0:
            doc_index = len(self.documents)
            self.documents.append(doc)
            item = QListWidgetItem(f"{doc.file_name} ({doc.doc_type}, {doc.page_count} {i18n.t('pages_suffix')})")
            item.setData(Qt.ItemDataRole.UserRole, doc_index)
            self.doc_list.addItem(item)
            self.status.showMessage(f"{i18n.t('loaded')}: {doc.file_name}")
            if doc.page_count > 0:
                self._toggle_page(doc_index, 0, True)
                self.arrange_pages()
        else:
            QMessageBox.warning(self, i18n.t('warning'), f"{i18n.t('could_not_load')}: {file_path}")

    def on_doc_selected(self, item):
        doc_index = item.data(Qt.ItemDataRole.UserRole)
        if doc_index is None or doc_index < 0 or doc_index >= len(self.documents):
            return
        doc = self.documents[doc_index]
        self.page_table.blockSignals(True)
        self.page_table.setRowCount(0)
        for i, page in enumerate(doc.pages):
            row = self.page_table.rowCount()
            self.page_table.insertRow(row)
            chk_item = QTableWidgetItem()
            chk_item.setFlags(Qt.ItemFlag.ItemIsUserCheckable | Qt.ItemFlag.ItemIsEnabled)
            is_checked = any(sp['doc_index'] == doc_index and sp['page_index'] == i for sp in self.source_pages)
            chk_item.setCheckState(Qt.CheckState.Checked if is_checked else Qt.CheckState.Unchecked)
            chk_item.setData(Qt.ItemDataRole.UserRole, (doc_index, i))
            self.page_table.setItem(row, 0, chk_item)
            info_item = QTableWidgetItem(f"{i18n.t('page')} {i + 1} ({page['width']:.0f}x{page['height']:.0f}mm)")
            info_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.page_table.setItem(row, 1, info_item)
            span_data = self._get_span(doc_index, i)
            row_spin = QSpinBox()
            row_spin.setRange(1, self.settings.rows)
            row_spin.setValue(span_data['row_span'])
            row_spin.valueChanged.connect(lambda val, di=doc_index, pi=i: self._on_row_span_changed(di, pi, val))
            self.page_table.setCellWidget(row, 2, row_spin)
            col_spin = QSpinBox()
            col_spin.setRange(1, self.settings.cols)
            col_spin.setValue(span_data['col_span'])
            col_spin.valueChanged.connect(lambda val, di=doc_index, pi=i: self._on_col_span_changed(di, pi, val))
            self.page_table.setCellWidget(row, 3, col_spin)
        self.page_table.blockSignals(False)
        try:
            self.page_table.itemChanged.disconnect(self.on_page_checked)
        except:
            pass
        self.page_table.itemChanged.connect(self.on_page_checked)
        self.page_table.keyPressEvent = self.on_page_table_key_press

    def _get_span(self, doc_index, page_index):
        for sp in self.source_pages:
            if sp['doc_index'] == doc_index and sp['page_index'] == page_index:
                return sp
        return {'row_span': 1, 'col_span': 1}

    def _on_row_span_changed(self, doc_index, page_index, val):
        for sp in self.source_pages:
            if sp['doc_index'] == doc_index and sp['page_index'] == page_index:
                sp['row_span'] = val
                break
        self.arrange_pages()

    def _on_col_span_changed(self, doc_index, page_index, val):
        for sp in self.source_pages:
            if sp['doc_index'] == doc_index and sp['page_index'] == page_index:
                sp['col_span'] = val
                break
        self.arrange_pages()

    def on_page_table_key_press(self, event):
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            current_row = self.page_table.currentRow()
            if current_row >= 0:
                chk_item = self.page_table.item(current_row, 0)
                if chk_item:
                    self.page_table.blockSignals(True)
                    current_state = chk_item.checkState()
                    new_state = Qt.CheckState.Unchecked if current_state == Qt.CheckState.Checked else Qt.CheckState.Checked
                    chk_item.setCheckState(new_state)
                    self.page_table.blockSignals(False)
                    if current_row < self.page_table.rowCount() - 1:
                        self.page_table.setCurrentCell(current_row + 1, 0)
        else:
            QTableWidget.keyPressEvent(self.page_table, event)

    def on_page_checked(self, item):
        data = item.data(Qt.ItemDataRole.UserRole)
        if data is None:
            return
        doc_index, page_index = data
        checked = item.checkState() == Qt.CheckState.Checked
        self.page_table.blockSignals(True)
        self._toggle_page(doc_index, page_index, checked)
        self.page_table.blockSignals(False)

    def _toggle_page(self, doc_index, page_index, add):
        if add:
            if not any(sp['doc_index'] == doc_index and sp['page_index'] == page_index for sp in self.source_pages):
                row_span, col_span = self._read_span_from_table(doc_index, page_index)
                self.source_pages.append({
                    'doc_index': doc_index,
                    'page_index': page_index,
                    'row_span': row_span,
                    'col_span': col_span
                })
        else:
            self.source_pages = [sp for sp in self.source_pages
                                 if not (sp['doc_index'] == doc_index and sp['page_index'] == page_index)]
        self.arrange_pages()

    def _read_span_from_table(self, doc_index, page_index):
        for row in range(self.page_table.rowCount()):
            item = self.page_table.item(row, 0)
            if item and item.data(Qt.ItemDataRole.UserRole) == (doc_index, page_index):
                row_spin = self.page_table.cellWidget(row, 2)
                col_spin = self.page_table.cellWidget(row, 3)
                rs = row_spin.value() if row_spin else 1
                cs = col_spin.value() if col_spin else 1
                return rs, cs
        return 1, 1

    def doc_list_drag_enter(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def doc_list_drag_move(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
        else:
            event.ignore()

    def doc_list_drop(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.accept()
            for url in event.mimeData().urls():
                file_path = url.toLocalFile()
                if file_path:
                    self.add_document(file_path)
        else:
            event.ignore()

    def print_layout(self):
        if not self.canvas.pages:
            QMessageBox.information(self, i18n.t('print'), i18n.t('no_pages'))
            return

        dialog = PrintSettingsDialog(self.settings, self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        settings = dialog.get_settings()
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPrinterName(settings['printer'])

        paper_map = {
            "A4": QPageSize.PageSizeId.A4,
            "A3": QPageSize.PageSizeId.A3
        }
        printer.setPageSize(QPageSize(paper_map.get(self.settings.paper_size, QPageSize.PageSizeId.A4)))

        if self.settings.orientation == "landscape":
            printer.setPageOrientation(QPageLayout.Orientation.Landscape)
        else:
            printer.setPageOrientation(QPageLayout.Orientation.Portrait)
        printer.setColorMode(
            QPrinter.ColorMode.Color if settings['color'] else QPrinter.ColorMode.GrayScale
        )

        margin_left = self.settings.page_margin_left
        margin_top = self.settings.page_margin_top
        margin_right = self.settings.page_margin_right
        margin_bottom = self.settings.page_margin_bottom

        painter = QPainter(printer)

        pw_mm, ph_mm = self.get_paper_size_mm()
        if self.settings.orientation == "landscape":
            pw_mm, ph_mm = ph_mm, pw_mm

        content_width = pw_mm - margin_left - margin_right
        content_height = ph_mm - margin_top - margin_bottom
        cell_width = (content_width - (self.settings.cols - 1) * self.settings.element_margin) / self.settings.cols
        cell_height = (content_height - (self.settings.rows - 1) * self.settings.element_margin) / self.settings.rows

        paper_indices = sorted(set(getattr(item, '_paper_idx', 0) for item in self.canvas.pages))
        total_papers = len(paper_indices)

        for paper_idx in paper_indices:
            if paper_idx > 0:
                printer.newPage()

            for item in self.canvas.pages:
                if getattr(item, '_paper_idx', 0) != paper_idx:
                    continue

                r = getattr(item, '_grid_row', 0)
                c = getattr(item, '_grid_col', 0)
                row_span = getattr(item, '_row_span', 1)
                col_span = getattr(item, '_col_span', 1)

                span_w = col_span * cell_width + (col_span - 1) * self.settings.element_margin
                span_h = row_span * cell_height + (row_span - 1) * self.settings.element_margin

                x = margin_left + c * (cell_width + self.settings.element_margin)
                y = margin_top + r * (cell_height + self.settings.element_margin)

                if item.pixmap_item and item.pixmap_item.pixmap():
                    pm = item.pixmap_item.pixmap()
                    src_w = pm.width()
                    src_h = pm.height()

                    scale_w = (span_w * printer.resolution() / 25.4) / src_w
                    scale_h = (span_h * printer.resolution() / 25.4) / src_h
                    scale = min(scale_w, scale_h)

                    new_w = src_w * scale
                    new_h = src_h * scale
                    offset_x = ((span_w * printer.resolution() / 25.4) - new_w) / 2
                    offset_y = ((span_h * printer.resolution() / 25.4) - new_h) / 2

                    painter.drawPixmap(int(x * printer.resolution() / 25.4 + offset_x), int(y * printer.resolution() / 25.4 + offset_y), pm.scaled(
                        int(new_w), int(new_h),
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation
                    ))
                else:
                    painter.setPen(QPen(QColor(0, 0, 0), 1))
                    painter.setBrush(QBrush(QColor(255, 255, 255)))
                    painter.drawRect(int(x * printer.resolution() / 25.4), int(y * printer.resolution() / 25.4), int(span_w * printer.resolution() / 25.4), int(span_h * printer.resolution() / 25.4))

        painter.end()
        self.status.showMessage(f"{i18n.t('printed')} {total_papers} {i18n.t('pages_suffix')}")

    def closeEvent(self, event):
        for doc in self.documents:
            doc.close()
        event.accept()

    def center_window(self):
        screen = QApplication.primaryScreen().geometry()
        size = self.geometry()
        x = (screen.width() - size.width()) // 2
        y = (screen.height() - size.height()) // 2
        self.move(x, y)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
