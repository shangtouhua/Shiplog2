# -*- coding: utf-8 -*-
"""
视频处理模块 - 实现像素级深度处理功能

包含所有视频像素级处理功能：
- 亚像素级微小位移
- 边缘裁剪
- 旋转
- 颜色调整
- 模糊和锐化
- 噪点和暗角
- 风格迁移等
"""

import cv2
import numpy as np
import random
import math
from typing import Tuple, Optional, Dict, Any
from moviepy import VideoFileClip, ImageClip
from moviepy.video.fx import Resize, Crop, Rotate
import logging

logger = logging.getLogger(__name__)


class VideoProcessor:
    """视频处理器类"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        # 为保持时间一致性，生成固定的随机种子
        self._generate_consistent_parameters()

    def _generate_consistent_parameters(self):
        """生成一致的随机参数，避免闪烁"""
        # 为每个处理步骤生成固定的随机参数
        random.seed(42)  # 固定种子确保一致性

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

    def apply_all_processing(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用所有视频处理步骤"""
        logger.info("开始视频像素级处理...")

        # 获取视频信息
        fps = video_clip.fps
        duration = video_clip.duration
        size = video_clip.size

        logger.info(f"视频信息: {size[0]}x{size[1]}, {fps}fps, {duration:.2f}s")

        # 应用各种处理效果
        processed_clip = video_clip

        # 1. 亚像素级微小位移
        processed_clip = self._apply_subpixel_shift(processed_clip)

        # 2. 轻微边缘裁剪
        processed_clip = self._apply_edge_cropping(processed_clip)

        # 3. 极轻微旋转
        processed_clip = self._apply_rotation(processed_clip)

        # 4. 颜色调整（亮度、对比度、饱和度）
        processed_clip = self._apply_color_adjustments(processed_clip)

        # 5. 高斯模糊和锐化
        processed_clip = self._apply_blur_and_sharpen(processed_clip)

        # 6. RGB通道色彩偏移
        processed_clip = self._apply_rgb_shift(processed_clip)

        # 7. 添加数字噪点
        processed_clip = self._apply_noise(processed_clip)

        # 8. 暗角效果
        processed_clip = self._apply_vignette(processed_clip)

        # 9. 色温偏移
        processed_clip = self._apply_temperature_shift(processed_clip)

        # 10. AI去字幕（简化版本）
        processed_clip = self._remove_subtitles(processed_clip)

        # 11. 局部物体模糊
        processed_clip = self._apply_local_blur(processed_clip)

        # 12. 风格迁移（简化版本）
        processed_clip = self._apply_style_transfer(processed_clip)

        # 13. 画中画叠加
        processed_clip = self._apply_overlay(processed_clip)

        return processed_clip

    def _apply_subpixel_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """应用亚像素级微小位移"""
        logger.info("应用亚像素级微小位移...")
        params = self.consistent_params['pixel_shift']
        # Use fixed direction to avoid flickering
        shift_x = params['shift_x'] * (-1 if params['shift_x'] > 0 else 1)
        shift_y = params['shift_y'] * (-1 if params['shift_y'] > 0 else 1)
        logger.info(f"  位移参数: X={shift_x:.2f}px, Y={shift_y:.2f}px")

        def shift_frame(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]

            # 创建位移矩阵
            M = np.float32([[1, 0, shift_x], [0, 1, shift_y]])

            # 应用仿射变换
            shifted_frame = cv2.warpAffine(frame, M, (width, height),
                                         borderMode=cv2.BORDER_REPLICATE)

            return shifted_frame

        return clip.transform(shift_frame)

    def _apply_edge_cropping(self, clip: VideoFileClip) -> VideoFileClip:
        """应用轻微边缘裁剪"""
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

            # 调整回原始尺寸
            resized_frame = cv2.resize(cropped_frame, (width, height),
                                     interpolation=cv2.INTER_LINEAR)

            return resized_frame

        return clip.transform(crop_frame)

    def _apply_rotation(self, clip: VideoFileClip) -> VideoFileClip:
        """应用极轻微旋转"""
        logger.info("应用极轻微旋转...")
        params = self.consistent_params['rotation']
        angle = params['angle']
        logger.info(f"  旋转角度: {angle:.2f}°")

        def rotate_frame(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]

            # 计算旋转中心
            center = (width // 2, height // 2)

            # 创建旋转矩阵
            M = cv2.getRotationMatrix2D(center, angle, 1.0)

            # 应用旋转
            rotated_frame = cv2.warpAffine(frame, M, (width, height),
                                         borderMode=cv2.BORDER_REPLICATE)

            return rotated_frame

        return clip.transform(rotate_frame)

    def _apply_color_adjustments(self, clip: VideoFileClip) -> VideoFileClip:
        """应用颜色调整（亮度、对比度、饱和度）"""
        logger.info("应用颜色调整...")
        params = self.consistent_params['color']
        brightness_factor = params['brightness']
        contrast_factor = params['contrast']
        saturation_factor = params['saturation']
        logger.info(f"  亮度: {brightness_factor:.3f}, 对比度: {contrast_factor:.3f}, 饱和度: {saturation_factor:.3f}")

        def adjust_colors(get_frame, t):
            frame = get_frame(t)

            # 调整亮度
            frame = cv2.convertScaleAbs(frame, alpha=1.0, beta=(brightness_factor - 1.0) * 255)

            # 调整对比度
            frame = cv2.convertScaleAbs(frame, alpha=contrast_factor, beta=0)

            # 调整饱和度
            hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
            hsv[:, :, 1] = cv2.convertScaleAbs(hsv[:, :, 1], alpha=saturation_factor, beta=0)
            frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

            return frame

        return clip.transform(adjust_colors)

    def _apply_blur_and_sharpen(self, clip: VideoFileClip) -> VideoFileClip:
        """应用高斯模糊和锐化"""
        logger.info("应用高斯模糊和锐化...")
        params = self.consistent_params['blur_sharpen']
        blur_sigma = params['blur_sigma']
        sharpen_strength = params['sharpen_strength']
        logger.info(f"  模糊sigma: {blur_sigma:.2f}, 锐化强度: {sharpen_strength:.2f}")

        def blur_sharpen_frame(get_frame, t):
            frame = get_frame(t)

            # 应用轻微高斯模糊
            kernel_size = int(blur_sigma * 6) + 1
            if kernel_size % 2 == 0:
                kernel_size += 1

            blurred = cv2.GaussianBlur(frame, (kernel_size, kernel_size), blur_sigma)

            # 应用锐化
            kernel = np.array([[-1, -1, -1],
                             [-1, 9, -1],
                             [-1, -1, -1]]) * sharpen_strength

            sharpened = cv2.filter2D(blurred, -1, kernel)

            # 混合原始帧和锐化帧
            alpha = 0.7
            result = cv2.addWeighted(frame, alpha, sharpened, 1 - alpha, 0)

            return result

        return clip.transform(blur_sharpen_frame)

    def _apply_rgb_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """应用RGB通道色彩偏移"""
        logger.info("应用RGB通道色彩偏移...")
        params = self.consistent_params['rgb_shift']
        b_shift = params['b_shift']
        g_shift = params['g_shift']
        r_shift = params['r_shift']
        logger.info(f"  RGB偏移: B={b_shift}, G={g_shift}, R={r_shift}")

        def shift_rgb(get_frame, t):
            frame = get_frame(t)

            # 分离通道
            b, g, r = cv2.split(frame)

            # 应用偏移
            b = cv2.add(b, b_shift)
            g = cv2.add(g, g_shift)
            r = cv2.add(r, r_shift)

            # 合并通道
            shifted_frame = cv2.merge([b, g, r])

            return shifted_frame

        return clip.transform(shift_rgb)

    def _apply_noise(self, clip: VideoFileClip) -> VideoFileClip:
        """添加数字噪点"""
        logger.info("添加数字噪点...")
        noise_intensity = self.config['noise_intensity']
        logger.info(f"  噪点强度: {noise_intensity}")

        # 预生成噪声模式以避免闪烁
        height, width = clip.size[1], clip.size[0]
        random.seed(123)  # 固定种子
        noise_pattern = np.random.normal(0, noise_intensity * 255, (height, width, 3)).astype(np.int16)

        def add_noise(get_frame, t):
            frame = get_frame(t)

            # 添加预生成的噪声
            noisy_frame = frame.astype(np.int16) + noise_pattern
            noisy_frame = np.clip(noisy_frame, 0, 255).astype(np.uint8)

            return noisy_frame

        return clip.transform(add_noise)

    def _apply_vignette(self, clip: VideoFileClip) -> VideoFileClip:
        """应用暗角效果"""
        logger.info("应用暗角效果...")
        params = self.consistent_params['vignette']
        vignette_strength = params['strength']
        logger.info(f"  暗角强度: {vignette_strength:.3f}")

        def add_vignette(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]

            # 创建暗角遮罩
            center_x, center_y = width // 2, height // 2
            X, Y = np.ogrid[:height, :width]

            # 计算距离中心的距离
            dist_from_center = np.sqrt((X - center_y)**2 + (Y - center_x)**2)
            max_dist = np.sqrt(center_y**2 + center_x**2)

            # 创建渐变遮罩
            vignette_mask = 1 - (dist_from_center / max_dist) * vignette_strength
            vignette_mask = np.clip(vignette_mask, 0, 1)

            # 应用暗角
            vignette_frame = frame.copy()
            for i in range(3):
                vignette_frame[:, :, i] = frame[:, :, i] * vignette_mask

            return vignette_frame.astype(np.uint8)

        return clip.transform(add_vignette)

    def _apply_temperature_shift(self, clip: VideoFileClip) -> VideoFileClip:
        """应用色温偏移"""
        logger.info("应用色温偏移...")
        params = self.consistent_params['temperature']
        is_warm = params['warm']
        temp_type = "暖色调" if is_warm else "冷色调"
        logger.info(f"  色温类型: {temp_type}")

        def shift_temperature(get_frame, t):
            frame = get_frame(t)

            if is_warm:
                # 暖色调（增加红色，减少蓝色）
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=1.05, beta=0)  # Red
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=0.95, beta=0)  # Blue
            else:
                # 冷色调（增加蓝色，减少红色）
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=1.05, beta=0)  # Blue
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=0.95, beta=0)  # Red

            return frame

        return clip.transform(shift_temperature)

    def _remove_subtitles(self, clip: VideoFileClip) -> VideoFileClip:
        """AI去字幕（简化版本）"""
        def remove_subtitles_simple(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]

            # 简单的底部区域检测和模糊（假设字幕在底部1/4区域）
            subtitle_height = height // 4
            bottom_region = frame[height - subtitle_height:height, :]

            # 对底部区域进行轻微模糊
            blurred_region = cv2.GaussianBlur(bottom_region, (15, 15), 3)

            # 混合原始区域和模糊区域
            alpha = 0.3
            frame[height - subtitle_height:height, :] = (
                bottom_region * alpha + blurred_region * (1 - alpha)
            ).astype(np.uint8)

            return frame

        return clip.transform(remove_subtitles_simple)

    def _apply_local_blur(self, clip: VideoFileClip) -> VideoFileClip:
        """局部物体模糊"""
        def local_blur(get_frame, t):
            frame = get_frame(t)
            height, width = frame.shape[:2]

            # 随机选择几个区域进行模糊
            num_regions = random.randint(1, 3)

            for _ in range(num_regions):
                # 随机选择模糊区域
                x = random.randint(0, width - 50)
                y = random.randint(0, height - 50)
                w = random.randint(30, min(100, width - x))
                h = random.randint(30, min(100, height - y))

                # 对选定区域进行模糊
                roi = frame[y:y+h, x:x+w]
                blurred_roi = cv2.GaussianBlur(roi, (15, 15), 5)

                # 使用渐变遮罩混合
                mask = np.zeros((h, w), np.uint8)
                cv2.ellipse(mask, (w//2, h//2), (w//3, h//3), 0, 0, 360, 255, -1)
                mask = cv2.GaussianBlur(mask, (15, 15), 5)
                mask = mask.astype(np.float32) / 255.0

                # 混合原始和模糊区域
                for c in range(3):
                    frame[y:y+h, x:x+w, c] = (
                        roi[:, :, c] * (1 - mask) + blurred_roi[:, :, c] * mask
                    ).astype(np.uint8)

            return frame

        return clip.transform(local_blur)

    def _apply_style_transfer(self, clip: VideoFileClip) -> VideoFileClip:
        """风格迁移（简化版本）"""
        def apply_style(get_frame, t):
            frame = get_frame(t)

            # 随机选择一种风格效果
            style_choice = random.choice(['cartoon', 'vintage', 'film'])

            if style_choice == 'cartoon':
                # 卡通化效果
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray_blur = cv2.medianBlur(gray, 7)
                edges = cv2.adaptiveThreshold(gray_blur, 255,
                                            cv2.ADAPTIVE_THRESH_MEAN_C,
                                            cv2.THRESH_BINARY, 9, 9)

                # 颜色量化
                frame = cv2.bilateralFilter(frame, 9, 300, 300)
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2HLS)
                frame[:, :, 1] = cv2.convertScaleAbs(frame[:, :, 1], alpha=0.8, beta=0)
                frame = cv2.cvtColor(frame, cv2.COLOR_HLS2BGR)

                # 叠加边缘
                edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
                frame = cv2.addWeighted(frame, 0.9, edges, 0.1, 0)

            elif style_choice == 'vintage':
                # 复古效果
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

                # 增加暖色调
                frame[:, :, 0] = cv2.convertScaleAbs(frame[:, :, 0], alpha=0.9, beta=10)  # Blue
                frame[:, :, 1] = cv2.convertScaleAbs(frame[:, :, 1], alpha=0.95, beta=5)  # Green
                frame[:, :, 2] = cv2.convertScaleAbs(frame[:, :, 2], alpha=1.1, beta=20)  # Red

                # 添加轻微噪点
                noise = np.random.normal(0, 5, frame.shape).astype(np.int16)
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

            elif style_choice == 'film':
                # 胶片效果
                # 增加对比度和饱和度
                lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
                lab[:, :, 0] = cv2.convertScaleAbs(lab[:, :, 0], alpha=1.1, beta=0)
                lab[:, :, 1:] = cv2.convertScaleAbs(lab[:, :, 1:], alpha=1.05, beta=0)
                frame = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

                # 添加轻微的颗粒感
                noise = np.random.normal(0, 3, frame.shape).astype(np.int16)
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

            return frame

        return clip.transform(apply_style)

    def _apply_overlay(self, clip: VideoFileClip) -> VideoFileClip:
        """画中画叠加"""
        logger.info("应用画中画叠加...")

        # 预生成静态纹理以避免闪烁
        height, width = clip.size[1], clip.size[0]
        random.seed(456)  # 固定种子
        static_texture = np.random.rand(height, width, 3).astype(np.float32)
        static_texture = np.sin(static_texture * 2 * np.pi) * 0.5 + 0.5
        static_texture = (static_texture * 255 * 0.003).astype(np.uint8)  # 更低强度

        logger.info(f"  叠加纹理: {static_texture.shape}, 强度: 0.3%")

        def add_overlay(get_frame, t):
            frame = get_frame(t)

            # 使用预生成的静态纹理，避免闪烁
            alpha = 0.08  # 混合系数
            overlay_frame = frame.astype(np.float32) + static_texture.astype(np.float32) * alpha
            overlay_frame = np.clip(overlay_frame, 0, 255).astype(np.uint8)

            return overlay_frame

        return clip.transform(add_overlay)
