"""
Image Viewer Pro - 现代化图像显示软件
使用PySide6构建，支持RGB和YUV格式
"""

# pyright: ignore[reportUnknownMemberType, reportUnknownVariableType, reportGeneralTypeIssues]
# ruff: noqa: E501

import sys
import os
from pathlib import Path

from PySide6.QtWidgets import (  # type: ignore[reportMissingImportSource]
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QComboBox,
    QLineEdit,
    QFrame,
    QFileDialog,
    QGraphicsView,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QStatusBar,
    QToolBar,
    QSplitter,
    QGroupBox,
    QGridLayout,
    QSpinBox,
    QDoubleSpinBox,
    QStyleFactory,
    QMessageBox,
    QScrollArea,
    QSizePolicy,
)
from PySide6.QtCore import Qt, QSize, QPointF, QRectF, QMimeData
from PySide6.QtGui import (
    QPixmap,
    QImage,
    QDragEnterEvent,
    QDropEvent,
    QKeyEvent,
    QWheelEvent,
    QMouseEvent,
    QPainter,
    QColor,
    QFont,
    QFontDatabase,
    QIcon,
    QAction,
)
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PIL import Image
import numpy as np


# Modern Dark Theme Stylesheet
DARK_THEME = """
QMainWindow {
    background-color: #1e1e2e;
}

QWidget {
    background-color: #1e1e2e;
    color: #ffffff;
    font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
    font-size: 13px;
}

/* Sidebar */
QFrame#sidebar {
    background-color: #181825;
    border-right: 1px solid #313244;
}

/* Group Boxes */
QGroupBox {
    background-color: #1e1e2e;
    border: 1px solid #313244;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 10px;
    font-weight: bold;
    color: #89b4fa;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px;
}

/* Buttons */
QPushButton {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 8px 16px;
    color: #ffffff;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #45475a;
    border-color: #585b70;
}

QPushButton:pressed {
    background-color: #585b70;
}

QPushButton#primaryButton {
    background-color: #1e66f5;
    border: 1px solid #1e66f5;
    color: #ffffff;
    font-weight: bold;
}

QPushButton#primaryButton:hover {
    background-color: #7287fd;
    border: 1px solid #7287fd;
    color: #ffffff;
}

/* Line Edits */
QLineEdit, QSpinBox, QDoubleSpinBox {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 10px;
    color: #ffffff;
    selection-background-color: #89b4fa;
}

QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #89b4fa;
}

QSpinBox::up-button, QSpinBox::down-button {
    background-color: #45475a;
    border: none;
    border-radius: 3px;
    margin: 2px;
    width: 16px;
}

QSpinBox::up-button:hover, QSpinBox::down-button:hover {
    background-color: #585b70;
}

QSpinBox::up-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-bottom: 6px solid #ffffff;
}

QSpinBox::down-arrow {
    image: none;
    border-left: 4px solid transparent;
    border-right: 4px solid transparent;
    border-top: 6px solid #ffffff;
}

/* Combo Boxes */
QComboBox {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    padding: 6px 10px;
    min-width: 100px;
    color: #ffffff;
}

QComboBox:hover {
    border-color: #585b70;
}

QComboBox::drop-down {
    border: none;
    padding-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #313244;
    border: 1px solid #45475a;
    border-radius: 6px;
    selection-background-color: #89b4fa;
    color: #ffffff;
}

/* Labels */
QLabel {
    color: #ffffff;
}

QLabel#title {
    font-size: 16px;
    font-weight: bold;
    color: #89b4fa;
}

QLabel#infoLabel {
    color: #e0e0e0;
    font-size: 12px;
}

QLabel#infoValue {
    color: #ffffff;
    font-size: 12px;
}

/* Status Bar */
QStatusBar {
    background-color: #181825;
    border-top: 1px solid #313244;
    color: #e0e0e0;
}

/* Graphics View */
QGraphicsView {
    background-color: #11111b;
    border: 1px solid #313244;
    border-radius: 8px;
}

/* Scroll Bars */
QScrollBar:vertical {
    background-color: #181825;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: #45475a;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #585b70;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: #181825;
    height: 12px;
    border-radius: 6px;
}

QScrollBar::handle:horizontal {
    background-color: #45475a;
    border-radius: 6px;
    min-width: 30px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #585b70;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

/* Toolbar */
QToolBar {
    background-color: #181825;
    border-bottom: 1px solid #313244;
    spacing: 10px;
    padding: 5px;
}

QToolButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 6px;
}

QToolButton:hover {
    background-color: #313244;
    border-color: #45475a;
}

QToolButton:pressed {
    background-color: #45475a;
}

/* Splitter */
QSplitter::handle {
    background-color: #313244;
}

QSplitter::handle:horizontal {
    width: 2px;
}

QSplitter::handle:hover {
    background-color: #89b4fa;
}

/* Info Panel */
QFrame#infoPanel {
    background-color: #181825;
    border-top: 1px solid #313244;
    padding: 10px;
}
"""


