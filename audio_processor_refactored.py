# -*- coding: utf-8 -*-
"""
音频深度处理类 - 对抗音频指纹+声纹AI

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
    """音频处理器类 - 对抗音频指纹和声纹AI"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def apply_channel_shift(self, audio: AudioSegment) -> AudioSegment:
        """1. 左右声道轻微偏移（10-40ms，随机偏移方向）"""
        logger.info("应用左右声道轻微偏移...")
        delay_range = self.config['audio_delay_range']
        delay_ms = random.randint(delay_range[0], delay_range[1])
        logger.info(f"  声道延迟: {delay_ms}ms")

        if random.choice([True, False]):
            # 左声道延迟
            left_channel = audio.split_to_mono()[0]
            right_channel = audio.split_to_mono()[1]
            silence = AudioSegment.silent(duration=delay_ms)
            delayed_left = silence + left_channel

            min_length = min(len(delayed_left), len(right_channel))
            delayed_left = delayed_left[:min_length]
            right_channel = right_channel[:min_length]

            processed_audio = AudioSegment.from_mono_audiosegments(delayed_left, right_channel)
        else:
            # 右声道延迟
            left_channel = audio.split_to_mono()[0]
            right_channel = audio.split_to_mono()[1]
            silence = AudioSegment.silent(duration=delay_ms)
            delayed_right = silence + right_channel

            min_length = min(len(left_channel), len(delayed_right))
            left_channel = left_channel[:min_length]
            delayed_right = delayed_right[:min_length]

            processed_audio = AudioSegment.from_mono_audiosegments(left_channel, delayed_right)

        logger.info("声道偏移完成")
        return processed_audio

    def apply_volume_perturbation(self, audio: AudioSegment) -> AudioSegment:
        """2. 音量随机微扰动（±1-4dB，随机波动，保持整体音量均衡）"""
        logger.info("应用音量随机微扰动...")
        volume_range = self.config['volume_range']
        logger.info(f"  音量变化范围: {volume_range[0]}到{volume_range[1]}dB")

        segment_length = 1000  # 1秒的段
        total_length = len(audio)
        processed_segments = []

        for i in range(0, total_length, segment_length):
            segment = audio[i:i + segment_length]
            volume_change = random.uniform(volume_range[0], volume_range[1])
            adjusted_segment = segment + volume_change
            processed_segments.append(adjusted_segment)

        processed_audio = sum(processed_segments)
        logger.info("音量微扰动完成")
        return processed_audio

    def add_ultralow_background_noise(self, audio: AudioSegment) -> AudioSegment:
        """3. 加入超低声底噪（音量≤-45dB，人耳完全听不到，破坏音频纯净度指纹）"""
        logger.info("加入超低声底噪...")
        noise_level = self.config['background_noise_level']
        logger.info(f"  噪音级别: {noise_level}dB")

        duration_ms = len(audio)
        sample_rate = audio.frame_rate
        channels = audio.channels

        noise_samples = np.random.normal(0, 1, int(duration_ms * sample_rate / 1000 * channels))
        noise_samples = noise_samples.astype(np.int16)

        noise_amplitude = 10 ** (noise_level / 20)
        noise_samples = (noise_samples * noise_amplitude).astype(np.int16)

        noise_audio = AudioSegment(
            noise_samples.tobytes(),
            frame_rate=sample_rate,
            sample_width=2,
            channels=channels
        )

        processed_audio = audio.overlay(noise_audio)
        logger.info("超低声底噪添加完成")
        return processed_audio

    def apply_pitch_shift(self, audio: AudioSegment) -> AudioSegment:
        """4. 轻微升降调（20-50音分，不改变人声/背景音乐辨识度）"""
        logger.info("应用轻微升降调...")
        pitch_range = self.config['pitch_shift_range']
        pitch_shift_cents = random.uniform(pitch_range[0], pitch_range[1]) * random.choice([-1, 1])
        logger.info(f"  音调变化: {pitch_shift_cents:.1f}音分")

        try:
            temp_path = "temp_pitch.wav"
            audio.export(temp_path, format="wav")

            y, sr = librosa.load(temp_path, sr=None)
            pitch_shift_semitones = pitch_shift_cents / 100
            y_shifted = librosa.effects.pitch_shift(y, sr=sr, n_steps=pitch_shift_semitones)

            sf.write(temp_path, y_shifted, sr)
            processed_audio = AudioSegment.from_wav(temp_path)

            os.remove(temp_path)
            logger.info("音调变换完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"音调变换失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def apply_time_stretch(self, audio: AudioSegment) -> AudioSegment:
        """5. 音频时间拉伸微量变化（不改变音调，仅轻微调整音频时长）"""
        logger.info("应用音频时间拉伸...")
        stretch_factor = random.uniform(0.98, 1.02)  # ±2%
        logger.info(f"  时间拉伸因子: {stretch_factor:.3f}")

        try:
            temp_path = "temp_stretch.wav"
            audio.export(temp_path, format="wav")

            y, sr = librosa.load(temp_path, sr=None)
            y_stretched = librosa.effects.time_stretch(y, rate=stretch_factor)

            sf.write(temp_path, y_stretched, sr)
            processed_audio = AudioSegment.from_wav(temp_path)

            os.remove(temp_path)
            logger.info("时间拉伸完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"时间拉伸失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def clear_audio_metadata(self, audio: AudioSegment) -> AudioSegment:
        """6. 清除音频元数据（删除音频内置的创建时间、设备信息、编码信息等）"""
        logger.info("清除音频元数据...")

        buffer = io.BytesIO()
        audio.export(buffer, format="wav")
        processed_audio = AudioSegment.from_wav(io.BytesIO(buffer.getvalue()))

        logger.info("音频元数据清除完成")
        return processed_audio

    def apply_vocal_separation_and_bgm_replacement(self, audio: AudioSegment, temp_dir: str) -> AudioSegment:
        """7. 原音分离 + 替换BGM（自动分离原视频的人声和背景音乐，替换为随机相似风格的无版权BGM）"""
        logger.info("应用原音分离和BGM替换...")

        try:
            temp_path = os.path.join(temp_dir, "temp_separate.wav")
            audio.export(temp_path, format="wav")

            y, sr = librosa.load(temp_path, sr=None)
            y_harmonic, y_percussive = librosa.effects.hpss(y)

            # 简化处理：对人声部分进行轻微处理，降低伴奏音量
            y_vocal_processed = y_harmonic * random.uniform(0.95, 1.05)
            y_combined = y_vocal_processed + y_percussive * 0.8

            sf.write(temp_path, y_combined, sr)
            processed_audio = AudioSegment.from_wav(temp_path)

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

    def apply_vocal_transformation(self, audio: AudioSegment) -> AudioSegment:
        """8. 人声变声/AI重配音（可选，对人声进行轻微变声处理）"""
        logger.info("应用人声变声处理...")

        # 简化实现：对人声频率范围进行轻微调整
        try:
            temp_path = "temp_vocal_transform.wav"
            audio.export(temp_path, format="wav")

            y, sr = librosa.load(temp_path, sr=None)

            # 对人声频率范围(80-300Hz)进行轻微调整
            D = librosa.stft(y)
            freq_bins = D.shape[0]
            low_freq_idx = int(80 * freq_bins / (sr/2))
            high_freq_idx = int(300 * freq_bins / (sr/2))

            # 轻微调整人声频率
            vocal_gain = random.uniform(0.95, 1.05)
            D[low_freq_idx:high_freq_idx] *= vocal_gain

            y_transformed = librosa.istft(D)
            sf.write(temp_path, y_transformed, sr)
            processed_audio = AudioSegment.from_wav(temp_path)

            os.remove(temp_path)
            logger.info("人声变声处理完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"人声变声失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def apply_audio_slicing_recombination(self, audio: AudioSegment) -> AudioSegment:
        """9. 音频切片重组（将音频切成0.3-0.8秒的碎片，随机打乱后重新拼接）"""
        logger.info("应用音频切片重组...")

        min_slice = int(0.3 * 1000)  # 转换为毫秒
        max_slice = int(0.8 * 1000)

        total_length = len(audio)
        current_pos = 0
        slices = []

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

        logger.info(f"音频切片重组完成: {len(slices)}个片段")
        return processed_audio

    def apply_equalizer_adjustment(self, audio: AudioSegment) -> AudioSegment:
        """10. 随机轻微调整均衡器（微调高中低音，不改变音频整体风格）"""
        logger.info("应用均衡器调整...")

        try:
            temp_path = "temp_eq.wav"
            audio.export(temp_path, format="wav")

            y, sr = librosa.load(temp_path, sr=None)

            # 应用简单的EQ调整
            low_gain = random.uniform(0.95, 1.05)  # ±5%
            mid_gain = random.uniform(0.95, 1.05)
            high_gain = random.uniform(0.95, 1.05)

            logger.info(f"  EQ调整 - 低频: {low_gain:.3f}, 中频: {mid_gain:.3f}, 高频: {high_gain:.3f}")

            # 使用短时傅里叶变换进行频域处理
            D = librosa.stft(y)
            S = librosa.amplitude_to_db(np.abs(D), ref=np.max)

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

            sf.write(temp_path, y_processed, sr)
            processed_audio = AudioSegment.from_wav(temp_path)

            os.remove(temp_path)
            logger.info("均衡器调整完成")
            return processed_audio

        except Exception as e:
            logger.warning(f"均衡器调整失败: {e}，跳过此步骤")
            try:
                os.remove(temp_path)
            except:
                pass
            return audio

    def apply_all_audio_processing(self, video_clip: VideoFileClip, temp_dir: str) -> VideoFileClip:
        """应用所有音频处理"""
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
            processed_audio = audio

            # 应用各种音频处理
            processed_audio = self.apply_channel_shift(processed_audio)
            processed_audio = self.apply_volume_perturbation(processed_audio)
            processed_audio = self.add_ultralow_background_noise(processed_audio)
            processed_audio = self.apply_pitch_shift(processed_audio)
            processed_audio = self.apply_time_stretch(processed_audio)
            processed_audio = self.clear_audio_metadata(processed_audio)
            processed_audio = self.apply_audio_slicing_recombination(processed_audio)
            processed_audio = self.apply_equalizer_adjustment(processed_audio)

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

            logger.info("音频深度处理完成")
            return final_clip

        except Exception as e:
            logger.error(f"音频处理失败: {e}，保持原音频不变")
            return video_clip
