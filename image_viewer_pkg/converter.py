"""
图像格式转换器模块
支持 RGB 和 YUV 格式之间的相互转换
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .yuv_reader import YUVReader


class ImageFormatConverter:
    """图像格式转换器 - 支持任意格式之间的相互转换"""

    # 支持的RGB格式
    RGB_FORMATS: dict[str, dict[str, Any]] = {
        "PNG": {"ext": ".png", "save_params": {}},
        "JPEG": {"ext": ".jpg", "save_params": {"quality": 95}},
        "BMP": {"ext": ".bmp", "save_params": {}},
        "TIFF": {"ext": ".tiff", "save_params": {}},
        "WEBP": {"ext": ".webp", "save_params": {"quality": 95}},
    }

    # 支持的YUV格式
    YUV_FORMATS: list[str] = ["YUV420p", "YUV422p", "YUV444p", "NV12", "NV21", "YUYV", "UYVY"]

    @classmethod
    def get_all_formats(cls) -> list[str]:
        """获取所有支持的格式列表"""
        formats = list(cls.RGB_FORMATS.keys()) + cls.YUV_FORMATS
        return formats

    @classmethod
    def convert(
        cls,
        input_path: str,
        output_path: str,
        source_format: str | None = None,
        target_format: str | None = None,
        width: int | None = None,
        height: int | None = None,
        target_width: int | None = None,
        target_height: int | None = None,
        **kwargs: Any,
    ) -> bool:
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
            
        Returns:
            bool: 转换是否成功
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
                raise ValueError("转换YUV格式需要提供宽度和高度")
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
    def detect_format(cls, filepath: str) -> str:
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
    def _save_as_rgb(cls, img: Image.Image, output_path: str, format_name: str | None) -> None:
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
        format_info = cls.RGB_FORMATS.get(format_name or "PNG", cls.RGB_FORMATS["PNG"])

        # 保存图像
        save_params = format_info["save_params"].copy()
        if format_name == "PNG" and img.mode == "RGBA":
            save_params["format"] = "PNG"
        else:
            save_params["format"] = format_name

        img.save(output_path, **save_params)

    @classmethod
    def _save_as_yuv(cls, img: Image.Image, output_path: str, yuv_format: str) -> None:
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
