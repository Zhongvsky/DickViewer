"""
测试脚本 - 验证图像查看器功能
"""

import sys
import os
from pathlib import Path

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PIL import Image
import numpy as np


def test_image_loading():
    """测试图像加载功能"""
    print("=" * 60)
    print("🧪 测试图像加载功能")
    print("=" * 60)

    test_dir = Path("test")
    if not test_dir.exists():
        print(f"❌ 测试目录不存在: {test_dir}")
        return False

    # 查找测试图像
    image_files = (
        list(test_dir.glob("*.png"))
        + list(test_dir.glob("*.jpg"))
        + list(test_dir.glob("*.jpeg"))
    )

    if not image_files:
        print(f"❌ 未在 {test_dir} 中找到图像文件")
        return False

    print(f"✅ 找到 {len(image_files)} 个测试图像")

    for img_path in image_files:
        print(f"\n📷 测试图像: {img_path.name}")
        try:
            # 使用PIL加载图像
            img = Image.open(img_path)
            print(f"   ✅ 成功加载")
            print(f"   📐 尺寸: {img.width} x {img.height}")
            print(f"   🎨 模式: {img.mode}")
            print(f"   📊 格式: {img.format}")

            # 转换为numpy数组验证
            img_array = np.array(img)
            print(f"   🧮 NumPy数组形状: {img_array.shape}")

            # 转换为RGB（如果需要）
            if img.mode != "RGB":
                img_rgb = img.convert("RGB")
                print(f"   🔄 转换为RGB模式")

            # 验证文件大小
            file_size = img_path.stat().st_size
            if file_size < 1024:
                size_str = f"{file_size} B"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.1f} KB"
            else:
                size_str = f"{file_size / (1024 * 1024):.1f} MB"
            print(f"   💾 文件大小: {size_str}")

        except Exception as e:
            print(f"   ❌ 加载失败: {e}")
            return False

    return True


def test_yuv_module():
    """测试YUV模块"""
    print("\n" + "=" * 60)
    print("🧪 测试YUV模块")
    print("=" * 60)

    try:
        from image_viewer import YUVReader

        print("✅ YUVReader模块导入成功")

        # 测试YUV到RGB转换
        y = np.array([[128, 128], [128, 128]], dtype=np.uint8)
        u = np.array([[128]], dtype=np.uint8)
        v = np.array([[128]], dtype=np.uint8)

        rgb = YUVReader.yuv_to_rgb(y, u, v, "420")
        print(f"✅ YUV到RGB转换成功，输出形状: {rgb.shape}")

        return True
    except Exception as e:
        print(f"❌ YUV模块测试失败: {e}")
        return False


def test_pyside6_import():
    """测试PySide6导入"""
    print("\n" + "=" * 60)
    print("🧪 测试PySide6导入")
    print("=" * 60)

    try:
        from PySide6.QtWidgets import QApplication, QMainWindow
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QPixmap, QImage

        print("✅ PySide6.QtWidgets 导入成功")
        print("✅ PySide6.QtCore 导入成功")
        print("✅ PySide6.QtGui 导入成功")
        return True
    except ImportError as e:
        print(f"❌ PySide6导入失败: {e}")
        return False


def test_main_window():
    """测试主窗口类"""
    print("\n" + "=" * 60)
    print("🧪 测试主窗口类")
    print("=" * 60)

    try:
        from image_viewer import ModernImageViewer, ImageGraphicsView, YUVReader

        print("✅ ModernImageViewer 类导入成功")
        print("✅ ImageGraphicsView 类导入成功")
        print("✅ YUVReader 类导入成功")

        # 检查类的方法
        viewer_methods = [m for m in dir(ModernImageViewer) if not m.startswith("_")]
        print(f"\n📋 ModernImageViewer 方法 ({len(viewer_methods)}个):")
        for method in sorted(viewer_methods)[:10]:  # 显示前10个
            print(f"   - {method}")
        if len(viewer_methods) > 10:
            print(f"   ... 还有 {len(viewer_methods) - 10} 个方法")

        return True
    except Exception as e:
        print(f"❌ 主窗口类测试失败: {e}")
        import traceback

        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "🚀" * 30)
    print("   Image Viewer Pro - 功能测试")
    print("🚀" * 30 + "\n")

    results = []

    # 测试1: PySide6导入
    results.append(("PySide6导入", test_pyside6_import()))

    # 测试2: 主窗口类
    results.append(("主窗口类", test_main_window()))

    # 测试3: YUV模块
    results.append(("YUV模块", test_yuv_module()))

    # 测试4: 图像加载
    results.append(("图像加载", test_image_loading()))

    # 打印测试结果汇总
    print("\n" + "=" * 60)
    print("📊 测试结果汇总")
    print("=" * 60)

    for test_name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{status} - {test_name}")

    total = len(results)
    passed = sum(1 for _, p in results if p)

    print(f"\n总计: {passed}/{total} 项测试通过")

    if passed == total:
        print("\n🎉 所有测试通过！程序可以正常运行。")
        print("\n启动命令:")
        print("   uv run python image_viewer.py")
        return 0
    else:
        print(f"\n⚠️ 有 {total - passed} 项测试失败，请检查依赖安装。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
