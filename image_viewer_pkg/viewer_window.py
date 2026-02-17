"""
主窗口模块
包含 ModernImageViewer 主窗口类
"""

from __future__ import annotations

import io
import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

from PIL import Image
from PySide6.QtCore import Qt
from PySide6.QtGui import (
    QPixmap,
    QDragEnterEvent,
    QDropEvent,
    QKeyEvent,
    QAction,
    QFontMetrics,
)
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QFrame,
    QFileDialog,
    QStatusBar,
    QToolBar,
    QSplitter,
    QGroupBox,
    QGridLayout,
    QSpinBox,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
    QMenu,
)

from .graphics_view import ImageGraphicsView
from .yuv_reader import YUVReader
from .converter import ImageFormatConverter


def load_stylesheet() -> str:
    """加载样式表"""
    style_path = Path(__file__).parent / "styles" / "dark_theme.qss"
    if style_path.exists():
        return style_path.read_text(encoding="utf-8")
    return ""


class RecentFilesManager:
    """最近文件历史管理器"""
    
    MAX_RECENT_FILES = 10
    
    def __init__(self):
        self._config_path = Path.home() / ".image_viewer_pro" / "recent_files.json"
        self._recent_files: list[str] = []
        self._load()
    
    def _load(self) -> None:
        """加载最近文件列表"""
        try:
            if self._config_path.exists():
                data = json.loads(self._config_path.read_text(encoding="utf-8"))
                self._recent_files = data.get("recent_files", [])[:self.MAX_RECENT_FILES]
        except Exception:
            self._recent_files = []
    
    def _save(self) -> None:
        """保存最近文件列表"""
        try:
            self._config_path.parent.mkdir(parents=True, exist_ok=True)
            data = {"recent_files": self._recent_files}
            self._config_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
    
    def add_file(self, filepath: str) -> None:
        """添加文件到最近列表"""
        # 移除已存在的同一文件
        if filepath in self._recent_files:
            self._recent_files.remove(filepath)
        # 插入到开头
        self._recent_files.insert(0, filepath)
        # 保持最大数量
        self._recent_files = self._recent_files[:self.MAX_RECENT_FILES]
        self._save()
    
    def get_files(self) -> list[str]:
        """获取最近文件列表"""
        # 过滤掉不存在的文件
        self._recent_files = [f for f in self._recent_files if Path(f).exists()]
        return self._recent_files.copy()
    
    def clear(self) -> None:
        """清空最近文件列表"""
        self._recent_files = []
        self._save()


