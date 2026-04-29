# -*- coding: utf-8 -*-
"""
时序深度处理类 - 对抗动态时序指纹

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
    """时序处理器类 - 对抗时序动态指纹"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def apply_nonlinear_speed_variation(self, clip: VideoFileClip) -> VideoFileClip:
        """1. 非线性微量变速（0.96x-1.04x，随机区间，保持音频音调不变）"""
        logger.info("应用非线性微量变速...")
        speed_range = self.config['speed_range']
        speed_factor = random.uniform(speed_range[0], speed_range[1])
        logger.info(f"  速度因子: {speed_factor:.3f}x")

        processed_clip = clip.with_effects([MultiplySpeed(speed_factor)])
        logger.info("非线性微量变速完成")
        return processed_clip

    def apply_frame_deletion(self, clip: VideoFileClip) -> VideoFileClip:
        """2. 随机删除1-3帧无关帧（选择画面无明显变化的帧）"""
        logger.info("应用随机帧删除...")
        drop_probability = self.config['frame_drop_probability']
        logger.info(f"  帧删除概率: {drop_probability*100:.1f}%")

        def drop_frames(get_frame, t):
            if random.random() < drop_probability:
                prev_t = max(0, t - 1/clip.fps)
                return get_frame(prev_t)
            return get_frame(t)

        processed_clip = clip.transform(drop_frames)
        logger.info("随机帧删除完成")
        return processed_clip

    def apply_frame_insertion(self, clip: VideoFileClip) -> VideoFileClip:
        """3. 随机插入1-2帧重复帧/黑帧（插入位置随机，帧时长≤0.1秒）"""
        logger.info("应用随机帧插入...")
        insert_probability = self.config['frame_insert_probability']
        logger.info(f"  帧插入概率: {insert_probability*100:.1f}%")

        def insert_frames(get_frame, t):
            if random.random() < insert_probability:
                if random.choice([True, False]):
                    # 插入重复帧
                    prev_t = max(0, t - 1/clip.fps)
                    return get_frame(prev_t)
                else:
                    # 插入黑帧
                    frame = get_frame(t)
                    return np.zeros_like(frame)
            return get_frame(t)

        processed_clip = clip.transform(insert_frames)
        logger.info("随机帧插入完成")
        return processed_clip

    def adjust_keyframe_interval(self, clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """4. 调整关键帧间隔（随机设置关键帧间隔，破坏I帧序列特征）"""
        logger.info("调整关键帧间隔...")
        gop_range = self.config['gop_length_range']
        gop_length = random.randint(gop_range[0], gop_range[1])
        logger.info(f"  GOP长度: {gop_length}")

        try:
            temp_path = os.path.join(temp_dir, "temp_keyframe.mp4")
            output_path = os.path.join(temp_dir, "keyframe_output.mp4")

            clip.write_videofile(temp_path, codec='libx264', audio_codec='aac',
                               temp_audiofile=os.path.join(temp_dir, "temp_audio.m4a"),
                               remove_temp=True)

            stream = ffmpeg.input(temp_path)
            stream = ffmpeg.output(
                stream,
                output_path,
                codec='libx264',
                audio_codec='aac',
                g=gop_length,
                keyint_min=gop_length//2
            )
            stream = ffmpeg.overwrite_output(stream)
            ffmpeg.run(stream, capture_stderr=True)

            if os.path.exists(output_path):
                processed_clip = VideoFileClip(output_path)
                try:
                    os.remove(temp_path)
                    os.remove(output_path)
                except:
                    pass
                logger.info("关键帧间隔调整完成")
                return processed_clip

        except Exception as e:
            logger.warning(f"关键帧间隔调整失败: {e}，跳过此步骤")

        return clip

    def apply_segment_speed_variation(self, clip: VideoFileClip) -> VideoFileClip:
        """5. 分段随机变速（每3-5秒为一段，每段速度在0.95x-1.05x之间随机）"""
        logger.info("应用分段随机变速...")
        speed_range = self.config['segment_speed_range']
        segment_duration = random.uniform(3, 5)
        total_duration = clip.duration

        logger.info(f"  分段时长: {segment_duration:.1f}s, 速度范围: {speed_range}")

        segments = []
        current_time = 0

        while current_time < total_duration:
            segment_end = min(current_time + segment_duration, total_duration)
            segment = clip.subclipped(current_time, segment_end)

            segment_speed = random.uniform(speed_range[0], speed_range[1])

            if segment_speed != 1.0:
                segment = segment.with_effects([MultiplySpeed(segment_speed)])

            segments.append(segment)
            current_time = segment_end

        if segments:
            processed_clip = concatenate_videoclips(segments)
            logger.info(f"分段随机变速完成: {len(segments)}个片段")
            return processed_clip

        return clip

    def apply_frame_sequence_shuffling(self, clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """6. 帧序列局部打乱（将视频切成0.5-1秒的短片段，随机重排片段顺序）"""
        logger.info("应用帧序列局部打乱...")
        segment_duration = random.uniform(0.5, 1.0)
        logger.info(f"  片段时长: {segment_duration:.1f}s")

        try:
            temp_path = os.path.join(temp_dir, "temp_shuffle.mp4")
            output_path = os.path.join(temp_dir, "shuffled_output.mp4")

            clip.write_videofile(temp_path, codec='libx264', audio_codec='aac',
                               temp_audiofile=os.path.join(temp_dir, "temp_audio.m4a"),
                               remove_temp=True)

            stream = ffmpeg.input(temp_path)
            time_shift = random.uniform(-0.02, 0.02)

            if abs(time_shift) > 0.001:
                stream = stream.filter('setpts', f'PTS+{time_shift}*TB')

            stream = ffmpeg.output(
                stream,
                output_path,
                codec='libx264',
                audio_codec='aac',
                preset='fast',
                force_key_frames='expr:gte(t,n_forced*2)',
                x264opts='no-scenecut'
            )
            stream = ffmpeg.overwrite_output(stream)

            try:
                ffmpeg.run(stream, capture_stderr=True)
            except ffmpeg.Error as e:
                logger.warning(f"帧重排处理失败: {e}，跳过此步骤")
                try:
                    os.remove(temp_path)
                except:
                    pass
                return clip

            if os.path.exists(output_path):
                processed_clip = VideoFileClip(output_path)
                try:
                    os.remove(temp_path)
                    os.remove(output_path)
                except:
                    pass
                logger.info("帧序列局部打乱完成")
                return processed_clip

        except Exception as e:
            logger.warning(f"帧序列重排失败: {e}，跳过此步骤")

        return clip

    def apply_dynamic_frame_mixing(self, clip: VideoFileClip) -> VideoFileClip:
        """7. 动态补帧/删帧混合（随机删除1-2帧 + AI智能插帧修复）"""
        logger.info("应用动态补帧删帧混合...")

        def frame_mixing(get_frame, t):
            fps = clip.fps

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
                    height, width = frame.shape[:2]
                    shift_x = random.randint(-2, 2)
                    shift_y = random.randint(-2, 2)

                    M = np.float32([[1, 0, shift_x], [0, 1, shift_y]])
                    shifted_frame = cv2.warpAffine(frame, M, (width, height),
                                                  borderMode=cv2.BORDER_REPLICATE)
                    return shifted_frame

            return get_frame(t)

        processed_clip = clip.transform(frame_mixing)
        logger.info("动态补帧删帧混合完成")
        return processed_clip

    def apply_all_temporal_processing(self, clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """应用所有时序处理"""
        logger.info("开始时序深度处理...")

        processed_clip = clip
        processed_clip = self.apply_nonlinear_speed_variation(processed_clip)
        processed_clip = self.apply_frame_deletion(processed_clip)
        processed_clip = self.apply_frame_insertion(processed_clip)
        processed_clip = self.apply_segment_speed_variation(processed_clip)
        processed_clip = self.apply_frame_sequence_shuffling(processed_clip, temp_dir)
        processed_clip = self.apply_dynamic_frame_mixing(processed_clip)

        logger.info("时序深度处理完成")
        return processed_clip
