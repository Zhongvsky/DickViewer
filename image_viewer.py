"""
Image Viewer Pro - 现代化图像显示软件
使用PySide6构建，支持RGB和YUV格式

此文件为向后兼容入口点，实际代码已拆分到 image_viewer_pkg 包中。
"""

# 从新包导入所有公开接口
from image_viewer_pkg import (
    YUVReader,
    ImageFormatConverter,
    ImageGraphicsView,
    ModernImageViewer,
    RecentFilesManager,
    main,
)

# 保持向后兼容的 DARK_THEME 变量
from pathlib import Path
_style_path = Path(__file__).parent / "image_viewer_pkg" / "styles" / "dark_theme.qss"
DARK_THEME = _style_path.read_text(encoding="utf-8") if _style_path.exists() else ""

__all__ = [
    "YUVReader",
    "ImageFormatConverter",
    "ImageGraphicsView",
    "ModernImageViewer",
    "RecentFilesManager",
    "DARK_THEME",
    "main",
]

if __name__ == "__main__":
    main()