class ModernImageViewer(QMainWindow):
    """现代化图像查看器主窗口"""

    # 支持的图像文件扩展名
    SUPPORTED_EXTENSIONS = {
        ".png", ".jpg", ".jpeg", ".bmp", ".gif",
        ".tiff", ".tif", ".webp", ".yuv", ".raw",
        ".nv12", ".nv21", ".yuyv", ".uyvy",
    }

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Viewer Pro")
        self.setMinimumSize(1400, 900)

        self.current_image: Image.Image | None = None
        self.image_path: str | None = None
        self.current_zoom = 1.0
        
        # 最近文件管理器
        self.recent_files_manager = RecentFilesManager()

        self.setupUI()
        self.setupStyle()

    def setupStyle(self) -> None:
        """设置应用程序样式"""
        stylesheet = load_stylesheet()
        if stylesheet:
            self.setStyleSheet(stylesheet)

    def setupUI(self) -> None:
        """设置用户界面"""
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 创建分割器
        self.splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(self.splitter)

        # ===== 左侧边栏 =====
        sidebar = self.createSidebar()
        self.splitter.addWidget(sidebar)

        # ===== 中央图像显示区域 =====
        center_widget = self.createCenterArea()
        self.splitter.addWidget(center_widget)

        # 设置分割比例
        self.splitter.setSizes([340, 1060])
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

        # 创建工具栏和菜单栏
        self.createMenuBar()
        self.createToolbar()
        self.createStatusBar()

    def createMenuBar(self) -> None:
        """创建菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件(&F)")
        
        open_action = QAction("打开(&O)", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.openImage)
        file_menu.addAction(open_action)
        
        # 最近文件子菜单
        self.recent_menu = QMenu("最近打开(&R)", self)
        file_menu.addMenu(self.recent_menu)
        self.updateRecentFilesMenu()
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出(&X)", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def updateRecentFilesMenu(self) -> None:
        """更新最近文件菜单"""
        self.recent_menu.clear()
        
        recent_files = self.recent_files_manager.get_files()
        
        if not recent_files:
            no_files_action = QAction("(无最近文件)", self)
            no_files_action.setEnabled(False)
            self.recent_menu.addAction(no_files_action)
        else:
            for i, filepath in enumerate(recent_files):
                filename = Path(filepath).name
                action = QAction(f"{i + 1}. {filename}", self)
                action.setToolTip(filepath)
                action.setData(filepath)
                action.triggered.connect(lambda checked, p=filepath: self.openRecentFile(p))
                self.recent_menu.addAction(action)
            
            self.recent_menu.addSeparator()
            clear_action = QAction("清空最近文件", self)
            clear_action.triggered.connect(self.clearRecentFiles)
            self.recent_menu.addAction(clear_action)

    def openRecentFile(self, filepath: str) -> None:
        """打开最近文件"""
        if not Path(filepath).exists():
            QMessageBox.warning(self, "警告", f"文件不存在:\n{filepath}")
            self.updateRecentFilesMenu()
            return
        
        ext = Path(filepath).suffix.lower()
        yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}
        
        if ext in yuv_extensions:
            self.loadYUV(filepath)
        else:
            self.loadStandardImage(filepath)

    def clearRecentFiles(self) -> None:
        """清空最近文件"""
        self.recent_files_manager.clear()
        self.updateRecentFilesMenu()

    def createSidebar(self) -> QFrame:
        """创建左侧边栏"""
        # 初始化YUV相关变量
        self.yuv_format = QComboBox()
        self.yuv_format.addItems(["YUV420p", "YUV422p", "YUV444p", "NV12", "NV21", "YUYV", "UYVY"])
        self.yuv_format.setCurrentText("YUV420p")
        
        self.yuv_width = QSpinBox()
        self.yuv_width.setRange(1, 16384)
        self.yuv_width.setValue(1920)
        
        self.yuv_height = QSpinBox()
        self.yuv_height.setRange(1, 16384)
        self.yuv_height.setValue(1080)

        # 创建外层容器
        sidebar_container = QFrame()
        sidebar_container.setObjectName("sidebar")
        sidebar_container.setFixedWidth(340)
        sidebar_container.setMinimumHeight(400)
        sidebar_container.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

        container_layout = QVBoxLayout(sidebar_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.NoFrame)

        scroll.setStyleSheet("""
            QScrollArea { background-color: #181825; border: none; }
            QScrollBar:vertical { background-color: #181825; width: 10px; border-radius: 5px; }
            QScrollBar::handle:vertical { background-color: #45475a; border-radius: 5px; min-height: 30px; }
            QScrollBar::handle:vertical:hover { background-color: #585b70; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)

        content_widget = QWidget()
        content_widget.setObjectName("sidebarContent")
        content_widget.setStyleSheet("background-color: #181825;")

        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignTop)

        # 标题
        title_label = QLabel("Image Viewer Pro")
        title_label.setObjectName("title")
        title_label.setFixedHeight(30)
        layout.addWidget(title_label)

        # 文件操作组
        file_group = QGroupBox("文件操作")
        file_group.setFixedHeight(80)
        file_layout = QVBoxLayout(file_group)
        file_layout.setContentsMargins(10, 15, 10, 10)
        file_layout.setSpacing(8)

        open_btn = QPushButton("打开图像文件")
        open_btn.setObjectName("primaryButton")
        open_btn.clicked.connect(self.openImage)
        open_btn.setFixedHeight(32)
        file_layout.addWidget(open_btn)

        layout.addWidget(file_group)

        # 图像信息组
        info_group = QGroupBox("图像信息")
        info_group.setFixedHeight(180)
        info_layout = QVBoxLayout(info_group)
        info_layout.setContentsMargins(10, 15, 10, 10)
        info_layout.setSpacing(6)

        info_items = [
            ("文件名:", "filename"),
            ("格式:", "format"),
            ("尺寸:", "size"),
            ("颜色模式:", "mode"),
            ("文件大小:", "filesize"),
        ]

        self.info_labels: dict[str, QLabel] = {}
        for label_text, key in info_items:
            row = QHBoxLayout()
            row.setSpacing(5)
            label = QLabel(label_text)
            label.setFixedSize(65, 20)
            row.addWidget(label)
            value_label = QLabel("-")
            value_label.setObjectName("infoLabel")
            if key == "filename":
                value_label.setWordWrap(False)
                value_label.setMaximumWidth(220)
            else:
                value_label.setWordWrap(True)
            self.info_labels[key] = value_label
            row.addWidget(value_label, stretch=1)
            info_layout.addLayout(row)

        layout.addWidget(info_group)

        # 格式转换组
        convert_group = QGroupBox("格式转换")
        convert_group.setFixedHeight(260)
        convert_layout = QVBoxLayout(convert_group)
        convert_layout.setContentsMargins(10, 15, 10, 10)
        convert_layout.setSpacing(10)

        # 源格式
        source_row = QHBoxLayout()
        source_row.setSpacing(8)
        source_label = QLabel("源格式:")
        source_label.setFixedSize(60, 28)
        source_row.addWidget(source_label)
        self.source_format = QComboBox()
        self.source_format.addItems(ImageFormatConverter.get_all_formats())
        self.source_format.setCurrentText("PNG")
        self.source_format.setFixedHeight(28)
        self.source_format.setEnabled(False)
        source_row.addWidget(self.source_format, stretch=1)
        convert_layout.addLayout(source_row)

        # 目标格式
        target_row = QHBoxLayout()
        target_row.setSpacing(8)
        target_label = QLabel("目标格式:")
        target_label.setFixedSize(60, 28)
        target_row.addWidget(target_label)
        self.target_format = QComboBox()
        self.target_format.addItems(ImageFormatConverter.get_all_formats())
        self.target_format.setCurrentText("JPEG")
        self.target_format.setFixedHeight(28)
        target_row.addWidget(self.target_format, stretch=1)
        convert_layout.addLayout(target_row)

        # YUV尺寸设置
        yuv_size_row = QHBoxLayout()
        yuv_size_row.setSpacing(8)

        yuv_width_label = QLabel("宽度:")
        yuv_width_label.setFixedSize(40, 28)
        yuv_size_row.addWidget(yuv_width_label)
        self.conv_yuv_width = QSpinBox()
        self.conv_yuv_width.setRange(1, 16384)
        self.conv_yuv_width.setValue(1920)
        self.conv_yuv_width.setFixedHeight(28)
        yuv_size_row.addWidget(self.conv_yuv_width, stretch=1)

        yuv_height_label = QLabel("高度:")
        yuv_height_label.setFixedSize(40, 28)
        yuv_size_row.addWidget(yuv_height_label)
        self.conv_yuv_height = QSpinBox()
        self.conv_yuv_height.setRange(1, 16384)
        self.conv_yuv_height.setValue(1080)
        self.conv_yuv_height.setFixedHeight(28)
        yuv_size_row.addWidget(self.conv_yuv_height, stretch=1)
        convert_layout.addLayout(yuv_size_row)

        # 转换按钮
        convert_btn = QPushButton("转换当前图像")
        convert_btn.setObjectName("primaryButton")
        convert_btn.clicked.connect(self.convertCurrentImage)
        convert_btn.setFixedHeight(32)
        convert_layout.addWidget(convert_btn)

        batch_btn = QPushButton("批量转换文件...")
        batch_btn.clicked.connect(self.batchConvert)
        batch_btn.setFixedHeight(28)
        convert_layout.addWidget(batch_btn)

        layout.addWidget(convert_group)

        # 缩放控制组
        zoom_group = QGroupBox("缩放控制")
        zoom_group.setFixedHeight(110)
        zoom_layout = QGridLayout(zoom_group)
        zoom_layout.setContentsMargins(10, 15, 10, 10)
        zoom_layout.setSpacing(8)

        zoom_in_btn = QPushButton("放大 (+)")
        zoom_in_btn.clicked.connect(self.zoomIn)
        zoom_in_btn.setFixedHeight(32)
        zoom_layout.addWidget(zoom_in_btn, 0, 0)

        zoom_out_btn = QPushButton("缩小 (-)")
        zoom_out_btn.clicked.connect(self.zoomOut)
        zoom_out_btn.setFixedHeight(32)
        zoom_layout.addWidget(zoom_out_btn, 0, 1)

        fit_btn = QPushButton("适应窗口")
        fit_btn.clicked.connect(self.fitToWindow)
        fit_btn.setFixedHeight(32)
        zoom_layout.addWidget(fit_btn, 1, 0)

        reset_btn = QPushButton("原始尺寸")
        reset_btn.clicked.connect(self.resetZoom)
        reset_btn.setFixedHeight(32)
        zoom_layout.addWidget(reset_btn, 1, 1)

        layout.addWidget(zoom_group)

        # 快捷键提示
        shortcuts_label = QLabel(
            "快捷键:\n"
            "  Ctrl+O - 打开文件\n"
            "  +/-    - 缩放\n"
            "  0      - 原始尺寸\n"
            "  F      - 适应窗口\n"
            "  滚轮   - 缩放"
        )
        shortcuts_label.setObjectName("infoLabel")
        shortcuts_label.setStyleSheet(
            "padding: 10px; background-color: #313244; border-radius: 6px;"
        )
        shortcuts_label.setFixedHeight(110)
        layout.addWidget(shortcuts_label)

        layout.addStretch(1)

        scroll.setWidget(content_widget)
        container_layout.addWidget(scroll)

        return sidebar_container

    def createCenterArea(self) -> QFrame:
        """创建中央图像显示区域"""
        center_widget = QFrame()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(10, 10, 10, 10)

        self.graphics_view = ImageGraphicsView(main_window=self, parent=self)
        center_layout.addWidget(self.graphics_view)

        # 底部信息栏
        bottom_bar = QFrame()
        bottom_bar.setObjectName("infoPanel")
        bottom_bar.setMaximumHeight(40)
        bottom_layout = QHBoxLayout(bottom_bar)
        bottom_layout.setContentsMargins(15, 5, 15, 5)

        self.zoom_label = QLabel("缩放: 100%")
        self.zoom_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.zoom_label)

        bottom_layout.addStretch()

        self.pos_label = QLabel("位置: -")
        self.pos_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.pos_label)

        self.rgb_label = QLabel("RGB: -")
        self.rgb_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.rgb_label)

        self.yuv_label = QLabel("YUV: -")
        self.yuv_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.yuv_label)

        center_layout.addWidget(bottom_bar)

        return center_widget

    def createToolbar(self) -> None:
        """创建工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        open_action = QAction("打开", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.openImage)
        toolbar.addAction(open_action)

        toolbar.addSeparator()

        zoom_in_action = QAction("放大", self)
        zoom_in_action.setShortcut("+")
        zoom_in_action.triggered.connect(self.zoomIn)
        toolbar.addAction(zoom_in_action)

        zoom_out_action = QAction("缩小", self)
        zoom_out_action.setShortcut("-")
        zoom_out_action.triggered.connect(self.zoomOut)
        toolbar.addAction(zoom_out_action)

        fit_action = QAction("适应窗口", self)
        fit_action.setShortcut("F")
        fit_action.triggered.connect(self.fitToWindow)
        toolbar.addAction(fit_action)

        reset_action = QAction("原始尺寸", self)
        reset_action.setShortcut("0")
        reset_action.triggered.connect(self.resetZoom)
        toolbar.addAction(reset_action)

    def createStatusBar(self) -> None:
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪 - 拖放图像文件到窗口或点击打开")

    def openImage(self) -> None:
        """打开图像文件"""
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "选择图像",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp *.yuv *.raw *.nv12 *.nv21 *.yuyv *.uyvy);;"
            "PNG文件 (*.png);;JPEG文件 (*.jpg *.jpeg);;BMP文件 (*.bmp);;所有文件 (*.*)",
        )

        if filepath:
            ext = Path(filepath).suffix.lower()
            yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}
            if ext in yuv_extensions:
                self.loadYUV(filepath)
            else:
                self.loadStandardImage(filepath)

    def loadStandardImage(self, filepath: str) -> None:
        """加载标准格式图像"""
        try:
            self.image_path = filepath
            self.current_image = Image.open(filepath)

            if self.current_image.mode not in ["RGB", "RGBA"]:
                self.current_image = self.current_image.convert("RGB")

            img_buffer = io.BytesIO()
            self.current_image.save(img_buffer, format="PNG")
            img_data = img_buffer.getvalue()

            pixmap = QPixmap()
            pixmap.loadFromData(img_data)

            if pixmap.isNull():
                raise ValueError("无法创建图像")

            self.graphics_view.setPhoto(pixmap)
            self.updateInfo(filepath, self.current_image)
            self.status_bar.showMessage(f"已加载: {filepath}")
            self.updateZoomLabel(1.0)
            
            # 添加到最近文件
            self.recent_files_manager.add_file(filepath)
            self.updateRecentFilesMenu()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法加载图像:\n{str(e)}")

    def loadYUV(self, filepath: str | None = None) -> None:
        """加载YUV文件"""
        if filepath is None:
            filepath, _ = QFileDialog.getOpenFileName(
                self, "选择YUV文件", "", 
                "YUV文件 (*.yuv *.raw *.nv12 *.nv21 *.yuyv *.uyvy);;所有文件 (*.*)"
            )

        if not filepath:
            return

        ext = Path(filepath).suffix.lower()
        format_map = {
            ".nv12": "NV12", ".nv21": "NV21",
            ".yuyv": "YUYV", ".uyvy": "UYVY",
            ".yuv": "YUV420p", ".raw": "YUV420p",
        }
        detected_format = format_map.get(ext, "YUV420p")
        self.yuv_format.setCurrentText(detected_format)

        filename = Path(filepath).stem
        resolution = self._extract_resolution_from_filename(filename)
        
        if resolution is None:
            QMessageBox.critical(
                self, "错误",
                f"无法从文件名中识别分辨率信息。\n\n"
                f"请确保文件名包含分辨率信息，格式如：\n"
                f"  xxx_4342x3280.nv12\n  xxx_1920x1080.yuv\n\n"
                f"当前文件名: {filename}"
            )
            return
        
        width, height = resolution
        self.yuv_width.setValue(width)
        self.yuv_height.setValue(height)

        try:
            format_type = self.yuv_format.currentText()
            width = self.yuv_width.value()
            height = self.yuv_height.value()

            self.current_image = YUVReader.read(filepath, format_type, width, height)
            self.image_path = filepath

            img_buffer = io.BytesIO()
            self.current_image.save(img_buffer, format="PNG")
            img_data = img_buffer.getvalue()

            pixmap = QPixmap()
            pixmap.loadFromData(img_data)

            self.graphics_view.setPhoto(pixmap)
            self.updateInfo(filepath, self.current_image, f"YUV ({format_type})")
            self.status_bar.showMessage(f"已加载YUV: {filepath} [{format_type} {width}x{height}]")
            self.updateZoomLabel(1.0)
            
            # 添加到最近文件
            self.recent_files_manager.add_file(filepath)
            self.updateRecentFilesMenu()

        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法加载YUV文件:\n{str(e)}")

    def _truncate_filename(self, filename: str, max_width: int = 200) -> str:
        """截断长文件名"""
        font = QApplication.font()
        metrics = QFontMetrics(font)
        if metrics.horizontalAdvance(filename) <= max_width:
            return filename
        return metrics.elidedText(filename, Qt.TextElideMode.ElideMiddle, max_width)

    def updateInfo(self, filepath: str, image: Image.Image, format_name: str | None = None) -> None:
        """更新图像信息"""
        filename = Path(filepath).name
        file_format = format_name or (image.format if hasattr(image, "format") and image.format else "未知")

        size = f"{image.width} × {image.height}"
        mode = image.mode if hasattr(image, "mode") else "RGB"

        display_filename = self._truncate_filename(filename)
        self.info_labels["filename"].setText(display_filename)
        self.info_labels["filename"].setToolTip(filename)
        self.info_labels["format"].setText(str(file_format))
        self.info_labels["size"].setText(size)
        self.info_labels["mode"].setText(mode)
        self.info_labels["filesize"].setText(self._format_file_size(filepath))

        self.autoDetectSourceFormat(filepath, file_format, image.width, image.height)
        self.conv_yuv_width.setValue(image.width)
        self.conv_yuv_height.setValue(image.height)

    def _extract_resolution_from_filename(self, filename: str) -> tuple[int, int] | None:
        """从文件名中提取分辨率"""
        pattern = r'(\d+)[xX](\d+)'
        matches = re.findall(pattern, filename)
        if matches:
            width_str, height_str = matches[-1]
            width, height = int(width_str), int(height_str)
            if 0 < width < 100000 and 0 < height < 100000:
                return (width, height)
        return None

    def _format_file_size(self, filepath: str) -> str:
        """格式化文件大小"""
        try:
            file_size = Path(filepath).stat().st_size
            if file_size < 1024:
                return f"{file_size} B"
            elif file_size < 1024**2:
                return f"{file_size / 1024:.2f} KB"
            elif file_size < 1024**3:
                return f"{file_size / (1024**2):.2f} MB"
            else:
                return f"{file_size / (1024**3):.2f} GB"
        except Exception:
            return "未知"

    def autoDetectSourceFormat(self, filepath: str, file_format: str, width: int, height: int) -> None:
        """自动识别源格式"""
        ext = Path(filepath).suffix.lower()

        rgb_format_map = {
            ".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG",
            ".bmp": "BMP", ".tiff": "TIFF", ".tif": "TIFF",
            ".webp": "WEBP", ".gif": "PNG",
        }

        yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}

        if ext in yuv_extensions:
            source_format = self.yuv_format.currentText()
        else:
            source_format = rgb_format_map.get(ext, "PNG")

        self.source_format.setCurrentText(source_format)

        if source_format in ImageFormatConverter.YUV_FORMATS:
            self.conv_yuv_width.setValue(width)
            self.conv_yuv_height.setValue(height)

    def zoomIn(self) -> None:
        """放大"""
        if self.graphics_view.hasPhoto():
            self.graphics_view.scale(1.25, 1.25)
            self.current_zoom *= 1.25
            self.updateZoomLabel(self.current_zoom)

    def zoomOut(self) -> None:
        """缩小"""
        if self.graphics_view.hasPhoto():
            self.graphics_view.scale(0.8, 0.8)
            self.current_zoom *= 0.8
            self.updateZoomLabel(self.current_zoom)

    def resetZoom(self) -> None:
        """重置缩放"""
        self.graphics_view.resetZoom()
        self.current_zoom = 1.0

    def fitToWindow(self) -> None:
        """适应窗口"""
        self.graphics_view.fitInView()
        self.current_zoom = 1.0
        self.updateZoomLabel(1.0)

    def updateZoomLabel(self, zoom: float) -> None:
        """更新缩放标签"""
        self.zoom_label.setText(f"缩放: {int(zoom * 100)}%")
        self.current_zoom = zoom

    def updatePositionLabel(self, x: int | None, y: int | None) -> None:
        """更新鼠标位置标签"""
        if x is None or y is None:
            self.pos_label.setText("位置: -")
            self.rgb_label.setText("RGB: -")
            self.yuv_label.setText("YUV: -")
        else:
            self.pos_label.setText(f"位置: ({x}, {y})")
            
            if self.current_image is not None:
                try:
                    if 0 <= x < self.current_image.width and 0 <= y < self.current_image.height:
                        pixel = self.current_image.getpixel((x, y))
                        if isinstance(pixel, tuple) and len(pixel) >= 3:
                            r, g, b = pixel[:3]
                        else:
                            r = g = b = pixel
                        self.rgb_label.setText(f"RGB: ({r}, {g}, {b})")
                        
                        y_val = int(0.299 * r + 0.587 * g + 0.114 * b)
                        u_val = int(-0.168736 * r - 0.331264 * g + 0.5 * b + 128)
                        v_val = int(0.5 * r - 0.418688 * g - 0.081312 * b + 128)
                        self.yuv_label.setText(f"YUV: ({y_val}, {u_val}, {v_val})")
                    else:
                        self.rgb_label.setText("RGB: -")
                        self.yuv_label.setText("YUV: -")
                except Exception:
                    self.rgb_label.setText("RGB: -")
                    self.yuv_label.setText("YUV: -")
            else:
                self.rgb_label.setText("RGB: -")
                self.yuv_label.setText("YUV: -")

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        """拖放进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent) -> None:
        """拖放放下事件"""
        urls = event.mimeData().urls()
        if not urls:
            return

        filepath = urls[0].toLocalFile()

        if not Path(filepath).exists():
            QMessageBox.warning(self, "警告", f"文件不存在:\n{filepath}")
            return

        ext = Path(filepath).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            QMessageBox.warning(
                self, "不支持的文件格式",
                f"不支持的文件格式: {ext}\n\n支持的格式: " + ", ".join(sorted(self.SUPPORTED_EXTENSIONS)),
            )
            return

        yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}
        if ext in yuv_extensions:
            self.loadYUV(filepath)
        else:
            self.loadStandardImage(filepath)

    def convertCurrentImage(self) -> None:
        """转换当前图像"""
        if self.current_image is None:
            QMessageBox.warning(self, "警告", "请先打开一个图像文件")
            return

        source_fmt = self.source_format.currentText()
        target_fmt = self.target_format.currentText()
        img_width = self.current_image.width
        img_height = self.current_image.height
        target_width = self.conv_yuv_width.value()
        target_height = self.conv_yuv_height.value()

        if source_fmt == target_fmt and target_width == img_width and target_height == img_height:
            QMessageBox.information(self, "提示", "源格式和目标格式相同，且尺寸一致，无需转换")
            return

        default_name = Path(self.image_path or "converted").stem + f"_{target_width}x{target_height}_converted"
        if target_fmt in ImageFormatConverter.YUV_FORMATS:
            default_name += "." + target_fmt.lower()
        else:
            default_name += ImageFormatConverter.RGB_FORMATS.get(target_fmt, {}).get("ext", ".png")

        output_path, _ = QFileDialog.getSaveFileName(
            self, "保存转换后的文件", default_name,
            f"图像文件 (*{default_name[default_name.rfind('.'):]})",
        )

        if not output_path:
            return

        try:
            source_width = target_width if source_fmt in ImageFormatConverter.YUV_FORMATS else None
            source_height = target_height if source_fmt in ImageFormatConverter.YUV_FORMATS else None

            if target_width != img_width or target_height != img_height:
                reply = QMessageBox.question(
                    self, "确认缩放",
                    f"目标尺寸 ({target_width}x{target_height}) 与原始尺寸 ({img_width}x{img_height}) 不同。\n\n"
                    f"是否将图像缩放至 {target_width}x{target_height} 后再转换？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reply == QMessageBox.StandardButton.No:
                    return

            ImageFormatConverter.convert(
                self.image_path, output_path,
                source_format=source_fmt, target_format=target_fmt,
                width=source_width, height=source_height,
                target_width=target_width, target_height=target_height,
            )

            QMessageBox.information(self, "转换成功", f"图像已成功转换并保存到:\n{output_path}")
            self.status_bar.showMessage(f"已转换: {output_path}")

        except Exception as e:
            QMessageBox.critical(self, "转换失败", f"转换过程中出现错误:\n{str(e)}")

    def batchConvert(self) -> None:
        """批量转换"""
        filepaths, _ = QFileDialog.getOpenFileNames(
            self, "选择要转换的文件", "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff *.webp *.yuv *.raw);;所有文件 (*.*)",
        )

        if not filepaths:
            return

        output_dir = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if not output_dir:
            return

        source_fmt = self.source_format.currentText()
        target_fmt = self.target_format.currentText()
        target_width = self.conv_yuv_width.value()
        target_height = self.conv_yuv_height.value()

        success_count = 0
        fail_count = 0
        failed_files = []

        for filepath in filepaths:
            input_path = Path(filepath)
            try:
                if target_fmt in ImageFormatConverter.YUV_FORMATS:
                    output_name = input_path.stem + "." + target_fmt.lower()
                else:
                    ext = ImageFormatConverter.RGB_FORMATS.get(target_fmt, {}).get("ext", ".png")
                    output_name = input_path.stem + ext

                output_path = Path(output_dir) / output_name
                source_width = target_width if source_fmt in ImageFormatConverter.YUV_FORMATS else None
                source_height = target_height if source_fmt in ImageFormatConverter.YUV_FORMATS else None

                ImageFormatConverter.convert(
                    str(input_path), str(output_path),
                    source_format=source_fmt, target_format=target_fmt,
                    width=source_width, height=source_height,
                    target_width=target_width, target_height=target_height,
                )
                success_count += 1

            except Exception as e:
                fail_count += 1
                failed_files.append(f"{input_path.name}: {str(e)}")

        msg = f"批量转换完成!\n\n成功: {success_count} 个文件\n失败: {fail_count} 个文件"
        if failed_files:
            msg += "\n\n失败的文件:\n" + "\n".join(failed_files[:5])
            if len(failed_files) > 5:
                msg += f"\n... 还有 {len(failed_files) - 5} 个文件"

        QMessageBox.information(self, "转换完成", msg)
        self.status_bar.showMessage(f"批量转换完成: {success_count} 成功, {fail_count} 失败")

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """键盘事件"""
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)
