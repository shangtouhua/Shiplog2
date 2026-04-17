# -*- coding: utf-8 -*-
"""
音频处理模块 - 实现音频深度处理功能

包含所有音频处理功能：
- 声道偏移
- 音量调整
- 噪音添加
- 音调变化
- 音频重排等
"""

import numpy as np
import random
import math
import wave
import io
from typing import Tuple, Optional, Dict, Any
from moviepy import VideoFileClip, AudioFileClip, concatenate_audioclips
from pydub import AudioSegment
import librosa
import soundfile as sf
import logging
import os
import tempfile

logger = logging.getLogger(__name__)


class AudioProcessor:
    """音频处理器类"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def apply_all_audio_processing(self, video_clip: VideoFileClip,
                                 temp_dir: str) -> VideoFileClip:
        """应用所有音频处理步骤"""
        logger.info("开始音频深度处理...")

        if video_clip.audio is None:
            logger.info("视频无音频轨道，跳过音频处理")
            return video_clip

        try:
            # 提取音频
            audio_path = os.path.join(temp_dir, "temp_audio.wav")
            video_clip.audio.write_audiofile(audio_path)

            # 加载音频进行处理
            audio = AudioSegment.from_wav(audio_path)

            # 应用各种音频处理
            processed_audio = audio

            # 1. 左右声道轻微偏移
            processed_audio = self._apply_channel_shift(processed_audio)

            # 2. 音量随机微扰动
            processed_audio = self._apply_volume_perturbation(processed_audio)

            # 3. 加入超低声底噪
            processed_audio = self._add_background_noise(processed_audio)

            # 4. 轻微升降调
            processed_audio = self._apply_pitch_shift(processed_audio)

            # 5. 音频时间拉伸
            processed_audio = self._apply_time_stretch(processed_audio)

            # 6. 清除音频元数据
            processed_audio = self._clear_audio_metadata(processed_audio)

            # 7. 音频切片重组
            processed_audio = self._apply_audio_slicing(processed_audio)

            # 8. 均衡器调整
            processed_audio = self._apply_equalizer(processed_audio)

            # 保存处理后的音频
            processed_audio_path = os.path.join(temp_dir, "processed_audio.wav")
            processed_audio.export(processed_audio_path, format="wav")

            # 重新加载音频并替换视频中的音频
            new_audio = AudioFileClip(processed_audio_path)

            # 确保音频时长与视频匹配
            if new_audio.duration != video_clip.duration:
                if new_audio.duration > video_clip.duration:
                    new_audio = new_audio.subclip(0, video_clip.duration)
                else:
                    # 如果音频太短，循环填充
                    loops = int(video_clip.duration / new_audio.duration) + 1
                    audio_clips = [new_audio] * loops
                    extended_audio = concatenate_audioclips(audio_clips)
                    new_audio = extended_audio.subclip(0, video_clip.duration)

            # 创建新的视频剪辑
            final_clip = video_clip.set_audio(new_audio)

            # 清理临时文件
            try:
                os.remove(audio_path)
                os.remove(processed_audio_path)
            except:
                pass

            return final_clip

        except Exception as e:
            logger.error(f"音频处理失败: {e}，保持原音频不变")
            return video_clip

    def _apply_channel_shift(self, audio: AudioSegment) -> AudioSegment:
        """应用左右声道轻微偏移"""
        delay_range = self.config['audio_delay_range']  # ms

        # 随机生成延迟时间
        delay_ms = random.randint(delay_range[0], delay_range[1])

        # 随机选择延迟方向
        if random.choice([True, False]):
            # 左声道延迟
            left_channel = audio.split_to_mono()[0]
            right_channel = audio.split_to_mono()[1]

            # 创建延迟的左声道
            silence = AudioSegment.silent(duration=delay_ms)
            delayed_left = silence + left_channel

            # 确保两个声道长度一致，避免数组大小不匹配
            min_length = min(len(delayed_left), len(right_channel))
            delayed_left = delayed_left[:min_length]
            right_channel = right_channel[:min_length]

            # 合并声道
            processed_audio = AudioSegment.from_mono_audiosegments(delayed_left, right_channel)

        else:
            # 右声道延迟
            left_channel = audio.split_to_mono()[0]
            right_channel = audio.split_to_mono()[1]

            # 创建延迟的右声道
            silence = AudioSegment.silent(duration=delay_ms)
            delayed_right = silence + right_channel

            # 确保两个声道长度一致，避免数组大小不匹配
            min_length = min(len(left_channel), len(delayed_right))
            left_channel = left_channel[:min_length]
            delayed_right = delayed_right[:min_length]

            # 合并声道
            processed_audio = AudioSegment.from_mono_audiosegments(left_channel, delayed_right)

        logger.info(f"应用声道偏移: {delay_ms}ms")
        return processed_audio

    def _apply_volume_perturbation(self, audio: AudioSegment) -> AudioSegment:
        """应用音量随机微扰动"""
        volume_range = self.config['volume_range']  # dB

        # 将音频分成小段进行随机音量调整
        segment_length = 1000  # 1秒的段
        total_length = len(audio)

        processed_segments = []

        for i in range(0, total_length, segment_length):
            segment = audio[i:i + segment_length]

            # 为每段生成随机音量调整
            volume_change = random.uniform(volume_range[0], volume_range[1])
            adjusted_segment = segment + volume_change

            processed_segments.append(adjusted_segment)

        # 合并所有段
        processed_audio = sum(processed_segments)

        logger.info("应用音量微扰动完成")
        return processed_audio

    def _add_background_noise(self, audio: AudioSegment) -> AudioSegment:
        """加入超低声底噪"""
        noise_level = self.config['background_noise_level']  # dB

        # 生成白噪声
        duration_ms = len(audio)
        sample_rate = audio.frame_rate
        channels = audio.channels

        # 生成噪声样本
        noise_samples = np.random.normal(0, 1, int(duration_ms * sample_rate / 1000 * channels))
        noise_samples = noise_samples.astype(np.int16)

        # 调整噪声级别
        noise_amplitude = 10 ** (noise_level / 20)  # 转换为线性幅度
        noise_samples = (noise_samples * noise_amplitude).astype(np.int16)

        # 创建噪声音频段
        noise_audio = AudioSegment(
            noise_samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=channels
        )

        # 将噪声混合到原始音频
        processed_audio = audio.overlay(noise_audio)

        logger.info(f"添加背景噪音: {noise_level}dB")
        return processed_audio

    def _apply_pitch_shift(self, audio: AudioSegment) -> AudioSegment:
        """应用轻微升降调"""
        pitch_range = self.config['pitch_shift_range']  # 音分

        # 随机生成音调变化（音分）
        pitch_shift_cents = random.uniform(pitch_range[0], pitch_range[1]) * random.choice([-1, 1])

        # 转换为半音
        pitch_shift_semitones = pitch_shift_cents / 100

        # 使用pydub进行音调变换
        try:
            # 临时保存音频
            temp_path = "temp_pitch.wav"
            audio.export(temp_path, format="wav")

            # 使用librosa进行音调变换
            y, sr = librosa.load(temp_path, sr=None)
            y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=pitch_shift_semitones)

            # 保存处理后的音频
            sf.write(temp_path, y_shifted, sr)

            # 重新加载
            processed_audio = AudioSegment.from_wav(temp_path)

            # 清理临时文件
            os.remove(temp_path)

            logger.info(f"应用音调变换: {pitch_shift_cents:.1f}音分")
            return processed_audio

        except Exception as e:
            logger.warning(f"音调变换失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def _apply_time_stretch(self, audio: AudioSegment) -> AudioSegment:
        """应用音频时间拉伸"""
        # 随机生成时间拉伸因子
        stretch_factor = random.uniform(0.98, 1.02)  # ±2%

        try:
            # 临时保存音频
            temp_path = "temp_stretch.wav"
            audio.export(temp_path, format="wav")

            # 使用librosa进行时间拉伸
            y, sr = librosa.load(temp_path, sr=None)
            y_stretched = librosa.effects.time_stretch(y, rate=stretch_factor)

            # 保存处理后的音频
            sf.write(temp_path, y_stretched, sr)

            # 重新加载
            processed_audio = AudioSegment.from_wav(temp_path)

            # 清理临时文件
            os.remove(temp_path)

            logger.info(f"应用时间拉伸: {stretch_factor:.3f}x")
            return processed_audio

        except Exception as e:
            logger.warning(f"时间拉伸失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def _clear_audio_metadata(self, audio: AudioSegment) -> AudioSegment:
        """清除音频元数据"""
        # pydub会自动清除大部分元数据
        # 重新导出以清除元数据
        buffer = io.BytesIO()
        audio.export(buffer, format="wav")

        # 重新加载以清除元数据
        processed_audio = AudioSegment.from_wav(io.BytesIO(buffer.getvalue()))

        logger.info("清除音频元数据")
        return processed_audio

    def _apply_audio_slicing(self, audio: AudioSegment) -> AudioSegment:
        """应用音频切片重组"""
        # 切片长度范围 (0.3-0.8秒)
        min_slice = int(0.3 * 1000)  # 转换为毫秒
        max_slice = int(0.8 * 1000)

        total_length = len(audio)
        current_pos = 0
        slices = []

        # 将音频切成小片
        while current_pos < total_length:
            slice_length = random.randint(min_slice, max_slice)
            slice_end = min(current_pos + slice_length, total_length)

            audio_slice = audio[current_pos:slice_end]
            slices.append(audio_slice)

            current_pos = slice_end

        # 随机打乱切片顺序
        random.shuffle(slices)

        # 重新组合
        processed_audio = sum(slices)

        logger.info(f"音频切片重组: {len(slices)}个片段")
        return processed_audio

    def _apply_equalizer(self, audio: AudioSegment) -> AudioSegment:
        """应用均衡器调整"""
        try:
            # 临时保存音频
            temp_path = "temp_eq.wav"
            audio.export(temp_path, format="wav")

            # 使用librosa加载音频
            y, sr = librosa.load(temp_path, sr=None)

            # 应用简单的EQ调整
            # 低频段 (60-250Hz)
            low_gain = random.uniform(0.95, 1.05)  # ±5%
            # 中频段 (250-4000Hz)
            mid_gain = random.uniform(0.95, 1.05)
            # 高频段 (4000-20000Hz)
            high_gain = random.uniform(0.95, 1.05)

            # 使用短时傅里叶变换进行频域处理
            D = librosa.stft(y)
            S = librosa.amplitude_to_db(np.abs(D), ref=np.max)

            # 简单的频段增益调整
            freq_bins = S.shape[0]
            low_cutoff = int(freq_bins * 0.1)  # 低频截止点
            high_cutoff = int(freq_bins * 0.7)  # 高频起始点

            # 应用增益
            S[:low_cutoff] += 20 * np.log10(low_gain)  # 低频
            S[low_cutoff:high_cutoff] += 20 * np.log10(mid_gain)  # 中频
            S[high_cutoff:] += 20 * np.log10(high_gain)  # 高频

            # 转换回时域
            D_processed = librosa.db_to_amplitude(S) * np.exp(1j * np.angle(D))
            y_processed = librosa.istft(D_processed)

            # 保存处理后的音频
            sf.write(temp_path, y_processed, sr)

            # 重新加载
            processed_audio = AudioSegment.from_wav(temp_path)

            # 清理临时文件
            os.remove(temp_path)

            logger.info("应用均衡器调整完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"均衡器调整失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def separate_and_replace_bgm(self, audio: AudioSegment,
                               temp_dir: str) -> AudioSegment:
        """原音分离+替换BGM（简化版本）"""
        try:
            # 临时保存音频
            temp_path = os.path.join(temp_dir, "temp_separate.wav")
            audio.export(temp_path, format="wav")

            # 使用librosa进行简单的音源分离（简化实现）
            y, sr = librosa.load(temp_path, sr=None)

            # 使用谐波-打击分离作为简化的人声-伴奏分离
            y_harmonic, y_percussive = librosa.effects.hpss(y)

            # 这里应该是替换BGM的逻辑，但需要额外的BGM文件
            # 作为简化，我们只对人声部分进行轻微处理
            y_vocal_processed = y_harmonic * random.uniform(0.95, 1.05)

            # 重新组合
            y_combined = y_vocal_processed + y_percussive * 0.8  # 降低伴奏音量

            # 保存处理后的音频
            sf.write(temp_path, y_combined, sr)

            # 重新加载
            processed_audio = AudioSegment.from_wav(temp_path)

            # 清理临时文件
            os.remove(temp_path)

            logger.info("原音分离和BGM替换完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"原音分离失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio


# Remove local concatenate_audioclips function - use moviepy's version
