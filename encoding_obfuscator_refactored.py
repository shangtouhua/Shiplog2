# -*- coding: utf-8 -*-
"""
编码与容器深度混淆类 - 对抗文件结构AI+哈希检测

包含所有编码混淆功能：
- 格式转换
- 码率调整
- 分辨率变化
- 元数据清除
- GOP操作等
"""

import cv2
import numpy as np
import random
import os
import subprocess
import json
import logging
from typing import Tuple, Optional, Dict, Any
from moviepy import VideoFileClip
import ffmpeg

logger = logging.getLogger(__name__)


class EncodingObfuscator:
    """编码混淆器类 - 对抗文件结构AI和哈希检测"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def set_output_format_h264_mp4(self, video_clip: VideoFileClip, output_path: str) -> str:
        """1. 输出格式为MP4，强制使用H.264编码，确保兼容性和TikTok支持度"""
        logger.info("设置输出格式: MP4 + H.264编码...")

        video_clip.write_videofile(
            output_path,
            codec='libx264',  # H.264编码
            audio_codec='aac',  # AAC音频编码
            temp_audiofile="temp.m4a",
            remove_temp=True,
        )

        logger.info("MP4 H.264格式设置完成")
        return output_path

    def apply_random_bitrate_adjustment(self, input_path: str, output_path: str) -> str:
        """2. 随机调整码率（±10%-15%，采用VBR动态码率，避免固定码率特征）"""
        logger.info("应用随机码率调整...")

        try:
            # 获取原始视频信息
            probe = ffmpeg.probe(input_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')

            # 获取原始码率或估计码率
            if 'bit_rate' in video_info:
                original_bitrate = int(video_info['bit_rate'])
            else:
                # 估计码率
                duration = float(probe['format']['duration'])
                file_size = int(probe['format']['size'])
                original_bitrate = int((file_size * 8) / duration)

            # 随机调整码率 (±10-15%)
            variation = self.config['bitrate_variation']
            bitrate_factor = 1.0 + random.uniform(-variation, variation)
            new_bitrate = int(original_bitrate * bitrate_factor)

            # 使用VBR模式
            min_bitrate = int(new_bitrate * 0.8)
            max_bitrate = int(new_bitrate * 1.2)
            buf_size = int(new_bitrate * 2)

            logger.info(f"  码率调整: {original_bitrate} -> {new_bitrate} bps (VBR)")

            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'b:v': str(new_bitrate),
                    'minrate': str(min_bitrate),
                    'maxrate': str(max_bitrate),
                    'bufsize': str(buf_size),
                    'nal-hrd': 'vbr',  # 启用VBR
                    'c:a': 'aac'
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"码率调整失败: {e}，使用原文件")
                return input_path

            logger.info("随机码率调整完成")
            return output_path

        except Exception as e:
            logger.warning(f"码率调整失败: {e}，使用原文件")
            return input_path

    def apply_resolution_micro_adjustment(self, input_path: str, output_path: str) -> str:
        """3. 分辨率微调整（随机调整为非标准分辨率，如1080p→1076x1920、1084x1920等）"""
        logger.info("应用分辨率微调整...")

        try:
            if not self.config.get('resolution_adjustment', True):
                return input_path

            # 获取原始分辨率
            probe = ffmpeg.probe(input_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            original_width = int(video_info['width'])
            original_height = int(video_info['height'])

            # 生成非标准分辨率
            width_variations = [-8, -4, 0, 4, 8]
            height_variations = [-8, -4, 0, 4, 8]

            new_width = original_width + random.choice(width_variations)
            new_height = original_height + random.choice(height_variations)

            # 确保分辨率是偶数（H.264要求）
            new_width = new_width if new_width % 2 == 0 else new_width + 1
            new_height = new_height if new_height % 2 == 0 else new_height + 1

            # 确保最小分辨率
            new_width = max(320, new_width)
            new_height = max(240, new_height)

            logger.info(f"  分辨率调整: {original_width}x{original_height} -> {new_width}x{new_height}")

            stream = ffmpeg.input(input_path)
            stream = ffmpeg.filter(stream, 'scale', new_width, new_height)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'c:a': 'aac'
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"分辨率调整失败: {e}，使用原文件")
                return input_path

            logger.info("分辨率微调整完成")
            return output_path

        except Exception as e:
            logger.warning(f"分辨率调整失败: {e}，使用原文件")
            return input_path

    def clear_all_metadata(self, input_path: str, output_path: str) -> str:
        """4. 清除所有视频元数据（删除EXIF信息、创建时间、设备型号、拍摄参数等）"""
        logger.info("清除所有视频元数据...")

        try:
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'c:a': 'aac',
                    'map_metadata': -1,
                    'movflags': '+faststart',
                    'metadata': 'title=',
                    'metadata': 'author=',
                    'metadata': 'description=',
                    'metadata': 'comment=',
                    'metadata': 'encoder=libx264'
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"元数据清除失败: {e}，使用原文件")
                return input_path

            logger.info("视频元数据清除完成")
            return output_path

        except Exception as e:
            logger.warning(f"元数据清除失败: {e}，使用原文件")
            return input_path

    def modify_gop_structure(self, input_path: str, output_path: str) -> str:
        """5. 改变GOP结构（随机设置GOP长度，混合I帧/P帧比例，破坏编码序列特征）"""
        logger.info("修改GOP结构...")

        try:
            gop_range = self.config['gop_length_range']
            gop_length = random.randint(gop_range[0], gop_range[1])

            # 随机设置GOP参数
            keyint_min = gop_length // 2
            scenecut = random.randint(20, 60)

            logger.info(f"  GOP结构: 长度={gop_length}, scenecut={scenecut}")

            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'c:a': 'aac',
                    'g': str(gop_length),  # GOP长度
                    'keyint_min': str(keyint_min),  # 最小关键帧间隔
                    'scenecut': str(scenecut),  # 场景切换阈值
                    'intra-refresh': 0  # 禁用帧内刷新
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"GOP结构调整失败: {e}，使用原文件")
                return input_path

            logger.info("GOP结构修改完成")
            return output_path

        except Exception as e:
            logger.warning(f"GOP结构调整失败: {e}，使用原文件")
            return input_path

    def randomize_frame_type_mixing(self, input_path: str, output_path: str) -> str:
        """6. 强制全I帧/P帧混合随机化（不固定帧类型顺序，进一步破坏编码特征）"""
        logger.info("随机化帧类型混合...")

        try:
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'c:a': 'aac',
                    'flags': '+cgop',  # 关闭GOP闭合
                    'scenecut': str(random.randint(10, 80)),  # 随机场景切换
                    'b-adapt': 2,  # 高级B帧决策
                    'b-frames': random.randint(2, 8),  # 随机B帧数量
                    'weightb': 1,  # 启用B帧加权
                    'weightp': 2  # P帧加权
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"帧类型随机化失败: {e}，使用原文件")
                return input_path

            logger.info("帧类型混合随机化完成")
            return output_path

        except Exception as e:
            logger.warning(f"帧类型随机化失败: {e}，使用原文件")
            return input_path

    def modify_pixel_format(self, input_path: str, output_path: str) -> str:
        """7. 改变像素格式（在YUV 4:2:0基础上进行轻微偏移，破坏像素采样特征）"""
        logger.info("修改像素格式...")

        try:
            # 随机选择像素格式
            pixel_formats = [
                'yuv420p',  # 标准格式
                'yuvj420p',  # JPEG色彩范围
                'yuv422p',  # 4:2:2采样
                'yuv444p'   # 4:4:4采样
            ]

            selected_format = random.choice(pixel_formats)
            logger.info(f"  像素格式: {selected_format}")

            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                **{
                    'c:v': 'libx264',
                    'c:a': 'aac',
                    'pix_fmt': selected_format
                }
            )

            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"像素格式修改失败: {e}，使用原文件")
                return input_path

            logger.info("像素格式修改完成")
            return output_path

        except Exception as e:
            logger.warning(f"像素格式修改失败: {e}，使用原文件")
            return input_path

    def adjust_frame_rate(self, input_path: str, output_path: str) -> str:
        """8. 调整视频帧率（±1fps，如30fps→29fps/31fps，不影响画面流畅度）"""
        logger.info("调整视频帧率...")

        try:
            if not self.config.get('fps_adjustment', True):
                return input_path

            # 获取原始帧率
            probe = ffmpeg.probe(input_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            original_fps = eval(video_info['r_frame_rate'])

            # 随机调整帧率 (±1fps)
            fps_variations = [-1, 0, 1]
            fps_change = random.choice(fps_variations)
            new_fps = max(15, original_fps + fps_change)  # 确保最小帧率

            if new_fps != original_fps:
                logger.info(f"  帧率调整: {original_fps} -> {new_fps}fps")

                stream = ffmpeg.input(input_path)
                stream = ffmpeg.filter(stream, 'fps', fps=new_fps, round='up')
                stream = ffmpeg.output(
                    stream,
                    output_path,
                    **{
                        'c:v': 'libx264',
                        'c:a': 'aac'
                    }
                )

                stream = ffmpeg.overwrite_output(stream)

                try:
                    ffmpeg.run(stream, capture_stderr=True)
                except ffmpeg.Error as e:
                    logger.warning(f"帧率调整失败: {e}，使用原文件")
                    return input_path

                logger.info("帧率调整完成")
                return output_path
            else:
                logger.info("  帧率无变化，跳过调整")
                return input_path

        except Exception as e:
            logger.warning(f"帧率调整失败: {e}，使用原文件")
            return input_path

    def apply_all_encoding_obfuscation(self, video_clip: VideoFileClip,
                                     input_path: str, output_path: str) -> str:
        """应用所有编码混淆步骤"""
        logger.info("开始编码和容器深度混淆...")

        # 创建临时文件
        temp_output = output_path.replace('.mp4', '_temp.mp4')

        try:
            # 1. 输出格式和编码设置
            self.set_output_format_h264_mp4(video_clip, temp_output)
            current_file = temp_output

            # 2. 随机调整码率
            result = self.apply_random_bitrate_adjustment(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 3. 分辨率微调整
            result = self.apply_resolution_micro_adjustment(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 4. 清除所有视频元数据
            result = self.clear_all_metadata(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 5. 改变GOP结构
            result = self.modify_gop_structure(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 6. 强制帧类型混合随机化
            result = self.randomize_frame_type_mixing(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 7. 改变像素格式
            result = self.modify_pixel_format(current_file, output_path)
            if result != current_file and os.path.exists(result):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = output_path

            # 8. 调整视频帧率
            final_output = self.adjust_frame_rate(current_file, output_path)
            if final_output != current_file and os.path.exists(final_output):
                if current_file != input_path:
                    try:
                        os.remove(current_file)
                    except:
                        pass
                current_file = final_output

            # 确保最终文件存在
            if not os.path.exists(current_file):
                # 如果所有步骤都失败，直接保存视频
                logger.warning("所有编码混淆步骤失败，直接保存视频")
                video_clip.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    temp_audiofile="temp.m4a",
                    remove_temp=True,
                )
                current_file = output_path

            # 清理临时文件
            if os.path.exists(temp_output) and temp_output != current_file:
                try:
                    os.remove(temp_output)
                except:
                    pass

            logger.info("编码混淆完成")
            return current_file

        except Exception as e:
            logger.error(f"编码混淆失败: {e}")
            # 如果失败，尝试直接保存
            try:
                video_clip.write_videofile(output_path, codec='libx264', audio_codec='aac',
                                         temp_audiofile="temp.m4a", remove_temp=True)
                return output_path
            except:
                raise e
