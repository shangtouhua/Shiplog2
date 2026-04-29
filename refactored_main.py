#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TikTok视频防搬运去重工具（终极AI对抗版）- 重构版本

按照README中的每个大功能重构为不同的类，每个大功能下的小点写成独立的方法
核心功能保持不变，每个功能处理完成都有日志打印
"""

import os
import sys
import argparse
import random
import logging
import time
import json
from pathlib import Path
from typing import List, Optional, Tuple, Dict, Any
import subprocess
import shutil

import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
from moviepy import concatenate_audioclips
from moviepy.video.fx import Resize, Crop, Rotate, MultiplySpeed
import ffmpeg

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tiktok_anti_detect.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class VideoPixelProcessor:
    """视频像素级深度处理类 - 对抗像素指纹+CNN视觉特征"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._generate_consistent_parameters()

    def _generate_consistent_parameters(self):
        """生成一致的随机参数，避免闪烁"""
        random.seed(42)
        self.consistent_params = {
            'pixel_shift': {
                'shift_x': random.uniform(*self.config['pixel_shift_range']),
                'shift_y': random.uniform(*self.config['pixel_shift_range'])
            },
            'crop': {
                'crop_percent': random.uniform(*self.config['crop_percentage_range']),
                'crop_sides': random.sample(['top', 'bottom', 'left', 'right'], random.randint(1, 2))
            },
            'rotation': {
                'angle': random.uniform(*self.config['rotation_range']) * random.choice([-1, 1])
            },
            'color': {
                'brightness': 1.0 + random.uniform(*self.config['brightness_range']),
                'contrast': 1.0 + random.uniform(*self.config['contrast_range']),
                'saturation': 1.0 + random.uniform(*self.config['saturation_range'])
            },
            'blur_sharpen': {
                'blur_sigma': random.uniform(*self.config['gaussian_blur_sigma']),
                'sharpen_strength': random.uniform(*self.config['sharpen_strength'])
            },
            'rgb_shift': {
                'b_shift': random.randint(self.config['color_shift_range'][0], self.config['color_shift_range'][1]),
                'g_shift': random.randint(self.config['color_shift_range'][0], self.config['color_shift_range'][1]),
                'r_shift': random.randint(self.config['color_shift_range'][0], self.config['color_shift_range'][1])
            },
            'vignette': {
                'strength': random.uniform(*self.config['vignette_strength'])
            },
            'temperature': {
                'warm': random.choice([True, False])
            }
        }

    def apply_subpixel_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """1. 亚像素级微小位移（0.3-1.5px，随机水平/垂直方向）"""
        logger.info("应用亚像素级微小位移...")
        params = self.consistent_params['pixel_shift']
        shift_x = params['shift_x'] * (-1 if params['shift_x'] > 0 else 1)
        shift_y = params['shift_y'] * (-1 if params['shift_y'] > 0 else 1)
        logger.info(f"  位移参数: X={shift_x:.2f}px, Y={shift_y:.2f}px")

        def shift_frame(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            M = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
            shifted_frame = cv2.warpAffine(frame, M, (width, height), borderMode=cv2.BORDER_REPLICATE)
            return shifted_frame

        return clip.transform(shift_frame)

    def apply_edge_cropping(self, clip: VideoFileClip) -> VideoFileClip:
        """2. 轻微边缘裁剪（1%-2.5%，随机选择四边裁剪）"""
        logger.info("应用轻微边缘裁剪...")
        params = self.consistent_params['crop']
        crop_percent = params['crop_percent']
        crop_sides = params['crop_sides']
        logger.info(f"  裁剪参数: {crop_percent*100:.1f}%, 裁剪边: {crop_sides}")

        def crop_frame(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            crop_pixels_x = int(width * crop_percent)
            crop_pixels_y = int(height * crop_percent)

            top = crop_pixels_y if 'top' in crop_sides else 0
            bottom = height - crop_pixels_y if 'bottom' in crop_sides else height
            left = crop_pixels_x if 'left' in crop_sides else 0
            right = width - crop_pixels_x if 'right' in crop_sides else width

            cropped_frame = frame[top:bottom, left:right]
            resized_frame = cv2.resize(cropped_frame, (width, height), interpolation=cv2.INTER_LINEAR)
            return resized_frame

        return clip.transform(crop_frame)

    def apply_rotation(self, clip: VideoFileClip) -> VideoFileClip:
        """3. 极轻微旋转（0.3-1.8度，随机顺时针/逆时针）"""
        logger.info("应用极轻微旋转...")
        params = self.consistent_params['rotation']
        angle = params['angle']
        logger.info(f"  旋转角度: {angle:.2f}°")

        def rotate_frame(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            center = (width // 2, height // 2)
            M = cv2.getRotationMatrix2D(center, angle, 1.0)
            rotated_frame = cv2.warpAffine(frame, M, (width, height), borderMode=cv2.BORDER_REPLICATE)
            return rotated_frame

        return clip.transform(rotate_frame)

    def apply_brightness_adjustment(self, clip: VideoFileClip) -> VideoFileClip:
        """4.1 亮度随机微扰动（±3%-8%）"""
        logger.info("应用亮度调整...")
        brightness_factor = self.consistent_params['color']['brightness']
        logger.info(f"  亮度因子: {brightness_factor:.3f}")

        def adjust_brightness(get_frame, t):
            frame = get_frame(t)
            frame = cv2.convertScaleAbs(frame, alpha=1.0, beta=(brightness_factor - 1.0) * 255)
            return frame

        return clip.transform(adjust_brightness)

    def apply_contrast_adjustment(self, clip: VideoFileClip) -> VideoFileClip:
        """4.2 对比度随机微扰动（±3%-8%）"""
        logger.info("应用对比度调整...")
        contrast_factor = self.consistent_params['color']['contrast']
        logger.info(f"  对比度因子: {contrast_factor:.3f}")

        def adjust_contrast(get_frame, t):
            frame = get_frame(t)
            frame = cv2.convertScaleAbs(frame, alpha=contrast_factor, beta=0)
            return frame

        return clip.transform(adjust_contrast)

    def apply_saturation_adjustment(self, clip: VideoFileClip) -> VideoFileClip:
        """4.3 饱和度随机微扰动（±3%-8%）"""
        logger.info("应用饱和度调整...")
        saturation_factor = self.consistent_params['color']['saturation']
        logger.info(f"  饱和度因子: {saturation_factor:.3f}")

        def adjust_saturation(get_frame, t):
            frame = get_frame(t)
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=saturation_factor, beta=0)
            frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)
            return frame

        return clip.transform(adjust_saturation)

    def apply_gaussian_blur(self, clip: VideoFileClip) -> VideoFileClip:
        """5.1 极轻微高斯模糊（σ=0.2-0.8）"""
        logger.info("应用高斯模糊...")
        blur_sigma = self.consistent_params['blur_sharpen']['blur_sigma']
        logger.info(f"  模糊sigma: {blur_sigma:.2f}")

        def blur_frame(get_frame, t):
            frame = get_frame(t)
            kernel_size = int(blur_sigma * 6) + 1
            if kernel_size % 2 == 0:
                kernel_size += 1
            blurred = cv2.GaussianBlur(frame, (kernel_size, kernel_size), blur_sigma)
            return blurred

        return clip.transform(blur_frame)

    def apply_sharpening(self, clip: VideoFileClip) -> VideoFileClip:
        """5.2 极轻微锐化增强"""
        logger.info("应用锐化增强...")
        sharpen_strength = self.consistent_params['blur_sharpen']['sharpen_strength']
        logger.info(f"  锐化强度: {sharpen_strength:.2f}")

        def sharpen_frame(get_frame, t):
            frame = get_frame(t)
            kernel = np.array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]]) * sharpen_strength
            sharpened = cv2.filter2D(frame, -1, kernel)
            alpha = 0.7
            result = cv2.addWeighted(frame, alpha, sharpened, 1 - alpha, 0)
            return result

        return clip.transform(sharpen_frame)

    def apply_rgb_channel_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """7. RGB通道极微小色彩偏移（各通道随机±1-3个数值）"""
        logger.info("应用RGB通道色彩偏移...")
        params = self.consistent_params['rgb_shift']
        b_shift = params['b_shift']
        g_shift = params['g_shift']
        r_shift = params['r_shift']
        logger.info(f"  RGB偏移: B={b_shift}, G={g_shift}, R={r_shift}")

        def shift_rgb(get_frame, t):
            frame = get_frame(t)
            b, g, r = cv2.split(frame)
            b = cv2.add(b, b_shift)
            g = cv2.add(g, g_shift)
            r = cv2.add(r, r_shift)
            shifted_frame = cv2.merge([b, g, r])
            return shifted_frame

        return clip.transform(shift_rgb)

    def apply_digital_noise(self, clip: VideoFileClip) -> VideoFileClip:
        """8. 加入人眼不可见的微量数字噪点"""
        logger.info("添加数字噪点...")
        noise_intensity = self.config['noise_intensity']
        logger.info(f"  噪点强度: {noise_intensity}")

        height, width = clip.size[1], clip.size[0]
        random.seed(123)
        noise_pattern = np.random.normal(0, noise_intensity * 255, (height, width, 3)).astype(np.int16)

        def add_noise(get_frame, t):
            frame = get_frame(t)
            noisy_frame = frame.astype(np.int16) + noise_pattern
            noisy_frame = np.clip(noisy_frame, 0, 255).astype(np.uint8)
            return noisy_frame

        return clip.transform(add_noise)

    def apply_vignette_effect(self, clip: VideoFileClip) -> VideoFileClip:
        """9. 极淡暗角效果（边缘亮度衰减1%-3%）"""
        logger.info("应用暗角效果...")
        vignette_strength = self.consistent_params['vignette']['strength']
        logger.info(f"  暗角强度: {vignette_strength:.3f}")

        def add_vignette(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            center_x, center_y = width // 2, height // 2
            X, Y = np.ogrid[:height, :width]
            dist_from_center = np.sqrt((X - center_y)**2 + (Y - center_x)**2)
            max_dist = np.sqrt(center_y**2 + center_x**2)
            vignette_mask = 1 - (dist_from_center / max_dist) * vignette_strength
            vignette_mask = np.clip(vignette_mask, 0, 1)
            vignette_frame = frame.copy()
            for i in range(3):
                vignette_frame[:, :, i] = frame[:, :, i] * vignette_mask
            return vignette_frame.astype(np.uint8)

        return clip.transform(add_vignette)

    def apply_temperature_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """10. 色温轻微偏移（暖色调/冷色调随机微调，±50K）"""
        logger.info("应用色温偏移...")
        is_warm = self.consistent_params['temperature']['warm']
        temp_type = "暖色调" if is_warm else "冷色调"
        logger.info(f"  色温类型: {temp_type}")

        def shift_temperature(get_frame, t):
            frame = get_frame(t)
            if is_warm:
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=1.05, beta=0)  # Red
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=0.95, beta=0)  # Blue
            else:
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=1.05, beta=0)  # Blue
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=0.95, beta=0)  # Red
            return frame

        return clip.transform(shift_temperature)

    def apply_ai_subtitle_removal(self, clip: VideoFileClip) -> VideoFileClip:
        """11. AI自动去字幕/擦除原字幕"""
        logger.info("应用AI去字幕...")

        def remove_subtitles_simple(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            subtitle_height = height // 4
            bottom_region = frame[height - subtitle_height:height, :]
            blurred_region = cv2.GaussianBlur(bottom_region, (15, 15), 3)
            alpha = 0.3
            frame[height - subtitle_height:height, :] = (
                bottom_region * alpha + blurred_region * (1 - alpha)
            ).astype(np.uint8)
            return frame

        return clip.transform(remove_subtitles_simple)

    def apply_local_object_blur(self, clip: VideoFileClip) -> VideoFileClip:
        """12. 局部物体模糊/替换（对logo、标志性物体、人脸进行极轻微马赛克处理）"""
        logger.info("应用局部物体模糊...")

        def local_blur(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]
            num_regions = random.randint(1, 3)

            for _ in range(num_regions):
                x = random.randint(0, width - 50)
                y = random.randint(0, height - 50)
                w = random.randint(30, min(100, width - x))
                h = random.randint(30, min(100, height - y))

                roi = frame[y:y+h, x:x+w]
                blurred_roi = cv2.GaussianBlur(roi, (15, 15), 5)

                mask = np.zeros((h, w), np.uint8)
                cv2.ellipse(mask, (w//2, h//2), (w//3, h//3), 0, 0, 360, 255, -1)
                mask = cv2.GaussianBlur(mask, (15, 15), 5)
                mask = mask.astype(np.float32) / 255.0

                for c in range(3):
                    frame[y:y+h, x:x+w, c] = (
                        roi[:, :, c] * (1 - mask) + blurred_roi[:, :, c] * mask
                    ).astype(np.uint8)

            return frame

        return clip.transform(local_blur)

    def apply_style_transfer(self, clip: VideoFileClip) -> VideoFileClip:
        """13. 轻微风格迁移（随机应用轻度卡通化、复古、胶片滤镜）"""
        logger.info("应用风格迁移...")

        def apply_style(get_frame, t):
            frame = get_frame(t)
            style_choice = random.choice(['cartoon', 'vintage', 'film'])

            if style_choice == 'cartoon':
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray_blur = cv2.medianBlur(gray, 7)
                edges = cv2.adaptiveThreshold(gray_blur, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
                frame = cv2.bilateralFilter(frame, 9, 300, 300)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HLS)
                frame[:, :, 1] = cv2.convertScaleAbs(frame[:, :, 1], alpha=0.8, beta=0)
                frame = cv2.cvtColor(frame, cv2.COLOR_HLS2BGR)
                edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
                frame = cv2.addWeighted(frame, 0.9, edges, 0.1, 0)

            elif style_choice == 'vintage':
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=0.9, beta=10)
                frame[:, :, 1] = cv2.convertScaleAbs(frame[:, :, 1], alpha=0.95, beta=5)
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=1.1, beta=20)
                noise = np.random.normal(0, 5, frame.shape).astype(np.int16)
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            elif style_choice == 'film':
                lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
                lab[:, :, 0] = cv2.convertScaleAbs(lab[:, :, 0], alpha=1.1, beta=0)
                lab[:, :, 1:] = cv2.convertScaleAbs(lab[:, :, 1:], alpha=1.05, beta=0)
                frame = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
                noise = np.random.normal(0, 3, frame.shape).astype(np.int16)
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

            return frame

        return clip.transform(apply_style)

    def apply_picture_in_picture_overlay(self, clip: VideoFileClip) -> VideoFileClip:
        """14. 画中画叠加（低透明度动态纹理/噪点层，混合模式设为'滤色'）"""
        logger.info("应用画中画叠加...")

        height, width = clip.size[1], clip.size[0]
        random.seed(456)
        static_texture = np.random.rand(height, width, 3).astype(np.float32)
        static_texture = np.sin(static_texture * 2 * np.pi) * 0.5 + 0.5
        static_texture = (static_texture * 255 * 0.003).astype(np.uint8)

        logger.info(f"  叠加纹理: {static_texture.shape}, 强度: 0.3%")

        def add_overlay(get_frame, t):
            frame = get_frame(t)
            alpha = 0.08
            overlay_frame = frame.astype(np.float32) + static_texture.astype(np.float32) * alpha
            overlay_frame = np.clip(overlay_frame, 0, 255).astype(np.uint8)
            return overlay_frame

        return clip.transform(add_overlay)

    def apply_all_pixel_processing(self, clip: VideoFileClip) -> VideoFileClip:
        """应用所有像素级处理"""
        logger.info("开始视频像素级深度处理...")
        processed_clip = clip

        # 应用所有处理步骤
        processed_clip = self.apply_subpixel_shift(processed_clip)
        processed_clip = self.apply_edge_cropping(processed_clip)
        processed_clip = self.apply_rotation(processed_clip)
        processed_clip = self.apply_brightness_adjustment(processed_clip)
        processed_clip = self.apply_contrast_adjustment(processed_clip)
        processed_clip = self.apply_saturation_adjustment(processed_clip)
        processed_clip = self.apply_gaussian_blur(processed_clip)
        processed_clip = self.apply_sharpening(processed_clip)
        processed_clip = self.apply_rgb_channel_shift(processed_clip)
        processed_clip = self.apply_digital_noise(processed_clip)
        processed_clip = self.apply_vignette_effect(processed_clip)
        processed_clip = self.apply_temperature_shift(processed_clip)
        processed_clip = self.apply_ai_subtitle_removal(processed_clip)
        processed_clip = self.apply_local_object_blur(processed_clip)
        processed_clip = self.apply_style_transfer(processed_clip)
        processed_clip = self.apply_picture_in_picture_overlay(processed_clip)

        logger.info("视频像素级深度处理完成")
        return processed_clip
