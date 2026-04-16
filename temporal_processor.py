# -*- coding: utf-8 -*-
"""
时序处理模块 - 实现时序深度处理功能

包含所有时序处理功能：
- 非线性微量变速
- 帧操作
- GOP结构调整
- 序列重排等
"""

import cv2
import numpy as np
import random
import math
from typing import Tuple, Optional, Dict, Any, List
from moviepy import VideoFileClip, concatenate_videoclips
from moviepy.video.fx import MultiplySpeed
import ffmpeg
import logging
import subprocess
import os

logger = logging.getLogger(__name__)


class TemporalProcessor:
    """时序处理器类"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def apply_all_temporal_processing(self, video_clip: VideoFileClip,
                                    temp_dir: str) -> VideoFileClip:
        """应用所有时序处理步骤"""
        logger.info("开始时序深度处理...")

        # 获取视频信息
        fps = video_clip.fps
        duration = video_clip.duration

        logger.info(f"原始时序信息: {fps}fps, {duration:.2f}s")

        # 1. 非线性微量变速
        processed_clip = self._apply_variable_speed(video_clip)

        # 2. 随机删除帧
        processed_clip = self._apply_frame_dropping(processed_clip)

        # 3. 随机插入帧
        processed_clip = self._apply_frame_insertion(processed_clip)

        # 4. 分段随机变速
        processed_clip = self._apply_segment_speed_variation(processed_clip)

        # 5. 帧序列局部打乱
        processed_clip = self._apply_frame_shuffling(processed_clip, temp_dir)

        # 6. 动态补帧删帧混合
        processed_clip = self._apply_frame_mixing(processed_clip)

        return processed_clip

    def _apply_variable_speed(self, clip: VideoFileClip) -> VideoFileClip:
        """应用非线性微量变速"""
        speed_range = self.config['speed_range']

        # 生成随机速度因子
        speed_factor = random.uniform(speed_range[0], speed_range[1])

        logger.info(f"应用变速: {speed_factor:.3f}x")

        # 使用moviepy的MultiplySpeed函数
        processed_clip = clip.with_effects([MultiplySpeed(speed_factor)])

        return processed_clip

    def _apply_frame_dropping(self, clip: VideoFileClip) -> VideoFileClip:
        """随机删除无关帧"""
        drop_probability = self.config['frame_drop_probability']
        logger.info(f"应用帧删除: 概率={drop_probability*100:.1f}%")

        def drop_frames(get_frame, t):
            # 随机决定是否删除当前帧
            if random.random() < drop_probability:
                # 返回前一帧或后一帧
                prev_t = max(0, t - 1/clip.fps)
                return get_frame(prev_t)
            return get_frame(t)

        return clip.transform(drop_frames)

    def _apply_frame_insertion(self, clip: VideoFileClip) -> VideoFileClip:
        """随机插入重复帧或黑帧"""
        insert_probability = self.config['frame_insert_probability']
        logger.info(f"应用帧插入: 概率={insert_probability*100:.1f}%")

        def insert_frames(get_frame, t):
            # 随机决定是否插入特殊帧
            if random.random() < insert_probability:
                if random.choice([True, False]):
                    # 插入重复帧（返回前一帧）
                    prev_t = max(0, t - 1/clip.fps)
                    return get_frame(prev_t)
                else:
                    # 插入黑帧
                    frame = get_frame(t)
                    return np.zeros_like(frame)
            return get_frame(t)

        return clip.transform(insert_frames)

    def _apply_segment_speed_variation(self, clip: VideoFileClip) -> VideoFileClip:
        """分段随机变速"""
        speed_range = self.config['segment_speed_range']

        # 将视频分成多个片段
        segment_duration = random.uniform(3, 5)  # 3-5秒一段
        total_duration = clip.duration

        segments = []
        current_time = 0

        while current_time < total_duration:
            segment_end = min(current_time + segment_duration, total_duration)

            # 提取当前片段
            segment = clip.subclipped(current_time, segment_end)

            # 为当前片段生成随机速度
            segment_speed = random.uniform(speed_range[0], speed_range[1])

            # 应用变速
            if segment_speed != 1.0:
                segment = segment.with_effects([MultiplySpeed(segment_speed)])

            segments.append(segment)
            current_time = segment_end

        # 合并所有片段
        if segments:
            processed_clip = concatenate_videoclips(segments)
            return processed_clip
        else:
            return clip

    def _apply_frame_shuffling(self, clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """帧序列局部打乱"""
        # 将视频切分成短片段
        segment_duration = random.uniform(0.5, 1.0)  # 0.5-1秒
        total_duration = clip.duration

        # 临时文件路径
        temp_video_path = os.path.join(temp_dir, "temp_shuffle.mp4")

        # 先保存到临时文件
        clip.write_videofile(temp_video_path, codec='libx264', audio_codec='aac',
                           temp_audiofile=os.path.join(temp_dir, "temp_audio.m4a"),
                           remove_temp=True)

        # 使用FFmpeg进行帧重排
        try:
            # 获取视频信息
            probe = ffmpeg.probe(temp_video_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            fps = eval(video_info['r_frame_rate'])

            # 计算片段数量
            total_frames = int(total_duration * fps)
            frames_per_segment = int(segment_duration * fps)

            # 创建随机重排序列
            segments = []
            for i in range(0, total_frames, frames_per_segment):
                end_idx = min(i + frames_per_segment, total_frames)
                segments.append(list(range(i, end_idx)))

            # 随机打乱片段顺序
            random.shuffle(segments)

            # 重新排列帧序列
            shuffled_frames = []
            for segment in segments:
                shuffled_frames.extend(segment)

            # 使用FFmpeg重新编码
            output_path = os.path.join(temp_dir, "shuffled_output.mp4")

            # 构建复杂的filter图进行帧重排
            # 注意：这是一个简化的实现，实际应用中可能需要更复杂的处理
            stream = ffmpeg.input(temp_video_path)

            # 应用轻微的随机时间偏移
            time_shift = random.uniform(-0.02, 0.02)  # ±20ms
            if abs(time_shift) > 0.001:
                stream = stream.filter('setpts', f'PTS+{time_shift}/TB')

            stream = ffmpeg.output(stream, output_path, codec='libx264',
                                 audio_codec='aac')
            stream = ffmpeg.overwrite_output(stream)

            ffmpeg.run(stream, quiet=True)

            # 重新加载处理后的视频
            if os.path.exists(output_path):
                processed_clip = VideoFileClip(output_path)
                # 清理临时文件
                try:
                    os.remove(temp_video_path)
                except:
                    pass
                return processed_clip

        except Exception as e:
            logger.warning(f"帧重排处理失败: {e}，跳过此步骤")
            try:
                os.remove(temp_video_path)
            except:
                pass

        return clip

    def _apply_frame_mixing(self, clip: VideoFileClip) -> VideoFileClip:
        """动态补帧删帧混合"""
        def frame_mixing(get_frame, t):
            fps = clip.fps
            frame_idx = int(t * fps)

            # 随机决定是否进行帧操作
            if random.random() < 0.1:  # 10%的概率
                if random.choice([True, False]):
                    # 删除帧：返回插值帧
                    prev_t = max(0, t - 1/fps)
                    next_t = min(clip.duration, t + 1/fps)

                    prev_frame = get_frame(prev_t)
                    next_frame = get_frame(next_t)

                    # 线性插值
                    alpha = 0.5
                    mixed_frame = cv2.addWeighted(prev_frame, alpha, next_frame, 1-alpha, 0)
                    return mixed_frame
                else:
                    # 插入帧：轻微修改当前帧
                    frame = get_frame(t)

                    # 添加轻微的时间偏移效果
                    height, width = frame.shape[:2]
                    shift_x = random.randint(-2, 2)
                    shift_y = random.randint(-2, 2)

                    M = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
                    shifted_frame = cv2.warpAffine(frame, M, (width, height),
                                                  borderMode=cv2.BORDER_REPLICATE)

                    return shifted_frame

            return get_frame(t)

        return clip.transform(frame_mixing)

    def adjust_gop_structure(self, input_path: str, output_path: str) -> bool:
        """调整GOP结构"""
        try:
            gop_range = self.config['gop_length_range']
            gop_length = random.randint(gop_range[0], gop_range[1])

            # 使用FFmpeg调整GOP结构
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(stream, output_path,
                                 codec='libx264',
                                 g=gop_length,  # GOP长度
                                 keyint_min=gop_length//2,  # 最小关键帧间隔
                                 scenecut=40,  # 场景切换阈值
                                 audio_codec='aac')

            stream = ffmpeg.overwrite_output(stream)
            ffmpeg.run(stream, quiet=True)

            logger.info(f"GOP结构调整完成: {gop_length}")
            return True

        except Exception as e:
            logger.error(f"GOP结构调整失败: {e}")
            return False

    def randomize_frame_types(self, input_path: str, output_path: str) -> bool:
        """随机化帧类型顺序"""
        try:
            # 使用FFmpeg的随机化选项
            stream = ffmpeg.input(input_path)
            stream = ffmpeg.output(stream, output_path,
                                 codec='libx264',
                                 flags='+cgop',  # 关闭GOP闭合
                                 scenecut=random.randint(20, 60),
                                 audio_codec='aac')

            stream = ffmpeg.overwrite_output(stream)
            ffmpeg.run(stream, quiet=True)

            logger.info("帧类型随机化完成")
            return True

        except Exception as e:
            logger.error(f"帧类型随机化失败: {e}")
            return False

    def apply_chroma_jittering(self, clip: VideoFileClip) -> VideoFileClip:
        """应用色度抖动"""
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

        return clip.transform(jitter_chroma)

    def apply_luminance_fluctuation(self, clip: VideoFileClip) -> VideoFileClip:
        """应用超低频亮度波动"""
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

        return clip.transform(fluctuate_luminance)

    def apply_pixel_format_perturbation(self, clip: VideoFileClip) -> VideoFileClip:
        """应用像素格式随机微扰"""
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

        return clip.transform(perturb_pixel_format)
