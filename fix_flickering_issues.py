#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复视频处理中的闪缩、抖动、颜色失真问题

主要问题分析：
1. temporal_processor.py 中的函数仍然使用每帧随机性，导致闪烁
2. 某些处理步骤之间存在冲突，导致画面不稳定
3. 颜色处理流程不够优化，导致颜色失真
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from video_processor import VideoProcessor
from temporal_processor import TemporalProcessor
from audio_processor import AudioProcessor, logger
from encoding_obfuscator import EncodingObfuscator
from moviepy import VideoFileClip
import numpy as np
import random
import cv2
from typing import Dict, Any


class FixedVideoProcessor(VideoProcessor):
    """修复后的视频处理器，解决闪烁问题"""

    def _apply_blur_and_sharpen(self, clip: VideoFileClip) -> VideoFileClip:
        """修复模糊和锐化处理，避免过度处理导致闪烁"""
        logger.info("应用优化的模糊和锐化处理...")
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

            # 应用优化的锐化，避免过度锐化
            kernel = np.array([[-0.5, -0.5, -0.5],
                             [-0.5, 5.0, -0.5],
                             [-0.5, -0.5, -0.5]]) * (sharpen_strength * 0.5)

            sharpened = cv2.filter2D(blurred, -1, kernel)

            # 使用更平衡的混合比例
            alpha = 0.8  # 增加原始帧的权重
            result = cv2.addWeighted(frame, alpha, sharpened, 1 - alpha, 0)

            return result

        return clip.transform(blur_sharpen_frame)

    def _apply_color_adjustments(self, clip: VideoFileClip) -> VideoFileClip:
        """优化颜色调整，避免过度调整导致失真"""
        logger.info("应用优化的颜色调整...")
        params = self.consistent_params['color']
        brightness_factor = params['brightness']
        contrast_factor = params['contrast']
        saturation_factor = params['saturation']
        logger.info(f"  亮度: {brightness_factor:.3f}, 对比度: {contrast_factor:.3f}, 饱和度: {saturation_factor:.3f}")

        def adjust_colors(get_frame, t):
            frame = get_frame(t)

            # 使用更平滑的颜色调整方法
            # 转换为浮点数进行计算
            frame_float = frame.astype(np.float32) / 255.0

            # 调整亮度（更温和的方式）
            if abs(brightness_factor - 1.0) > 0.001:
                frame_float = frame_float * brightness_factor

            # 调整对比度（使用gamma校正）
            if abs(contrast_factor - 1.0) > 0.001:
                frame_float = np.power(frame_float, 1.0 / max(contrast_factor, 0.1))

            # 转换回0-255范围
            frame = np.clip(frame_float * 255, 0, 255).astype(np.uint8)

            # 调整饱和度（在HSV空间中进行）
            if abs(saturation_factor - 1.0) > 0.001:
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                hsv_float = hsv.astype(np.float32)
                hsv_float[:, :, 1] = hsv_float[:, :, 1] * saturation_factor
                hsv_float[:, :, 1] = np.clip(hsv_float[:, :, 1], 0, 255)
                hsv = hsv_float.astype(np.uint8)
                frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

            return frame

        return clip.transform(adjust_colors)

    def _apply_local_blur(self, clip: VideoFileClip) -> VideoFileClip:
        """修复局部模糊，避免随机性导致闪烁"""
        logger.info("应用优化的局部模糊...")

        # 预生成固定的模糊区域，避免每帧随机
        height, width = clip.size[1], clip.size[0]
        random.seed(789)  # 固定种子

        # 生成3-5个固定的模糊区域
        num_regions = random.randint(3, 5)
        blur_regions = []

        for _ in range(num_regions):
            x = random.randint(0, width - 50)
            y = random.randint(0, height - 50)
            w = random.randint(30, min(80, width - x))
            h = random.randint(30, min(80, height - y))
            blur_regions.append((x, y, w, h))

        def local_blur(get_frame, t):
            frame = get_frame(t)

            # 对预生成的固定区域进行模糊
            for x, y, w, h in blur_regions:
                # 对选定区域进行模糊
                roi = frame[y:y+h, x:x+w]
                if roi.size > 0:  # 确保区域有效
                    blurred_roi = cv2.GaussianBlur(roi, (15, 15), 3)

                    # 使用渐变遮罩混合
                    mask = np.zeros((h, w), np.uint8)
                    cv2.ellipse(mask, (w//2, h//2), (w//3, h//3), 0, 0, 360, 255, -1)
                    mask = cv2.GaussianBlur(mask, (15, 15), 3)
                    mask = mask.astype(np.float32) / 255.0

                    # 混合原始和模糊区域
                    for c in range(3):
                        frame[y:y+h, x:x+w, c] = (
                            roi[:, :, c] * (1 - mask) + blurred_roi[:, :, c] * mask
                        ).astype(np.uint8)

            return frame

        return clip.transform(local_blur)

    def _apply_style_transfer(self, clip: VideoFileClip) -> VideoFileClip:
        """修复风格迁移，避免每帧随机选择导致闪烁"""
        logger.info("应用优化的风格迁移...")

        # 固定选择一种风格，避免闪烁
        random.seed(321)
        style_choice = random.choice(['cartoon', 'vintage', 'film'])
        logger.info(f"  选择风格: {style_choice}")

        def apply_style(get_frame, t):
            frame = get_frame(t)

            if style_choice == 'cartoon':
                # 简化的卡通化效果
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                gray_blur = cv2.medianBlur(gray, 5)  # 减小模糊半径
                edges = cv2.adaptiveThreshold(gray_blur, 255,
                                            cv2.ADAPTIVE_THRESH_MEAN_C,
                                            cv2.THRESH_BINARY, 7, 5)  # 减小参数

                # 简化的颜色量化
                frame = cv2.bilateralFilter(frame, 7, 200, 200)  # 减小参数

                # 叠加边缘（降低强度）
                edges = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
                frame = cv2.addWeighted(frame, 0.95, edges, 0.05, 0)  # 降低边缘权重

            elif style_choice == 'vintage':
                # 简化的复古效果
                # 增加暖色调（更温和的调整）
                frame = frame.astype(np.float32)
                frame[:, :, 0] = frame[:, :, 0] * 0.95  # Blue
                frame[:, :, 1] = frame[:, :, 1] * 0.98  # Green
                frame[:, :, 2] = frame[:, :, 2] * 1.05  # Red

                # 添加轻微的噪点（降低强度）
                noise = np.random.normal(0, 2, frame.shape).astype(np.int16)  # 减小噪声强度
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

            elif style_choice == 'film':
                # 简化的胶片效果
                # 增加对比度和饱和度（更温和）
                lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB)
                lab[:, :, 0] = cv2.convertScaleAbs(lab[:, :, 0], alpha=1.05, beta=0)  # 减小对比度增强
                lab[:, :, 1:] = cv2.convertScaleAbs(lab[:, :, 1:], alpha=1.02, beta=0)  # 减小饱和度增强
                frame = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)

                # 添加轻微的颗粒感（降低强度）
                noise = np.random.normal(0, 1.5, frame.shape).astype(np.int16)  # 减小噪声强度
                frame = np.clip(frame.astype(np.int16) + noise, 0, 255).astype(np.uint8)

            return frame

        return clip.transform(apply_style)


