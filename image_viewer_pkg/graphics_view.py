"""
图像显示视图模块
自定义 QGraphicsView 实现平滑缩放和平移
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import (
    QPixmap,
    QWheelEvent,
    QMouseEvent,
    QPainter,
    QColor,
)
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene, QGraphicsPixmapItem

if TYPE_CHECKING:
    from .viewer_window import ModernImageViewer


class ImageGraphicsView(QGraphicsView):
    """自定义图像显示区域，支持缩放和平移"""

    def __init__(self, main_window: ModernImageViewer | None = None, parent=None):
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

    def hasPhoto(self) -> bool:
        """是否有加载的图像"""
        return not self._empty

    def fitInView(self) -> None:
        """适应视图大小"""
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

    def setPhoto(self, pixmap: QPixmap | None = None) -> None:
        """设置显示的图像"""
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

    def wheelEvent(self, event: QWheelEvent) -> None:
        """滚轮缩放事件"""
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

    def _calculate_total_zoom(self) -> float:
        """计算当前总缩放比例"""
        if not self.hasPhoto():
            return 1.0
        # 从变换矩阵获取当前缩放比例
        transform = self.transform()
        return transform.m11()  # 水平缩放比例

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """鼠标按下事件"""
        if event.button() == Qt.LeftButton and self.hasPhoto():
            self.setDragMode(QGraphicsView.ScrollHandDrag)
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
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

    def leaveEvent(self, event) -> None:
        """鼠标离开视图时清除位置显示"""
        if self._main_window:
            self._main_window.updatePositionLabel(None, None)
        super().leaveEvent(event)

    def toggleDragMode(self) -> None:
        """切换拖拽模式"""
        if self.dragMode() == QGraphicsView.ScrollHandDrag:
            self.setDragMode(QGraphicsView.NoDrag)
        else:
            self.setDragMode(QGraphicsView.ScrollHandDrag)

    def resetZoom(self) -> None:
        """重置缩放"""
        self._zoom = 0
        self.fitInView()
        if self._main_window:
            self._main_window.updateZoomLabel(1.0)
