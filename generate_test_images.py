"""
生成测试YUV文件和示例图像
"""

import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
import sys

# 导入YUVReader以复用转换系数
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from image_viewer import YUVReader


def create_test_image(width=640, height=480):
    """创建测试图像"""
    # 创建渐变色图像
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)

    # 绘制彩色渐变
    for y in range(height):
        r = int(255 * y / height)
        g = int(255 * (1 - y / height))
        b = int(128)
        draw.line([(0, y), (width, y)], fill=(r, g, b))

    # 添加测试文字
    try:
        font = ImageFont.truetype("arial.ttf", 30)
    except:
        font = ImageFont.load_default()

    draw.text((20, 20), "Test Image - Image Viewer", fill=(255, 255, 255), font=font)
    draw.text(
        (20, 60), f"Resolution: {width}x{height}", fill=(255, 255, 255), font=font
    )

    return img


def rgb_to_yuv420p(rgb_img):
    """将RGB图像转换为YUV420p格式"""
    width, height = rgb_img.size
    rgb_array = np.array(rgb_img)

    r = rgb_array[:, :, 0].astype(float)
    g = rgb_array[:, :, 1].astype(float)
    b = rgb_array[:, :, 2].astype(float)

    # 使用YUVReader的常量矩阵进行RGB到YUV转换
    m = YUVReader.RGB_TO_YUV_MATRIX
    y = m["y"]["r"] * r + m["y"]["g"] * g + m["y"]["b"] * b
    u = m["u"]["r"] * r + m["u"]["g"] * g + m["u"]["b"] * b + 128
    v = m["v"]["r"] * r + m["v"]["g"] * g + m["v"]["b"] * b + 128

    # 下采样U和V（4:2:0）
    u_420 = u[::2, ::2]
    v_420 = v[::2, ::2]

    y_bytes = y.astype(np.uint8).tobytes()
    u_bytes = u_420.astype(np.uint8).tobytes()
    v_bytes = v_420.astype(np.uint8).tobytes()

    return y_bytes + u_bytes + v_bytes


def rgb_to_yuv422p(rgb_img):
    """将RGB图像转换为YUV422p格式"""
    width, height = rgb_img.size
    rgb_array = np.array(rgb_img)

    r = rgb_array[:, :, 0].astype(float)
    g = rgb_array[:, :, 1].astype(float)
    b = rgb_array[:, :, 2].astype(float)

    # 使用YUVReader的常量矩阵进行RGB到YUV转换
    m = YUVReader.RGB_TO_YUV_MATRIX
    y = m["y"]["r"] * r + m["y"]["g"] * g + m["y"]["b"] * b
    u = m["u"]["r"] * r + m["u"]["g"] * g + m["u"]["b"] * b + 128
    v = m["v"]["r"] * r + m["v"]["g"] * g + m["v"]["b"] * b + 128

    # 下采样U和V（4:2:2）- 只在水平方向下采样
    u_422 = u[:, ::2]
    v_422 = v[:, ::2]

    y_bytes = y.astype(np.uint8).tobytes()
    u_bytes = u_422.astype(np.uint8).tobytes()
    v_bytes = v_422.astype(np.uint8).tobytes()

    return y_bytes + u_bytes + v_bytes


def rgb_to_nv12(rgb_img):
    """将RGB图像转换为NV12格式"""
    width, height = rgb_img.size
    rgb_array = np.array(rgb_img)

    r = rgb_array[:, :, 0].astype(float)
    g = rgb_array[:, :, 1].astype(float)
    b = rgb_array[:, :, 2].astype(float)

    # 使用YUVReader的常量矩阵进行RGB到YUV转换
    m = YUVReader.RGB_TO_YUV_MATRIX
    y = m["y"]["r"] * r + m["y"]["g"] * g + m["y"]["b"] * b
    u = m["u"]["r"] * r + m["u"]["g"] * g + m["u"]["b"] * b + 128
    v = m["v"]["r"] * r + m["v"]["g"] * g + m["v"]["b"] * b + 128

    # 下采样U和V（4:2:0）
    u_420 = u[::2, ::2]
    v_420 = v[::2, ::2]

    # NV12: UV交错存储
    uv = np.zeros((u_420.shape[0], u_420.shape[1], 2), dtype=np.uint8)
    uv[:, :, 0] = u_420.astype(np.uint8)
    uv[:, :, 1] = v_420.astype(np.uint8)

    y_bytes = y.astype(np.uint8).tobytes()
    uv_bytes = uv.tobytes()

    return y_bytes + uv_bytes


def main():
    """生成测试文件"""
    # 创建测试目录
    test_dir = "test_images"
    os.makedirs(test_dir, exist_ok=True)

    # 创建测试图像
    print("创建测试图像...")
    img_640 = create_test_image(640, 480)
    img_1920 = create_test_image(1920, 1080)

    # 保存PNG图像
    img_640.save(os.path.join(test_dir, "test_640x480.png"))
    img_1920.save(os.path.join(test_dir, "test_1920x1080.png"))
    print(f"  已保存: test_640x480.png")
    print(f"  已保存: test_1920x1080.png")

    # 生成YUV420p文件
    print("\n生成YUV文件...")

    yuv420p_640 = rgb_to_yuv420p(img_640)
    with open(os.path.join(test_dir, "test_640x480_yuv420p.yuv"), "wb") as f:
        f.write(yuv420p_640)
    print(f"  已保存: test_640x480_yuv420p.yuv (格式: YUV420p, 640x480)")

    yuv420p_1920 = rgb_to_yuv420p(img_1920)
    with open(os.path.join(test_dir, "test_1920x1080_yuv420p.yuv"), "wb") as f:
        f.write(yuv420p_1920)
    print(f"  已保存: test_1920x1080_yuv420p.yuv (格式: YUV420p, 1920x1080)")

    # 生成YUV422p文件
    yuv422p_640 = rgb_to_yuv422p(img_640)
    with open(os.path.join(test_dir, "test_640x480_yuv422p.yuv"), "wb") as f:
        f.write(yuv422p_640)
    print(f"  已保存: test_640x480_yuv422p.yuv (格式: YUV422p, 640x480)")

    # 生成NV12文件
    nv12_640 = rgb_to_nv12(img_640)
    with open(os.path.join(test_dir, "test_640x480_nv12.yuv"), "wb") as f:
        f.write(nv12_640)
    print(f"  已保存: test_640x480_nv12.yuv (格式: NV12, 640x480)")

    print(f"\n所有测试文件已保存到: {os.path.abspath(test_dir)}")
    print("\n使用方法:")
    print("  1. RGB图像: 直接打开PNG文件")
    print("  2. YUV文件: 在软件中选择对应格式和分辨率，然后加载")


if __name__ == "__main__":
    main()