class FixedTemporalProcessor(TemporalProcessor):
    """修复后的时序处理器，解决抖动问题"""

    def _apply_frame_dropping(self, clip: VideoFileClip) -> VideoFileClip:
        """优化帧删除，避免过度删除导致抖动"""
        drop_probability = min(self.config['frame_drop_probability'], 0.01)  # 降低删除概率
        logger.info(f"应用优化的帧删除: 概率={drop_probability*100:.1f}%")

        def drop_frames(get_frame, t):
            # 降低随机性，只在特定时间点删除帧
            frame_idx = int(t * clip.fps)

            # 只在特定间隔删除帧，避免连续删除
            if frame_idx % 30 == 0 and random.random() < drop_probability:
                # 返回前一帧
                prev_t = max(0, t - 1/clip.fps)
                return get_frame(prev_t)
            return get_frame(t)

        return clip.transform(drop_frames)

    def _apply_frame_insertion(self, clip: VideoFileClip) -> VideoFileClip:
        """优化帧插入，避免黑帧导致闪烁"""
        insert_probability = min(self.config['frame_insert_probability'], 0.005)  # 降低插入概率
        logger.info(f"应用优化的帧插入: 概率={insert_probability*100:.1f}%")

        def insert_frames(get_frame, t):
            frame_idx = int(t * clip.fps)

            # 只在特定间隔插入帧，避免连续插入
            if frame_idx % 60 == 0 and random.random() < insert_probability:
                # 只插入重复帧，避免黑帧
                prev_t = max(0, t - 1/clip.fps)
                return get_frame(prev_t)
            return get_frame(t)

        return clip.transform(insert_frames)

    def apply_chroma_jittering(self, clip: VideoFileClip) -> VideoFileClip:
        """优化色度抖动，避免过度抖动导致颜色失真"""
        logger.info("应用优化的色度抖动...")

        # 预生成固定的抖动参数，避免每帧随机
        random.seed(654)
        u_shift = random.randint(-1, 1)
        v_shift = random.randint(-1, 1)
        logger.info(f"  固定UV抖动: U={u_shift}, V={v_shift}")

        def jitter_chroma(get_frame, t):
            frame = get_frame(t)

            # 转换为YUV色彩空间
            yuv = cv2.cvtColor(frame, cv2.COLOR_BGR2YUV)

            # 应用固定的抖动参数
            yuv[:, :, 1] = cv2.convertScaleAbs(yuv[:, :, 1], alpha=1.0, beta=u_shift)  # U
            yuv[:, :, 2] = cv2.convertScaleAbs(yuv[:, :, 2], alpha=1.0, beta=v_shift)  # V

            # 转换回BGR
            jittered_frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

            return jittered_frame

        return clip.transform(jitter_chroma)

    def apply_luminance_fluctuation(self, clip: VideoFileClip) -> VideoFileClip:
        """优化亮度波动，避免过度波动导致闪烁"""
        logger.info("应用优化的亮度波动...")

        # 预生成固定的波动参数
        random.seed(987)
        frequency = random.uniform(0.1, 0.5)  # 降低频率范围
        amplitude = random.uniform(0.002, 0.005)  # 降低幅度
        logger.info(f"  亮度波动: 频率={frequency:.2f}Hz, 幅度={amplitude:.4f}")

        def fluctuate_luminance(get_frame, t):
            frame = get_frame(t)

            # 计算当前时间的波动值
            fluctuation = amplitude * math.sin(2 * math.pi * frequency * t)

            # 应用亮度波动（更温和的方式）
            fluctuation_frame = frame.astype(np.float32)
            fluctuation_frame = fluctuation_frame * (1 + fluctuation)
            fluctuation_frame = np.clip(fluctuation_frame, 0, 255).astype(np.uint8)

            return fluctuation_frame

        return clip.transform(fluctuate_luminance)

    def apply_pixel_format_perturbation(self, clip: VideoFileClip) -> VideoFileClip:
        """优化像素格式扰动，避免过度扰动导致失真"""
        logger.info("应用优化的像素格式扰动...")

        # 预生成固定的扰动参数
        random.seed(123)
        y_offset = random.uniform(-0.005, 0.005)  # 减小扰动范围
        u_offset = random.uniform(-0.005, 0.005)
        v_offset = random.uniform(-0.005, 0.005)
        logger.info(f"  像素扰动: Y={y_offset:.4f}, U={u_offset:.4f}, V={v_offset:.4f}")

        def perturb_pixel_format(get_frame, t):
            frame = get_frame(t)

            # 转换为YUV
            yuv = cv2.cvtColor(frame, cv2.COLOR_BGR2YUV)

            # 应用固定的扰动参数
            yuv[:, :, 0] = cv2.convertScaleAbs(yuv[:, :, 0], alpha=1.0, beta=y_offset * 255)
            yuv[:, :, 1] = cv2.convertScaleAbs(yuv[:, :, 1], alpha=1.0, beta=u_offset * 255)
            yuv[:, :, 2] = cv2.convertScaleAbs(yuv[:, :, 2], alpha=1.0, beta=v_offset * 255)

            # 转换回BGR
            perturbed_frame = cv2.cvtColor(yuv, cv2.COLOR_YUV2BGR)

            return perturbed_frame

        return clip.transform(perturb_pixel_format)


