# -*- coding: utf-8 -*-
"""
隐形特征破坏类 - 对抗隐藏水印+深层AI检测

包含所有隐形特征破坏功能：
- 色度抖动
- 亮度波动
- 像素格式微扰等
"""

import cv2
import numpy as np
import random
import math
from typing import Tuple, Optional, Dict, Any
from moviepy import VideoFileClip
import logging

logger = logging.getLogger(__name__)


class HiddenFeatureDestroyer:
    """隐形特征破坏器类 - 对抗隐藏水印和深层AI检测"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def apply_chroma_jittering(self, clip: VideoFileClip) -> VideoFileClip:
        """1. 极轻微色度抖动（YUV 4:2:0采样微偏移，破坏隐藏的色度水印）"""
        logger.info("应用极轻微色度抖动...")

        def jitter_chroma(get_frame, t):
            frame = get_frame(t)

            # 转换为YUV色彩空间
            yuv = cv2.cvtColor(frame, cv2.COLOR_BGR2YUV)

            # 对UV分量进行轻微抖动
            u_shift = random.randint(-1, 1)
            v_shift = random.randint(-1, 1)

            yuv[:, :, 1] = cv2.convertScaleAbs(yuv[:, :, 1], alpha=1.0, beta=u_shift)  # U
            yuv[:, :, 2] = cv2.convertScaleAbs(yuv[:, :, 2], alpha=1.0, beta=v_shift)  # V

            # 转换回BGR
            jittered_frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

            return jittered_frame

        processed_clip = clip.transform(jitter_chroma)
        logger.info("色度抖动完成")
        return processed_clip

    def apply_ultralow_frequency_luminance_fluctuation(self, clip: VideoFileClip) -> VideoFileClip:
        """2. 超低频亮度波动（频率≤1Hz，亮度波动±1%，人眼不可见，破坏隐藏亮度水印）"""
        logger.info("应用超低频亮度波动...")

        def fluctuate_luminance(get_frame, t):
            frame = get_frame(t)

            # 生成超低频波动 (≤1Hz)
            frequency = random.uniform(0.1, 1.0)  # 0.1-1Hz
            amplitude = random.uniform(0.005, 0.01)  # 0.5%-1%波动

            # 计算当前时间的波动值
            fluctuation = amplitude * math.sin(2 * math.pi * frequency * t)

            # 应用亮度波动
            fluctuation_frame = frame.astype(np.float32)
            fluctuation_frame = fluctuation_frame * (1 + fluctuation)
            fluctuation_frame = np.clip(fluctuation_frame, 0, 255).astype(np.uint8)

            return fluctuation_frame

        processed_clip = clip.transform(fluctuate_luminance)
        logger.info("超低频亮度波动完成")
        return processed_clip

    def apply_pixel_format_perturbation(self, clip: VideoFileClip) -> VideoFileClip:
        """3. 像素格式随机微扰（YUV分量随机轻微偏移，进一步破坏像素级特征）"""
        logger.info("应用像素格式随机微扰...")

        def perturb_pixel_format(get_frame, t):
            frame = get_frame(t)

            # 随机选择YUV偏移
            y_offset = random.uniform(-0.01, 0.01)
            u_offset = random.uniform(-0.01, 0.01)
            v_offset = random.uniform(-0.01, 0.01)

            # 转换为YUV
            yuv = cv2.cvtColor(frame, cv2.COLOR_BGR2YUV)

            # 应用偏移
            yuv[:, :, 0] = cv2.convertScaleAbs(yuv[:, :, 0], alpha=1.0, beta=y_offset * 255)
            yuv[:, :, 1] = cv2.convertScaleAbs(yuv[:, :, 1], alpha=1.0, beta=u_offset * 255)
            yuv[:, :, 2] = cv2.convertScaleAbs(yuv[:, :, 2], alpha=1.0, beta=v_offset * 255)

            # 转换回BGR
            perturbed_frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

            return perturbed_frame

        processed_clip = clip.transform(perturb_pixel_format)
        logger.info("像素格式随机微扰完成")
        return processed_clip

    def apply_all_hidden_feature_destruction(self, clip: VideoFileClip) -> VideoFileClip:
        """应用所有隐形特征破坏"""
        logger.info("开始隐形特征破坏处理...")

        processed_clip = clip
        processed_clip = self.apply_chroma_jittering(processed_clip)
        processed_clip = self.apply_ultralow_frequency_luminance_fluctuation(processed_clip)
        processed_clip = self.apply_pixel_format_perturbation(processed_clip)

        logger.info("隐形特征破坏处理完成")
        return processed_clip
