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

# 导入重构后的模块
from refactored_main import VideoPixelProcessor
from temporal_processor_refactored import TemporalProcessor
from audio_processor_refactored import AudioProcessor
from encoding_obfuscator_refactored import EncodingObfuscator
from hidden_feature_destroyer import HiddenFeatureDestroyer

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


class TikTokAntiDetectorRefactored:
    """TikTok视频防搬运去重工具主类 - 重构版本"""

    def __init__(self, config_path: Optional[str] = None):
        """初始化工具"""
        self.config = self._load_config(config_path)
        self.processed_count = 0
        self.error_count = 0

        # 初始化各个处理器
        self.video_pixel_processor = VideoPixelProcessor(self.config)
        self.temporal_processor = TemporalProcessor(self.config)
        self.audio_processor = AudioProcessor(self.config)
        self.encoding_obfuscator = EncodingObfuscator(self.config)
        self.hidden_feature_destroyer = HiddenFeatureDestroyer(self.config)

    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """加载配置文件"""
        default_config = {
            # 视频处理参数
            'pixel_shift_range': (0.3, 1.5),  # 亚像素位移范围(px)
            'crop_percentage_range': (0.01, 0.025),  # 裁剪百分比
            'rotation_range': (0.3, 1.8),  # 旋转角度范围
            'brightness_range': (-0.08, 0.08),  # 亮度调整范围
            'contrast_range': (-0.05, 0.05),  # 对比度调整范围
            'saturation_range': (-0.06, 0.06),  # 饱和度调整范围
            'gaussian_blur_sigma': (0.2, 0.8),  # 高斯模糊sigma
            'sharpen_strength': (0.1, 0.3),  # 锐化强度
            'color_shift_range': (-3, 3),  # RGB通道偏移
            'noise_intensity': 0.001,  # 噪点强度
            'vignette_strength': (0.01, 0.03),  # 暗角强度
            'temperature_shift': 50,  # 色温偏移(K)

            # 时序处理参数
            'speed_range': (0.96, 1.04),  # 速度变化范围
            'segment_speed_range': (0.95, 1.05),  # 分段速度范围
            'frame_drop_probability': 0.02,  # 帧删除概率
            'frame_insert_probability': 0.01,  # 帧插入概率
            'gop_length_range': (20, 60),  # GOP长度范围

            # 音频处理参数
            'audio_delay_range': (10, 40),  # 声道延迟(ms)
            'volume_range': (-4, 4),  # 音量变化范围(dB)
            'pitch_shift_range': (20, 50),  # 音调变化范围(音分)
            'background_noise_level': -45,  # 背景噪音级别(dB)

            # 编码参数
            'bitrate_variation': 0.15,  # 码率变化范围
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
                output_path = os.path.join(input_dir, f"{input_name}_anti_detect.mp4")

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
                logger.info(f"视频加载完成: {original_duration:.2f}秒")

                # 应用视频像素级处理
                processed_clip = self._apply_video_pixel_processing(video_clip)

                # 应用时序处理
                processed_clip = self._apply_temporal_processing(processed_clip, temp_dir)

                # 应用音频处理
                processed_clip = self._apply_audio_processing(processed_clip, temp_dir)

                # 应用隐形特征破坏
                processed_clip = self._apply_hidden_feature_destruction(processed_clip)

                # 应用编码混淆
                processed_clip = self._apply_encoding_obfuscation(processed_clip, output_path, temp_dir)

                # 如果编码混淆失败，直接保存处理后的视频
                if not os.path.exists(output_path):
                    logger.info("编码混淆失败，直接保存处理后的视频...")
                    processed_clip.write_videofile(
                        output_path,
                        codec='libx264',
                        audio_codec='aac',
                        temp_audiofile="temp.m4a",
                        remove_temp=True,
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
                            f"{os.path.splitext(os.path.basename(video_file))[0]}_anti_detect.mp4"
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

    def _apply_video_pixel_processing(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用视频像素级处理"""
        logger.info("=== 开始视频像素级深度处理 ===")
        processed_clip = self.video_pixel_processor.apply_all_pixel_processing(video_clip)
        logger.info("=== 视频像素级深度处理完成 ===")
        return processed_clip

    def _apply_temporal_processing(self, video_clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """应用时序处理"""
        logger.info("=== 开始时序深度处理 ===")
        processed_clip = self.temporal_processor.apply_all_temporal_processing(video_clip, temp_dir)
        logger.info("=== 时序深度处理完成 ===")
        return processed_clip

    def _apply_audio_processing(self, video_clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """应用音频处理"""
        logger.info("=== 开始音频深度处理 ===")
        processed_clip = self.audio_processor.apply_all_audio_processing(video_clip, temp_dir)
        logger.info("=== 音频深度处理完成 ===")
        return processed_clip

    def _apply_hidden_feature_destruction(self, video_clip: VideoFileClip) -> VideoFileClip:
        """应用隐形特征破坏"""
        logger.info("=== 开始隐形特征破坏处理 ===")
        processed_clip = self.hidden_feature_destroyer.apply_all_hidden_feature_destruction(video_clip)
        logger.info("=== 隐形特征破坏处理完成 ===")
        return processed_clip

    def _apply_encoding_obfuscation(self, video_clip: VideoFileClip, output_path: str, temp_dir: str) -> VideoFileClip:
        """应用编码混淆"""
        logger.info("=== 开始编码和容器深度混淆 ===")

        try:
            # 创建临时输出路径
            temp_output = os.path.join(temp_dir, "encoding_temp.mp4")

            # 应用编码混淆处理
            final_output_path = self.encoding_obfuscator.apply_all_encoding_obfuscation(
                video_clip, temp_output, output_path
            )

            # 重新加载处理后的视频
            if os.path.exists(final_output_path):
                processed_clip = VideoFileClip(final_output_path)
                logger.info("=== 编码和容器深度混淆完成 ===")
                return processed_clip
            else:
                logger.warning("编码混淆处理失败，返回原视频")
                return video_clip

        except Exception as e:
            logger.error(f"编码混淆处理失败: {e}，返回原视频")
            return video_clip


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='TikTok视频防搬运去重工具（终极AI对抗版）- 重构版本',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 处理单个文件
  python tiktok_anti_detect_refactored.py -i input.mp4 -o output.mp4

  # 批量处理文件夹
  python tiktok_anti_detect_refactored.py -b -i ./videos -o ./processed

  # 覆盖原文件（谨慎使用）
  python tiktok_anti_detect_refactored.py -i input.mp4 --overwrite

  # 使用自定义配置文件
  python tiktok_anti_detect_refactored.py -i input.mp4 -c config.json

  # 显示帮助
  python tiktok_anti_detect_refactored.py --help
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
                       version='TikTok Anti-Detect Refactored v1.0.0')

    args = parser.parse_args()

    # 创建工具实例
    detector = TikTokAntiDetectorRefactored(args.config)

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
