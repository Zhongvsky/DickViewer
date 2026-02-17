"""
YUV 图像读取器模块
支持多种 YUV 格式的读取和转换
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

import numpy as np
from PIL import Image

if TYPE_CHECKING:
    from numpy.typing import NDArray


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

    @staticmethod
    def _calculate_expected_size(width: int, height: int, format_type: str) -> int:
        """计算指定格式的预期文件大小（字节）"""
        frame_size = width * height
        size_map = {
            "yuv420p": frame_size * 3 // 2,  # Y + U/4 + V/4
            "yuv422p": frame_size * 2,        # Y + U/2 + V/2
            "yuv444p": frame_size * 3,        # Y + U + V
            "nv12": frame_size * 3 // 2,      # Y + UV/2
            "nv21": frame_size * 3 // 2,      # Y + VU/2
            "yuyv": frame_size * 2,           # YUYV packed
            "uyvy": frame_size * 2,           # UYVY packed
        }
        return size_map.get(format_type.lower(), frame_size)

    @classmethod
    def _validate_file_size(cls, filepath: str, width: int, height: int, format_type: str) -> None:
        """验证文件大小是否足够"""
        expected_size = cls._calculate_expected_size(width, height, format_type)
        actual_size = Path(filepath).stat().st_size
        if actual_size < expected_size:
            raise ValueError(
                f"文件大小不足: 期望至少 {expected_size} 字节 ({format_type} {width}x{height}), "
                f"实际 {actual_size} 字节"
            )

    @staticmethod
    def yuv_to_rgb(
        y: NDArray[np.uint8], 
        u: NDArray[np.uint8], 
        v: NDArray[np.uint8], 
        subsample: str = "420"
    ) -> NDArray[np.uint8]:
        """
        将YUV转换为RGB
        
        Args:
            y: Y 分量数组
            u: U 分量数组
            v: V 分量数组
            subsample: 下采样模式 ("420", "422", "444")
            
        Returns:
            RGB 数组，shape 为 (height, width, 3)
        """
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
    def read_yuv420p(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 YUV420p 格式文件"""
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
    def read_yuv422p(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 YUV422p 格式文件"""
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
    def read_yuv444p(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 YUV444p 格式文件"""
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
    def read_nv12(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 NV12 格式文件"""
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
    def read_nv21(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 NV21 格式文件"""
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
    def read_yuyv(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 YUYV 格式文件"""
        with open(filepath, "rb") as f:
            data = f.read()

        yuyv = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 2))

        y = yuyv[:, :, 0]
        u = yuyv[:, 0::2, 1].reshape((height, width // 2))
        v = yuyv[:, 1::2, 1].reshape((height, width // 2))

        return cls.yuv_to_rgb(y, u, v, "422")

    @classmethod
    def read_uyvy(cls, filepath: str, width: int, height: int) -> NDArray[np.uint8]:
        """读取 UYVY 格式文件"""
        with open(filepath, "rb") as f:
            data = f.read()

        uyvy = np.frombuffer(data, dtype=np.uint8).reshape((height, width, 2))

        y = uyvy[:, :, 1]
        u = uyvy[:, 0::2, 0].reshape((height, width // 2))
        v = uyvy[:, 1::2, 0].reshape((height, width // 2))

        return cls.yuv_to_rgb(y, u, v, "422")

    @classmethod
    def read(cls, filepath: str, format_type: str, width: int, height: int) -> Image.Image:
        """
        读取 YUV 文件并转换为 PIL Image
        
        Args:
            filepath: YUV 文件路径
            format_type: YUV 格式类型
            width: 图像宽度
            height: 图像高度
            
        Returns:
            PIL.Image.Image: 转换后的 RGB 图像
            
        Raises:
            ValueError: 格式不支持或文件大小不足
        """
        # 标准化格式名称
        normalized_format = cls.FORMAT_MAP.get(format_type)
        if not normalized_format:
            raise ValueError(f"不支持的YUV格式: {format_type}")

        # 验证文件大小
        cls._validate_file_size(filepath, width, height, normalized_format)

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