class YUVReader:
    """YUV图像读取器"""

    # RGB到YUV转换系数 (BT.601标准)
    RGB_TO_YUV_MATRIX = {
        "y": {"r": 0.299, "g": 0.587, "b": 0.114},
        "u": {"r": -0.168736, "g": -0.331264, "b": 0.5},
        "v": {"r": 0.5, "g": -0.418688, "b": -0.081312},
    }

    # YUV到RGB转换系数 (BT.601标准)
    YUV_TO_RGB_MATRIX = {
        "r": {"y": 1.0, "u": 0.0, "v": 1.402},
        "g": {"y": 1.0, "u": -0.344136, "v": -0.714136},
        "b": {"y": 1.0, "u": 1.772, "v": 0.0},
    }

    @staticmethod
    def yuv_to_rgb(y, u, v, subsample="420"):
        """将YUV转换为RGB"""
        y_h, y_w = y.shape

        if subsample == "420":
            # 4:2:0 下采样: UV尺寸是Y的一半
            u = np.repeat(np.repeat(u, 2, axis=0), 2, axis=1)
            v = np.repeat(np.repeat(v, 2, axis=0), 2, axis=1)
            # 裁剪到Y的尺寸（处理奇数尺寸）
            u = u[:y_h, :y_w]
            v = v[:y_h, :y_w]
        elif subsample == "422":
            # 4:2:2 下采样: UV宽度是Y的一半
            u = np.repeat(u, 2, axis=1)
            v = np.repeat(v, 2, axis=1)
            # 裁剪到Y的尺寸
            u = u[:y_h, :y_w]
            v = v[:y_h, :y_w]
        else:
            # 4:4:4 或其他格式: 确保UV与Y尺寸一致
            u = u[:y_h, :y_w]
            v = v[:y_h, :y_w]

        # 转换为float避免uint8溢出问题
        y = y.astype(np.float64)
        u = u.astype(np.float64)
        v = v.astype(np.float64)

        # 使用常量矩阵进行YUV到RGB转换
        m = YUVReader.YUV_TO_RGB_MATRIX
        r = y + m["r"]["v"] * (v - 128)
        g = y + m["g"]["u"] * (u - 128) + m["g"]["v"] * (v - 128)
        b = y + m["b"]["u"] * (u - 128)

        r = np.clip(r, 0, 255).astype(np.uint8)
        g = np.clip(g, 0, 255).astype(np.uint8)
        b = np.clip(b, 0, 255).astype(np.uint8)

        return np.stack([r, g, b], axis=2)

    @classmethod
    def read_yuv420p(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        frame_size = width * height
        uv_size = frame_size // 4

        y = np.frombuffer(data[:frame_size], dtype=np.uint8).reshape((height, width))
        u = np.frombuffer(
            data[frame_size : frame_size + uv_size], dtype=np.uint8
        ).reshape((height // 2, width // 2))
        v = np.frombuffer(
            data[frame_size + uv_size : frame_size + 2 * uv_size], dtype=np.uint8
        ).reshape((height // 2, width // 2))

        return cls.yuv_to_rgb(y, u, v, "420")

    @classmethod
    def read_yuv422p(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        frame_size = width * height
        uv_size = frame_size // 2

        y = np.frombuffer(data[:frame_size], dtype=np.uint8).reshape((height, width))
        u = np.frombuffer(
            data[frame_size : frame_size + uv_size], dtype=np.uint8
        ).reshape((height, width // 2))
        v = np.frombuffer(
            data[frame_size + uv_size : frame_size + uv_size * 2], dtype=np.uint8
        ).reshape((height, width // 2))

        return cls.yuv_to_rgb(y, u, v, "422")

    @classmethod
    def read_yuv444p(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        frame_size = width * height

        y = np.frombuffer(data[:frame_size], dtype=np.uint8).reshape((height, width))
        u = np.frombuffer(data[frame_size : 2 * frame_size], dtype=np.uint8).reshape(
            (height, width)
        )
        v = np.frombuffer(
            data[2 * frame_size : 3 * frame_size], dtype=np.uint8
        ).reshape((height, width))

        return cls.yuv_to_rgb(y, u, v, "444")

    @classmethod
    def read_nv12(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        frame_size = width * height
        uv_size = frame_size // 2

        y = np.frombuffer(data[:frame_size], dtype=np.uint8).reshape((height, width))
        uv = np.frombuffer(
            data[frame_size : frame_size + uv_size], dtype=np.uint8
        ).reshape((height // 2, width // 2, 2))

        # NV12: U在偶数位置，V在奇数位置 (UVUV...)
        u = uv[:, :, 0]
        v = uv[:, :, 1]

        return cls.yuv_to_rgb(y, u, v, "420")

    @classmethod
    def read_nv21(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        frame_size = width * height
        uv_size = frame_size // 2

        y = np.frombuffer(data[:frame_size], dtype=np.uint8).reshape((height, width))
        vu = np.frombuffer(
            data[frame_size : frame_size + uv_size], dtype=np.uint8
        ).reshape((height // 2, width // 2, 2))

        # NV21: V在偶数位置，U在奇数位置 (VUVU...)
        v = vu[:, :, 0]
        u = vu[:, :, 1]

        return cls.yuv_to_rgb(y, u, v, "420")

    @classmethod
    def read_yuyv(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        yuyv = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 2))

        y = yuyv[:, :, 0]
        u = yuyv[:, 0::2, 1].reshape((height, width // 2))
        v = yuyv[:, 1::2, 1].reshape((height, width // 2))

        u = np.repeat(u, 2, axis=1)
        v = np.repeat(v, 2, axis=1)

        return cls.yuv_to_rgb(y, u, v, "444")

    @classmethod
    def read_uyvy(cls, filepath, width, height):
        with open(filepath, "rb") as f:
            data = f.read()

        uyvy = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 2))

        y = uyvy[:, :, 1]
        u = uyvy[:, 0::2, 0].reshape((height, width // 2))
        v = uyvy[:, 1::2, 0].reshape((height, width // 2))

        u = np.repeat(u, 2, axis=1)
        v = np.repeat(v, 2, axis=1)

        return cls.yuv_to_rgb(y, u, v, "444")

    # 支持的YUV格式映射（统一大小写）
    FORMAT_MAP = {
        "yuv420p": "yuv420p",
        "yuv422p": "yuv422p",
        "yuv444p": "yuv444p",
        "nv12": "nv12",
        "nv21": "nv21",
        "yuyv": "yuyv",
        "uyvy": "uyvy",
        # 大写格式支持
        "YUV420P": "yuv420p",
        "YUV422P": "yuv422p",
        "YUV444P": "yuv444p",
        "NV12": "nv12",
        "NV21": "nv21",
        "YUYV": "yuyv",
        "UYVY": "uyvy",
    }

    @classmethod
    def read(cls, filepath, format_type, width, height):
        # 标准化格式名称
        normalized_format = cls.FORMAT_MAP.get(format_type)
        if not normalized_format:
            raise ValueError(f"不支持的YUV格式: {format_type}")

        readers = {
            "yuv420p": cls.read_yuv420p,
            "yuv422p": cls.read_yuv422p,
            "yuv444p": cls.read_yuv444p,
            "nv12": cls.read_nv12,
            "nv21": cls.read_nv21,
            "yuyv": cls.read_yuyv,
            "uyvy": cls.read_uyvy,
        }

        rgb_data = readers[normalized_format](filepath, width, height)
        return Image.fromarray(rgb_data)


class ImageFormatConverter:
    """图像格式转换器 - 支持任意格式之间的相互转换"""

    # 支持的RGB格式
    RGB_FORMATS = {
        "PNG": {"ext": ".png", "save_params": {}},
        "JPEG": {"ext": ".jpg", "save_params": {"quality": 95}},
        "BMP": {"ext": ".bmp", "save_params": {}},
        "TIFF": {"ext": ".tiff", "save_params": {}},
        "WEBP": {"ext": ".webp", "save_params": {"quality": 95}},
    }

    # 支持的YUV格式
    YUV_FORMATS = ["YUV420p", "YUV422p", "YUV444p", "NV12", "NV21", "YUYV", "UYVY"]

    @classmethod
    def get_all_formats(cls):
        """获取所有支持的格式列表"""
        formats = list(cls.RGB_FORMATS.keys()) + cls.YUV_FORMATS
        return formats

    @classmethod
    def convert(
        cls,
        input_path,
        output_path,
        source_format=None,
        target_format=None,
        width=None,
        height=None,
        target_width=None,
        target_height=None,
        **kwargs,
    ):
        """
        转换图像格式

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            source_format: 源格式（可选，自动检测）
            target_format: 目标格式
            width: 宽度（YUV源格式需要）
            height: 高度（YUV源格式需要）
            target_width: 目标宽度（可选，用于缩放）
            target_height: 目标高度（可选，用于缩放）
        """
        # 自动检测源格式
        if source_format is None:
            source_format = cls.detect_format(input_path)

        source_format = (
            source_format.upper()
            if source_format and source_format not in cls.YUV_FORMATS
            else source_format
        )

        # 加载图像
        if source_format in cls.YUV_FORMATS:
            if width is None or height is None:
                raise ValueError(f"转换YUV格式需要提供宽度和高度")
            img = YUVReader.read(input_path, source_format, width, height)
        else:
            img = Image.open(input_path)

        # 如果指定了目标尺寸且与当前尺寸不同，则进行缩放
        if target_width is not None and target_height is not None:
            if target_width != img.width or target_height != img.height:
                img = img.resize((target_width, target_height), Image.Resampling.LANCZOS)

        # 转换为目标格式
        target_format = (
            target_format.upper()
            if target_format and target_format not in cls.YUV_FORMATS
            else target_format
        )

        if target_format in cls.YUV_FORMATS:
            # 转换为YUV格式
            cls._save_as_yuv(img, output_path, target_format)
        else:
            # 转换为RGB格式
            cls._save_as_rgb(img, output_path, target_format)

        return True

    @classmethod
    def detect_format(cls, filepath):
        """自动检测图像格式"""
        ext = Path(filepath).suffix.lower()

        # 检查是否为YUV文件
        if ext in [".yuv", ".raw"]:
            # 默认假设为YUV420p，用户需要指定
            return "YUV420p"

        # 根据扩展名检测RGB格式
        format_map = {
            ".png": "PNG",
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".bmp": "BMP",
            ".tiff": "TIFF",
            ".tif": "TIFF",
            ".webp": "WEBP",
            ".gif": "PNG",  # GIF转换为PNG
        }

        return format_map.get(ext, "PNG")

    @classmethod
    def _save_as_rgb(cls, img, output_path, format_name):
        """保存为RGB格式"""
        # 确保图像是RGB模式
        if img.mode in ["RGBA", "P"]:
            # 如果有透明度，保留；否则转换为RGB
            if img.mode == "RGBA" and format_name in ["JPEG", "BMP"]:
                # JPEG和BMP不支持透明度，创建白色背景
                background = Image.new("RGB", img.size, (255, 255, 255))
                background.paste(img, mask=img.split()[3])
                img = background
            elif img.mode == "P":
                img = img.convert("RGB")
        elif img.mode != "RGB":
            img = img.convert("RGB")

        # 获取格式参数
        format_info = cls.RGB_FORMATS.get(format_name, cls.RGB_FORMATS["PNG"])

        # 保存图像
        save_params = format_info["save_params"].copy()
        if format_name == "PNG" and img.mode == "RGBA":
            save_params["format"] = "PNG"
        else:
            save_params["format"] = format_name

        img.save(output_path, **save_params)

    @classmethod
    def _save_as_yuv(cls, img, output_path, yuv_format):
        """保存为YUV格式"""
        # 转换为RGB numpy数组
        if img.mode != "RGB":
            img = img.convert("RGB")

        rgb_array = np.array(img)
        r = rgb_array[:, :, 0].astype(float)
        g = rgb_array[:, :, 1].astype(float)
        b = rgb_array[:, :, 2].astype(float)

        # 使用YUVReader的常量矩阵进行RGB到YUV转换
        m = YUVReader.RGB_TO_YUV_MATRIX
        y = m["y"]["r"] * r + m["y"]["g"] * g + m["y"]["b"] * b
        u = m["u"]["r"] * r + m["u"]["g"] * g + m["u"]["b"] * b + 128
        v = m["v"]["r"] * r + m["v"]["g"] * g + m["v"]["b"] * b + 128

        # 根据目标格式进行下采样和打包
        height, width = y.shape

        if yuv_format == "YUV420p":
            # 4:2:0 下采样
            u_420 = u[::2, ::2].astype(np.uint8)
            v_420 = v[::2, ::2].astype(np.uint8)
            y_data = y.astype(np.uint8).tobytes()
            u_data = u_420.tobytes()
            v_data = v_420.tobytes()
            with open(output_path, "wb") as f:
                f.write(y_data + u_data + v_data)

        elif yuv_format == "YUV422p":
            # 4:2:2 下采样
            u_422 = u[:, ::2].astype(np.uint8)
            v_422 = v[:, ::2].astype(np.uint8)
            y_data = y.astype(np.uint8).tobytes()
            u_data = u_422.tobytes()
            v_data = v_422.tobytes()
            with open(output_path, "wb") as f:
                f.write(y_data + u_data + v_data)

        elif yuv_format == "YUV444p":
            # 4:4:4 无下采样
            y_data = y.astype(np.uint8).tobytes()
            u_data = u.astype(np.uint8).tobytes()
            v_data = v.astype(np.uint8).tobytes()
            with open(output_path, "wb") as f:
                f.write(y_data + u_data + v_data)

        elif yuv_format == "NV12":
            # NV12格式：Y平面 + UV交错平面
            u_420 = u[::2, ::2].astype(np.uint8)
            v_420 = v[::2, ::2].astype(np.uint8)
            uv = np.stack([u_420, v_420], axis=-1)
            y_data = y.astype(np.uint8).tobytes()
            uv_data = uv.tobytes()
            with open(output_path, "wb") as f:
                f.write(y_data + uv_data)

        elif yuv_format == "NV21":
            # NV21格式：Y平面 + VU交错平面
            u_420 = u[::2, ::2].astype(np.uint8)
            v_420 = v[::2, ::2].astype(np.uint8)
            vu = np.stack([v_420, u_420], axis=-1)
            y_data = y.astype(np.uint8).tobytes()
            vu_data = vu.tobytes()
            with open(output_path, "wb") as f:
                f.write(y_data + vu_data)

        elif yuv_format == "YUYV":
            # YUYV打包格式
            u_ds = u[:, ::2].astype(np.uint8)
            v_ds = v[:, ::2].astype(np.uint8)
            yuyv = np.zeros((height, width, 2), dtype=np.uint8)
            yuyv[:, :, 0] = y.astype(np.uint8)
            yuyv[:, 0::2, 1] = u_ds
            yuyv[:, 1::2, 1] = v_ds
            with open(output_path, "wb") as f:
                f.write(yuyv.tobytes())

        elif yuv_format == "UYVY":
            # UYVY打包格式
            u_ds = u[:, ::2].astype(np.uint8)
            v_ds = v[:, ::2].astype(np.uint8)
            uyvy = np.zeros((height, width, 2), dtype=np.uint8)
            uyvy[:, :, 1] = y.astype(np.uint8)
            uyvy[:, 0::2, 0] = u_ds
            uyvy[:, 1::2, 0] = v_ds
            with open(output_path, "wb") as f:
                f.write(uyvy.tobytes())


class ImageGraphicsView(QGraphicsView):
    """自定义图像显示区域，支持缩放和平移"""

    def __init__(self, main_window=None, parent=None):
        super().__init__(parent)
        self._main_window = main_window
        self._zoom = 0
        self._empty = True
        self._scene = QGraphicsScene(self)
        self._photo = QGraphicsPixmapItem()
        self._scene.addItem(self._photo)
        self.setScene(self._scene)

        # 设置渲染提示
        self.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorUnderMouse)
        self.setDragMode(QGraphicsView.ScrollHandDrag)

        # 设置背景
        self.setBackgroundBrush(QColor("#11111b"))

        # 网格背景
        self._show_grid = True

    def hasPhoto(self):
        return not self._empty

    def fitInView(self):
        rect = QRectF(self._photo.pixmap().rect())
        if not rect.isNull():
            self.setSceneRect(rect)
            if self.hasPhoto():
                unity = self.transform().mapRect(QRectF(0, 0, 1, 1))
                self.scale(1 / unity.width(), 1 / unity.height())
                viewrect = self.viewport().rect()
                scenerect = self.transform().mapRect(rect)
                factor = min(
                    viewrect.width() / scenerect.width(),
                    viewrect.height() / scenerect.height(),
                )
                self.scale(factor, factor)
            self._zoom = 0

    def setPhoto(self, pixmap=None):
        self._zoom = 0
        if pixmap and not pixmap.isNull():
            self._empty = False
            self.setDragMode(QGraphicsView.ScrollHandDrag)
            self._photo.setPixmap(pixmap)
            self.fitInView()
        else:
            self._empty = True
            self.setDragMode(QGraphicsView.NoDrag)
            self._photo.setPixmap(QPixmap())

    def wheelEvent(self, event: QWheelEvent):
        if self.hasPhoto():
            if event.angleDelta().y() > 0:
                factor = 1.25
                self._zoom += 1
            else:
                factor = 0.8
                self._zoom -= 1

            if self._zoom > 0:
                self.scale(factor, factor)
            elif self._zoom == 0:
                self.fitInView()
            else:
                self.scale(factor, factor)

            # 发送缩放信号（计算总缩放比例）
            if self._main_window:
                total_zoom = self._calculate_total_zoom()
                self._main_window.updateZoomLabel(total_zoom)

    def _calculate_total_zoom(self):
        """计算当前总缩放比例"""
        if not self.hasPhoto():
            return 1.0
        # 从变换矩阵获取当前缩放比例
        transform = self.transform()
        return transform.m11()  # 水平缩放比例

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.LeftButton and self.hasPhoto():
            self.setDragMode(QGraphicsView.ScrollHandDrag)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent):
        """追踪鼠标位置并在状态栏显示"""
        if self.hasPhoto() and self._main_window:
            # 将视图坐标转换为场景坐标 (使用position()替代已弃用的pos())
            scene_pos = self.mapToScene(event.position().toPoint())
            # 转换为图像坐标（像素）
            x = int(scene_pos.x())
            y = int(scene_pos.y())
            # 检查是否在图像范围内
            pixmap_rect = self._photo.pixmap().rect()
            if 0 <= x < pixmap_rect.width() and 0 <= y < pixmap_rect.height():
                self._main_window.updatePositionLabel(x, y)
            else:
                self._main_window.updatePositionLabel(None, None)
        super().mouseMoveEvent(event)

    def leaveEvent(self, event):
        """鼠标离开视图时清除位置显示"""
        if self._main_window:
            self._main_window.updatePositionLabel(None, None)
        super().leaveEvent(event)

    def toggleDragMode(self):
        if self.dragMode() == QGraphicsView.ScrollHandDrag:
            self.setDragMode(QGraphicsView.NoDrag)
        else:
            self.setDragMode(QGraphicsView.ScrollHandDrag)

    def resetZoom(self):
        self._zoom = 0
        self.fitInView()
        if self._main_window:
            self._main_window.updateZoomLabel(1.0)


class ModernImageViewer(QMainWindow):
    """现代化图像查看器主窗口"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Image Viewer Pro")
        self.setMinimumSize(1400, 900)

        self.current_image = None
        self.image_path = None
        self.current_zoom = 1.0

        self.setupUI()
        self.setupStyle()

    def setupStyle(self):
        """设置应用程序样式"""
        self.setStyleSheet(DARK_THEME)

    def setupUI(self):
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

        # 设置分割比例（侧边栏默认宽度340，图像区域1060）
        self.splitter.setSizes([340, 1060])

        # 设置 stretch factor：侧边栏不拉伸(0)，图像区域拉伸(1)
        self.splitter.setStretchFactor(0, 0)
        self.splitter.setStretchFactor(1, 1)

        # 创建工具栏
        self.createToolbar()

        # 创建状态栏
        self.createStatusBar()

    def createSidebar(self):
        """创建左侧边栏（带滚动条）"""
        # 初始化YUV相关变量（供loadYUV和autoDetectSourceFormat使用）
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
        # 防止侧边栏被QSplitter拉伸
        sidebar_container.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)

        # 创建主布局
        container_layout = QVBoxLayout(sidebar_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.NoFrame)

        # 设置滚动区域样式
        scroll.setStyleSheet("""
            QScrollArea {
                background-color: #181825;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #181825;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #45475a;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #585b70;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        # 创建内容部件
        content_widget = QWidget()
        content_widget.setObjectName("sidebarContent")
        content_widget.setStyleSheet("background-color: #181825;")

        layout = QVBoxLayout(content_widget)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)
        # 不设置对齐，让layout自然布局

        layout.setAlignment(Qt.AlignTop) 

        # 标题
        title_label = QLabel("🖼️ Image Viewer Pro")
        title_label.setObjectName("title")
        title_label.setFixedHeight(30)
        layout.addWidget(title_label)

        # 文件操作组
        file_group = QGroupBox("📁 文件操作")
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

        # 图像信息组 - 上移到文件操作下面
        info_group = QGroupBox("ℹ️ 图像信息")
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

        self.info_labels = {}
        for label_text, key in info_items:
            row = QHBoxLayout()
            row.setSpacing(5)
            label = QLabel(label_text)
            label.setFixedSize(65, 20)
            row.addWidget(label)
            value_label = QLabel("-")
            value_label.setObjectName("infoLabel")
            if key == "filename":
                # 文件名显示在一行，过长时显示省略号
                value_label.setWordWrap(False)
                value_label.setMaximumWidth(220)
            else:
                value_label.setWordWrap(True)
            self.info_labels[key] = value_label
            row.addWidget(value_label, stretch=1)
            info_layout.addLayout(row)

        layout.addWidget(info_group)

        # 格式转换组
        convert_group = QGroupBox("🔄 格式转换")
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
        self.source_format.setEnabled(False)  # 禁用，由程序自动检测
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

        # 批量转换按钮
        batch_btn = QPushButton("批量转换文件...")
        batch_btn.clicked.connect(self.batchConvert)
        batch_btn.setFixedHeight(28)
        convert_layout.addWidget(batch_btn)

        layout.addWidget(convert_group)

        # 缩放控制组
        zoom_group = QGroupBox("🔍 缩放控制")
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

        # 设置内容部件并添加到滚动区域
        scroll.setWidget(content_widget)
        container_layout.addWidget(scroll)

        return sidebar_container

    def createCenterArea(self):
        """创建中央图像显示区域"""
        center_widget = QFrame()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(10, 10, 10, 10)

        # 图像显示视图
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

        # RGB值标签
        self.rgb_label = QLabel("RGB: -")
        self.rgb_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.rgb_label)

        # YUV值标签
        self.yuv_label = QLabel("YUV: -")
        self.yuv_label.setObjectName("infoLabel")
        bottom_layout.addWidget(self.yuv_label)

        center_layout.addWidget(bottom_bar)

        return center_widget

    def createToolbar(self):
        """创建工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        # 打开文件
        open_action = QAction("📂 打开", self)
        open_action.setShortcut("Ctrl+O")
        open_action.triggered.connect(self.openImage)
        toolbar.addAction(open_action)

        toolbar.addSeparator()

        # 缩放操作
        zoom_in_action = QAction("🔍 放大", self)
        zoom_in_action.setShortcut("+")
        zoom_in_action.triggered.connect(self.zoomIn)
        toolbar.addAction(zoom_in_action)

        zoom_out_action = QAction("🔍 缩小", self)
        zoom_out_action.setShortcut("-")
        zoom_out_action.triggered.connect(self.zoomOut)
        toolbar.addAction(zoom_out_action)

        fit_action = QAction("⛶ 适应窗口", self)
        fit_action.setShortcut("F")
        fit_action.triggered.connect(self.fitToWindow)
        toolbar.addAction(fit_action)

        reset_action = QAction("⟲ 原始尺寸", self)
        reset_action.setShortcut("0")
        reset_action.triggered.connect(self.resetZoom)
        toolbar.addAction(reset_action)

    def createStatusBar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪 - 拖放图像文件到窗口或点击打开")

    def openImage(self):
        """打开图像文件"""
        filetypes = [
            ("图像文件", "*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp *.raw *.yuv"),
            ("PNG文件", "*.png"),
            ("JPEG文件", "*.jpg *.jpeg"),
            ("BMP文件", "*.bmp"),
            ("GIF文件", "*.gif"),
            ("所有文件", "*.*"),
        ]

        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "选择图像",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp *.gif *.tiff *.webp *.yuv *.raw *.nv12 *.nv21 *.yuyv *.uyvy);;PNG文件 (*.png);;JPEG文件 (*.jpg *.jpeg);;BMP文件 (*.bmp);;所有文件 (*.*)",
        )

        if filepath:
            # 检查是否是YUV文件
            ext = Path(filepath).suffix.lower()
            # 所有YUV格式的扩展名
            yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}
            if ext in yuv_extensions:
                self.loadYUV(filepath)
            else:
                self.loadStandardImage(filepath)

    def loadStandardImage(self, filepath):
        """加载标准格式图像"""
        try:
            self.image_path = filepath
            self.current_image = Image.open(filepath)

            # 转换为RGB/RGBA模式
            if self.current_image.mode not in ["RGB", "RGBA"]:
                self.current_image = self.current_image.convert("RGB")

            # 使用临时文件方式加载，避免内存对齐问题
            import io

            img_buffer = io.BytesIO()
            self.current_image.save(img_buffer, format="PNG")
            img_data = img_buffer.getvalue()

            # 使用QPixmap直接加载数据
            pixmap = QPixmap()
            pixmap.loadFromData(img_data)

            if pixmap.isNull():
                raise ValueError("无法创建图像")

            self.graphics_view.setPhoto(pixmap)
            self.updateInfo(filepath, self.current_image)
            self.status_bar.showMessage(f"已加载: {filepath}")
            self.updateZoomLabel(1.0)

            # 注意：侧边栏已通过 setFixedWidth(340) 和 SizePolicy 固定宽度
            # 不需要重新设置 splitter

        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法加载图像:\n{str(e)}")

    def loadYUV(self, filepath=None):
        """加载YUV文件"""
        if filepath is None:
            filepath, _ = QFileDialog.getOpenFileName(
                self, "选择YUV文件", "", "YUV文件 (*.yuv *.raw *.nv12 *.nv21 *.yuyv *.uyvy);;所有文件 (*.*)"
            )

        if not filepath:
            return

        # 根据文件扩展名自动识别格式
        ext = Path(filepath).suffix.lower()
        format_map = {
            ".nv12": "NV12",
            ".nv21": "NV21",
            ".yuyv": "YUYV",
            ".uyvy": "UYVY",
            ".yuv": "YUV420p",  # 默认
            ".raw": "YUV420p",  # 默认
        }
        detected_format = format_map.get(ext, "YUV420p")
        
        # 设置下拉框为自动识别的格式
        self.yuv_format.setCurrentText(detected_format)

        # 从文件名中提取分辨率
        filename = Path(filepath).stem
        resolution = self._extract_resolution_from_filename(filename)
        
        if resolution is None:
            QMessageBox.critical(
                self, 
                "错误", 
                f"无法从文件名中识别分辨率信息。\n\n"
                f"请确保文件名包含分辨率信息，格式如：\n"
                f"  xxx_4342x3280.nv12\n"
                f"  xxx_1920x1080.yuv\n\n"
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

            yuv_reader = YUVReader()
            self.current_image = yuv_reader.read(filepath, format_type, width, height)
            self.image_path = filepath

            # 转换为QPixmap - 使用临时文件避免内存对齐问题
            import io

            img_buffer = io.BytesIO()
            self.current_image.save(img_buffer, format="PNG")
            img_data = img_buffer.getvalue()

            pixmap = QPixmap()
            pixmap.loadFromData(img_data)

            self.graphics_view.setPhoto(pixmap)
            self.updateInfo(filepath, self.current_image, f"YUV ({format_type})")
            self.status_bar.showMessage(
                f"已加载YUV: {filepath} [{format_type} {width}x{height}]"
            )
            self.updateZoomLabel(1.0)

            # 注意：侧边栏已通过 setFixedWidth(340) 和 SizePolicy 固定宽度

        except Exception as e:
            QMessageBox.critical(self, "错误", f"无法加载YUV文件:\n{str(e)}")

    def _truncate_filename(self, filename, max_width=200):
        """截断长文件名，添加省略号"""
        from PySide6.QtGui import QFontMetrics
        from PySide6.QtWidgets import QApplication

        # 获取当前应用程序的字体
        font = QApplication.font()
        metrics = QFontMetrics(font)

        # 如果文件名不需要截断，直接返回
        if metrics.horizontalAdvance(filename) <= max_width:
            return filename

        # 截断文件名并添加省略号
        return metrics.elidedText(filename, Qt.TextElideMode.ElideMiddle, max_width)

    def updateInfo(self, filepath, image, format_name=None):
        """更新图像信息"""
        filename = Path(filepath).name
        if format_name:
            file_format = format_name
        else:
            file_format = (
                image.format if hasattr(image, "format") and image.format else "未知"
            )

        size = f"{image.width} × {image.height}"
        mode = image.mode if hasattr(image, "mode") else "RGB"
        width = image.width
        height = image.height

        # 计算文件大小
        file_size_str = self._format_file_size(filepath)

        # 截断长文件名显示
        display_filename = self._truncate_filename(filename)
        self.info_labels["filename"].setText(display_filename)
        # 保存完整文件名到 tooltip，鼠标悬停时可查看
        self.info_labels["filename"].setToolTip(filename)
        self.info_labels["format"].setText(str(file_format))
        self.info_labels["size"].setText(size)
        self.info_labels["mode"].setText(mode)
        self.info_labels["filesize"].setText(file_size_str)

        # 自动识别并填充源格式
        self.autoDetectSourceFormat(filepath, file_format, width, height)

        # 自动填充格式转换栏的宽度和高度
        self.conv_yuv_width.setValue(width)
        self.conv_yuv_height.setValue(height)

    def _extract_resolution_from_filename(self, filename):
        """
        从文件名中提取分辨率信息
        支持的格式: 4342x3280, 1920x1080, 3840x2160 等
        返回: (width, height) 或 None（如果未找到）
        注意: 返回最后一个匹配的尺寸
        """
        import re
        # 匹配 "数字x数字" 模式，例如 "4342x3280" 或 "_4342x3280_"
        pattern = r'(\d+)[xX](\d+)'
        matches = re.findall(pattern, filename)
        if matches:
            # 获取最后一个匹配的尺寸
            width_str, height_str = matches[-1]
            width = int(width_str)
            height = int(height_str)
            # 验证分辨率是否合理
            if width > 0 and height > 0 and width < 100000 and height < 100000:
                return (width, height)
        return None

    def _format_file_size(self, filepath):
        """格式化文件大小显示，支持B/KB/MB/GB"""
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

    def autoDetectSourceFormat(self, filepath, file_format, width, height):
        """自动识别并填充源格式"""
        ext = Path(filepath).suffix.lower()

        # 根据文件扩展名识别RGB格式
        rgb_format_map = {
            ".png": "PNG",
            ".jpg": "JPEG",
            ".jpeg": "JPEG",
            ".bmp": "BMP",
            ".tiff": "TIFF",
            ".tif": "TIFF",
            ".webp": "WEBP",
            ".gif": "PNG",
        }

        # YUV格式列表
        yuv_extensions = {".yuv", ".raw", ".nv12", ".nv21", ".yuyv", ".uyvy"}

        # 检查是否是YUV文件
        if ext in yuv_extensions:
            # YUV格式的文件，使用当前选择的格式
            source_format = self.yuv_format.currentText()
        else:
            # RGB格式文件
            source_format = rgb_format_map.get(ext, "PNG")

        # 设置源格式
        self.source_format.setCurrentText(source_format)

        # 更新转换区的YUV尺寸
        if source_format in ImageFormatConverter.YUV_FORMATS:
            self.conv_yuv_width.setValue(width)
            self.conv_yuv_height.setValue(height)

    def zoomIn(self):
        """放大"""
        if self.graphics_view.hasPhoto():
            self.graphics_view.scale(1.25, 1.25)
            self.current_zoom *= 1.25
            self.updateZoomLabel(self.current_zoom)

    def zoomOut(self):
        """缩小"""
        if self.graphics_view.hasPhoto():
            self.graphics_view.scale(0.8, 0.8)
            self.current_zoom *= 0.8
            self.updateZoomLabel(self.current_zoom)

    def resetZoom(self):
        """重置缩放"""
        self.graphics_view.resetZoom()
        self.current_zoom = 1.0

    def fitToWindow(self):
        """适应窗口"""
        self.graphics_view.fitInView()
        self.current_zoom = 1.0
        self.updateZoomLabel(1.0)

    def updateZoomLabel(self, zoom):
        """更新缩放标签"""
        self.zoom_label.setText(f"缩放: {int(zoom * 100)}%")
        self.current_zoom = zoom

    def updatePositionLabel(self, x, y):
        """更新鼠标位置标签，显示坐标、RGB和YUV值"""
        if x is None or y is None:
            self.pos_label.setText("位置: -")
            self.rgb_label.setText("RGB: -")
            self.yuv_label.setText("YUV: -")
        else:
            self.pos_label.setText(f"位置: ({x}, {y})")
            
            # 获取像素的RGB值
            if self.current_image is not None:
                try:
                    # 确保在图像范围内
                    if 0 <= x < self.current_image.width and 0 <= y < self.current_image.height:
                        # 获取像素RGB值
                        r, g, b = self.current_image.getpixel((x, y))
                        self.rgb_label.setText(f"RGB: ({r}, {g}, {b})")
                        
                        # 计算YUV值 (BT.601)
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

    def dragEnterEvent(self, event: QDragEnterEvent):
        """拖放进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    # 支持的图像文件扩展名
    SUPPORTED_EXTENSIONS = {
        ".png",
        ".jpg",
        ".jpeg",
        ".bmp",
        ".gif",
        ".tiff",
        ".tif",
        ".webp",
        ".yuv",
        ".raw",
    }

    def dropEvent(self, event: QDropEvent):
        """拖放放下事件"""
        urls = event.mimeData().urls()
        if not urls:
            return

        filepath = urls[0].toLocalFile()

        # 验证文件存在
        if not Path(filepath).exists():
            QMessageBox.warning(self, "警告", f"文件不存在:\n{filepath}")
            return

        # 验证文件类型
        ext = Path(filepath).suffix.lower()
        if ext not in self.SUPPORTED_EXTENSIONS:
            QMessageBox.warning(
                self,
                "不支持的文件格式",
                f"不支持的文件格式: {ext}\n\n支持的格式: "
                + ", ".join(sorted(self.SUPPORTED_EXTENSIONS)),
            )
            return

        # 加载文件
        if ext in [".yuv", ".raw"]:
            self.loadYUV(filepath)
        else:
            self.loadStandardImage(filepath)

    def convertCurrentImage(self):
        """转换当前显示的图像"""
        if self.current_image is None:
            QMessageBox.warning(self, "警告", "请先打开一个图像文件")
            return

        source_fmt = self.source_format.currentText()
        target_fmt = self.target_format.currentText()

        # 获取图像分辨率
        img_width = self.current_image.width
        img_height = self.current_image.height

        # 获取用户设置的目标尺寸
        target_width = self.conv_yuv_width.value()
        target_height = self.conv_yuv_height.value()

        # 检查是否需要转换
        # 如果格式相同且尺寸也相同，则无需转换
        if source_fmt == target_fmt and target_width == img_width and target_height == img_height:
            QMessageBox.information(self, "提示", "源格式和目标格式相同，且尺寸一致，无需转换")
            return

        # 选择输出路径，文件名末尾添加分辨率（使用目标尺寸）
        default_name = (
            Path(self.image_path or "converted").stem
            + f"_{target_width}x{target_height}_converted"
        )
        if target_fmt in ImageFormatConverter.YUV_FORMATS:
            # YUV格式使用对应的小写后缀
            default_name += "." + target_fmt.lower()
        else:
            default_name += ImageFormatConverter.RGB_FORMATS.get(target_fmt, {}).get(
                "ext", ".png"
            )

        output_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存转换后的文件",
            default_name,
            f"图像文件 (*{default_name[default_name.rfind('.') :]})",
        )

        if not output_path:
            return

        try:
            # 获取当前图像的原始尺寸（用于读取YUV源文件）
            source_width = (
                target_width
                if source_fmt in ImageFormatConverter.YUV_FORMATS
                else None
            )
            source_height = (
                target_height
                if source_fmt in ImageFormatConverter.YUV_FORMATS
                else None
            )

            # 如果用户修改了尺寸，显示确认信息
            if target_width != img_width or target_height != img_height:
                reply = QMessageBox.question(
                    self,
                    "确认缩放",
                    f"目标尺寸 ({target_width}x{target_height}) 与原始尺寸 ({img_width}x{img_height}) 不同。\n\n"
                    f"是否将图像缩放至 {target_width}x{target_height} 后再转换？",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                )
                if reply == QMessageBox.StandardButton.No:
                    return

            ImageFormatConverter.convert(
                self.image_path,
                output_path,
                source_format=source_fmt,
                target_format=target_fmt,
                width=source_width,
                height=source_height,
                target_width=target_width,
                target_height=target_height,
            )

            QMessageBox.information(
                self, "转换成功", f"图像已成功转换并保存到:\n{output_path}"
            )
            self.status_bar.showMessage(f"已转换: {output_path}")

        except Exception as e:
            QMessageBox.critical(self, "转换失败", f"转换过程中出现错误:\n{str(e)}")

    def batchConvert(self):
        """批量转换多个文件"""
        # 选择源文件
        filepaths, _ = QFileDialog.getOpenFileNames(
            self,
            "选择要转换的文件",
            "",
            "图像文件 (*.png *.jpg *.jpeg *.bmp *.tiff *.webp *.yuv *.raw);;所有文件 (*.*)",
        )

        if not filepaths:
            return

        # 选择输出目录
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
                    # YUV格式使用对应的小写后缀
                    output_name = input_path.stem + "." + target_fmt.lower()
                else:
                    ext = ImageFormatConverter.RGB_FORMATS.get(target_fmt, {}).get(
                        "ext", ".png"
                    )
                    output_name = input_path.stem + ext

                output_path = Path(output_dir) / output_name

                # 确定源尺寸（仅YUV源格式需要）
                source_width = target_width if source_fmt in ImageFormatConverter.YUV_FORMATS else None
                source_height = target_height if source_fmt in ImageFormatConverter.YUV_FORMATS else None

                ImageFormatConverter.convert(
                    str(input_path),
                    str(output_path),
                    source_format=source_fmt,
                    target_format=target_fmt,
                    width=source_width,
                    height=source_height,
                    target_width=target_width,
                    target_height=target_height,
                )
                success_count += 1

            except Exception as e:
                fail_count += 1
                failed_files.append(f"{input_path.name}: {str(e)}")

        # 显示结果
        msg = (
            f"批量转换完成!\n\n成功: {success_count} 个文件\n失败: {fail_count} 个文件"
        )
        if failed_files:
            msg += "\n\n失败的文件:\n" + "\n".join(failed_files[:5])
            if len(failed_files) > 5:
                msg += f"\n... 还有 {len(failed_files) - 5} 个文件"

        QMessageBox.information(self, "转换完成", msg)
        self.status_bar.showMessage(
            f"批量转换完成: {success_count} 成功, {fail_count} 失败"
        )

    def keyPressEvent(self, event: QKeyEvent):
        """键盘事件"""
        if event.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(event)


def main():
    """主函数"""
    # 设置高DPI支持 - 必须在创建QApplication之前调用
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)

    # 创建并显示主窗口
    window = ModernImageViewer()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