def test_fixed_processing(input_video_path, output_video_path):
    """测试修复后的处理流程"""
    from tiktok_anti_detect import TikTokAntiDetector

    # 创建配置
    config = {
        # 视频处理参数（调整参数范围，降低强度）
        'pixel_shift_range': (0.3, 1.0),  # 减小位移范围
        'crop_percentage_range': (0.01, 0.02),  # 减小裁剪范围
        'rotation_range': (0.3, 1.2),  # 减小旋转范围
        'brightness_range': (-0.05, 0.05),  # 减小亮度调整范围
        'contrast_range': (-0.03, 0.03),  # 减小对比度调整范围
        'saturation_range': (-0.04, 0.04),  # 减小饱和度调整范围
        'gaussian_blur_sigma': (0.2, 0.6),  # 减小模糊强度
        'sharpen_strength': (0.1, 0.2),  # 减小锐化强度
        'color_shift_range': (-2, 2),  # 减小RGB通道偏移
        'noise_intensity': 0.0005,  # 降低噪点强度
        'vignette_strength': (0.01, 0.02),  # 减小暗角强度

        # 时序处理参数（降低处理强度）
        'speed_range': (0.97, 1.03),  # 减小速度变化范围
        'segment_speed_range': (0.98, 1.02),  # 减小分段速度范围
        'frame_drop_probability': 0.01,  # 降低帧删除概率
        'frame_insert_probability': 0.005,  # 降低帧插入概率

        # 其他参数保持不变
        'temperature_shift': 50,
        'gop_length_range': (25, 50),
        'audio_delay_range': (10, 30),
        'volume_range': (-3, 3),
        'pitch_shift_range': (20, 40),
        'background_noise_level': -45,
        'bitrate_variation': 0.1,
        'resolution_adjustment': True,
        'fps_adjustment': True,
        'use_gpu': True,
        'max_workers': 4,
        'temp_dir': './temp',
    }

    # 创建修复后的处理器
    video_processor = FixedVideoProcessor(config)
    temporal_processor = FixedTemporalProcessor(config)

    # 加载视频
    video_clip = VideoFileClip(input_video_path)

    # 应用修复后的处理
    print("应用修复后的视频处理...")
    processed_clip = video_processor.apply_all_processing(video_clip)

    print("应用修复后的时序处理...")
    processed_clip = temporal_processor.apply_all_temporal_processing(processed_clip, './temp')

    # 保存结果
    print(f"保存处理后的视频到: {output_video_path}")
    processed_clip.write_videofile(
        output_video_path,
        codec='libx264',
        audio_codec='aac',
        temp_audiofile="temp.m4a",
        remove_temp=True
    )

    # 清理
    video_clip.close()
    processed_clip.close()


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("用法: python fix_flickering_issues.py <输入视频> <输出视频>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    test_fixed_processing(input_path, output_path)