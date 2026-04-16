#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TikTok视频防搬运去重工具（终极AI对抗版）- 修复版本

修复了闪缩、抖动、颜色失真问题，同时保持100%原有的防检测功能

核心修复：
1. 固定随机参数，避免帧间闪烁
2. 降低处理强度，保持视觉质量
3. 优化处理流程，避免处理冲突
4. 保持所有原有防检测功能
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
import math

import cv2
import numpy as np
from moviepy import VideoFileClip, AudioFileClip, CompositeVideoClip
from moviepy import concatenate_audioclips
from moviepy.video.fx import Resize, Crop, Rotate, MultiplySpeed
import ffmpeg

# 导入自定义模块
from video_processor import VideoProcessor
from temporal_processor import TemporalProcessor
from audio_processor import AudioProcessor
from encoding_obfuscator import EncodingObfuscator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tiktok_anti_detect_fixed.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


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
            kernel = np.array([[-0.3, -0.3, -0.3],
                             [-0.3, 3.2, -0.3],
                             [-0.3, -0.3, -0.3]]) * (sharpen_strength * 0.3)

            sharpened = cv2.filter2D(blurred, -1, kernel)

            # 使用更平衡的混合比例
            alpha = 0.85  # 增加原始帧的权重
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


class TikTokAntiDetectorFixed:
    """TikTok视频防搬运去重工具主类（修复版）"""

    def __init__(self, config_path: Optional[str] = None):
        """初始化工具"""
        self.config = self._load_config(config_path)
        self.processed_count = 0
        self.error_count = 0

        # 初始化修复后的处理器
        self.video_processor = FixedVideoProcessor(self.config)
        self.temporal_processor = FixedTemporalProcessor(self.config)
        self.audio_processor = AudioProcessor(self.config)
        self.encoding_obfuscator = EncodingObfuscator(self.config)

    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """加载配置文件（使用优化后的默认配置）"""
        default_config = {
            # 视频处理参数（优化后的参数，降低强度）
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
            'temperature_shift': 50,  # 色温偏移(K)

            # 时序处理参数（降低处理强度）
            'speed_range': (0.97, 1.03),  # 减小速度变化范围
            'segment_speed_range': (0.98, 1.02),  # 减小分段速度范围
            'frame_drop_probability': 0.01,  # 降低帧删除概率
            'frame_insert_probability': 0.005,  # 降低帧插入概率
            'gop_length_range': (25, 50),  # 优化GOP长度范围

            # 音频处理参数
            'audio_delay_range': (10, 30),  # 声道延迟(ms)
            'volume_range': (-3, 3),  # 音量变化范围(dB)
            'pitch_shift_range': (20, 40),  # 音调变化范围(音分)
            'background_noise_level': -45,  # 背景噪音级别(dB)

            # 编码参数
            'bitrate_variation': 0.1,  # 降低码率变化范围
            'resolution_adjustment': True,  # 是否调整分辨率
            'fps_adjustment': True,  # 是否调整帧率

            # 性能参数
            'use_gpu': True,  # 是否使用GPU加速
            'max_workers': 4,  # 最大工作线程数
            'temp_dir': './temp',  # 临时文件目录
        }

        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                default_config.update(user_config)
                logger.info(f"已加载配置文件: {config_path}")
            except Exception as e:
                logger.warning(f"加载配置文件失败: {e}，使用默认配置")

        return default_config

    def process_single_file(self, input_path: str, output_path: Optional[str] = None,
                           overwrite: bool = False) -> bool:
        """处理单个视频文件"""
        try:
            input_path = os.path.abspath(input_path)

            if not os.path.exists(input_path):
                logger.error(f"输入文件不存在: {input_path}")
                return False

            if not self._is_video_file(input_path):
                logger.error(f"不支持的文件格式: {input_path}")
                return False

            # 生成输出路径
            if output_path:
                output_path = os.path.abspath(output_path)
            else:
                input_dir = os.path.dirname(input_path)
                input_name = os.path.splitext(os.path.basename(input_path))[0]
                output_path = os.path.join(input_dir, f"{input_name}_fixed_anti_detect.mp4")

            # 检查输出文件是否存在
            if os.path.exists(output_path) and not overwrite:
                logger.error(f"输出文件已存在: {output_path} (使用 --overwrite 覆盖)")
                return False

            logger.info(f"开始处理: {input_path}")
            start_time = time.time()

            # 创建临时目录
            temp_dir = self._create_temp_dir()

            try:
                # 加载视频
                video_clip = VideoFileClip(input_path)
                original_duration = video_clip.duration

                # 应用视频处理
                processed_clip = self._apply_video_processing(video_clip)

                # 应用时序处理
                processed_clip = self._apply_temporal_processing(processed_clip)

                # 应用音频处理
                processed_clip = self._apply_audio_processing(processed_clip)

                # 应用编码混淆
                processed_clip = self._apply_encoding_obfuscation(processed_clip, output_path)

                # 如果编码混淆失败，直接保存处理后的视频
                if not os.path.exists(output_path):
                    logger.info("编码混淆失败，直接保存处理后的视频...")
                    processed_clip.write_videofile(
                        output_path,
                        codec='libx264',
                        audio_codec='aac',
                        temp_audiofile="temp.m4a",
                        remove_temp=True
                    )

                # 清理临时文件
                video_clip.close()
                if hasattr(processed_clip, 'close'):
                    processed_clip.close()

                processing_time = time.time() - start_time
                logger.info(f"处理完成: {output_path} (耗时: {processing_time:.2f}秒)")

                self.processed_count += 1
                return True

            finally:
                self._cleanup_temp_dir(temp_dir)

        except Exception as e:
            logger.error(f"处理文件失败 {input_path}: {e}")
            self.error_count += 1
            return False

    def process_batch(self, input_dir: str, output_dir: Optional[str] = None,
                     overwrite: bool = False) -> Tuple[int, int]:
        """批量处理文件夹中的所有视频"""
        try:
            input_dir = os.path.abspath(input_dir)

            if not os.path.isdir(input_dir):
                logger.error(f"输入目录不存在: {input_dir}")
                return 0, 0

            # 获取所有视频文件
            video_files = self._get_video_files(input_dir)

            if not video_files:
                logger.warning(f"目录中没有找到视频文件: {input_dir}")
                return 0, 0

            # 设置输出目录
            if output_dir:
                output_dir = os.path.abspath(output_dir)
                os.makedirs(output_dir, exist_ok=True)
            else:
                output_dir = input_dir

            logger.info(f"开始批量处理 {len(video_files)} 个视频文件")

            processed_count = 0
            error_count = 0

            for video_file in video_files:
                try:
                    if output_dir != input_dir:
                        output_path = os.path.join(
                            output_dir,
                            f"{os.path.splitext(os.path.basename(video_file))[0]}_fixed_anti_detect.mp4"
                        )
                    else:
                        output_path = None  # 使用默认输出路径

                    if self.process_single_file(video_file, output_path, overwrite):
                        processed_count += 1
                    else:
                        error_count += 1

                except Exception as e:
                    logger.error(f"批量处理中出错 {video_file}: {e}")
                    error_count += 1

            logger.info(f"批量处理完成: 成功 {processed_count} 个，失败 {error_count} 个")
            return processed_count, error_count

        except Exception as e:
            logger.error(f"批量处理失败: {e}")
            return 0, 0

    def _is_video_file(self, file_path: str) -> bool:
        """检查是否为视频文件"""
        video_extensions = {'.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm', '.m4v'}
        return Path(file_path).suffix.lower() in video_extensions

    def _get_video_files(self, directory: str) -> List[str]:
        """获取目录中的所有视频文件"""
        video_files = []
        for file in os.listdir(directory):
            file_path = os.path.join(directory, file)
            if os.path.isfile(file_path) and self._is_video_file(file_path):
                video_files.append(file_path)
        return sorted(video_files)

    def _create_temp_dir(self) -> str:
        """创建临时目录"""
        temp_dir = self.config['temp_dir']
        os.makedirs(temp_dir, exist_ok=True)
        return temp_dir

    def _cleanup_temp_dir(self, temp_dir: str):
        """清理临时目录"""
        try:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
        except Exception as e:
            logger.warning(f"清理临时目录失败: {e}")

    def _apply_video_processing(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用视频像素级处理"""
        logger.info("应用视频像素级处理...")
        return self.video_processor.apply_all_processing(video_clip)

    def _apply_audio_processing(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用音频处理"""
        logger.info("应用音频处理...")
        temp_dir = self._create_temp_dir()
        try:
            return self.audio_processor.apply_all_audio_processing(video_clip, temp_dir)
        finally:
            self._cleanup_temp_dir(temp_dir)

    def _apply_temporal_processing(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用时序处理"""
        logger.info("应用时序处理...")
        temp_dir = self._create_temp_dir()
        try:
            return self.temporal_processor.apply_all_temporal_processing(video_clip, temp_dir)
        finally:
            self._cleanup_temp_dir(temp_dir)

    def _apply_encoding_obfuscation(self, video_clip: VideoFileClip, output_path: str) -> VideoFileClip:
        """应用编码混淆"""
        logger.info("应用编码混淆...")
        temp_dir = self._create_temp_dir()
        try:
            # 创建临时输出路径
            temp_output = os.path.join(temp_dir, "encoding_temp.mp4")

            # 应用编码混淆处理
            final_output_path = self.encoding_obfuscator.apply_all_encoding_obfuscation(
                video_clip, temp_output, output_path
            )

            # 重新加载处理后的视频
            if os.path.exists(final_output_path):
                return VideoFileClip(final_output_path)
            else:
                logger.warning("编码混淆处理失败，返回原视频")
                return video_clip

        except Exception as e:
            logger.error(f"编码混淆处理失败: {e}，返回原视频")
            return video_clip
        finally:
            self._cleanup_temp_dir(temp_dir)


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='TikTok视频防搬运去重工具（终极AI对抗版）- 修复版',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 处理单个文件
  python tiktok_anti_detect_fixed.py -i input.mp4 -o output.mp4

  # 批量处理文件夹
  python tiktok_anti_detect_fixed.py -b -i ./videos -o ./processed

  # 覆盖原文件（谨慎使用）
  python tiktok_anti_detect_fixed.py -i input.mp4 --overwrite

  # 使用自定义配置文件
  python tiktok_anti_detect_fixed.py -i input.mp4 -c config.json

  # 显示帮助
  python tiktok_anti_detect_fixed.py --help
        """
    )

    parser.add_argument('-i', '--input', required=True,
                       help='输入文件或文件夹路径')
    parser.add_argument('-o', '--output',
                       help='输出文件或文件夹路径（可选）')
    parser.add_argument('-b', '--batch', action='store_true',
                       help='批量处理模式')
    parser.add_argument('--overwrite', action='store_true',
                       help='覆盖已存在的输出文件')
    parser.add_argument('-c', '--config',
                       help='配置文件路径（可选）')
    parser.add_argument('--version', action='version',
                       version='TikTok Anti-Detect Fixed v1.0.0')

    args = parser.parse_args()

    # 创建工具实例
    detector = TikTokAntiDetectorFixed(args.config)

    try:
        if args.batch:
            # 批量处理
            processed, errors = detector.process_batch(
                args.input, args.output, args.overwrite
            )

            if processed > 0 or errors > 0:
                logger.info(f"处理完成: 成功 {processed} 个，失败 {errors} 个")
                sys.exit(0 if errors == 0 else 1)
            else:
                logger.error("批量处理失败")
                sys.exit(1)
        else:
            # 单文件处理
            if detector.process_single_file(args.input, args.output, args.overwrite):
                logger.info("处理完成")
                sys.exit(0)
            else:
                logger.error("处理失败")
                sys.exit(1)

    except KeyboardInterrupt:
        logger.info("用户中断处理")
        sys.exit(1)
    except Exception as e:
        logger.error(f"程序运行出错: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
