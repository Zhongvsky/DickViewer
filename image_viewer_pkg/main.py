"""
Image Viewer Pro - 主入口模块
"""

import sys

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from .viewer_window import ModernImageViewer


def main():
    """主函数"""
    # 设置高DPI支持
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
