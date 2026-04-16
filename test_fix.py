#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简化的修复测试
"""

import os
import sys
import numpy as np
import cv2
from moviepy import VideoFileClip

def analyze_video_stability(video_path):
    """分析视频稳定性"""
    print(f"分析视频: {video_path}")

    try:
        clip = VideoFileClip(video_path)
        print(f"视频信息: {clip.size[0]}x{clip.size[1]}, {clip.fps}fps, {clip.duration}s")

        # 采样更多帧进行分析
        frame_times = np.linspace(0, min(clip.duration, 3), 90)  # 3秒内的90帧
        frame_means = []
        frame_stds = []
        frame_hists = []

        print("\n分析帧统计...")
        for i, t in enumerate(frame_times):
            frame = clip.get_frame(t)
            mean_val = np.mean(frame)
            std_val = np.std(frame)
            frame_means.append(mean_val)
            frame_stds.append(std_val)

            # 计算直方图
            hist = cv2.calcHist([frame], [0], None, [256], [0, 256])
            frame_hists.append(hist.flatten())

            if i % 30 == 0:  # 每30帧打印一次
                print(f"Frame {i:2d} (t={t:.2f}s): mean={mean_val:.2f}, std={std_val:.2f}")

        frame_means = np.array(frame_means)
        frame_stds = np.array(frame_stds)

        print(f"\n整体统计:")
        print(f"Mean值: min={frame_means.min():.2f}, max={frame_means.max():.2f}, std={frame_means.std():.3f}")
        print(f"Std值:  min={frame_stds.min():.2f}, max={frame_stds.max():.2f}, std={frame_stds.std():.3f}")

        # 检查闪烁问题
        mean_variation = frame_means.std()
        std_variation = frame_stds.std()

        print(f"\n闪烁分析:")
        if mean_variation > 5:
            print(f"⚠️  亮度闪烁: Mean值变化过大 ({mean_variation:.3f} > 5.0)")
        else:
            print(f"✅ 亮度稳定: Mean值变化正常 ({mean_variation:.3f} ≤ 5.0)")

        if std_variation > 5:
            print(f"⚠️  对比度闪烁: Std值变化过大 ({std_variation:.3f} > 5.0)")
        else:
            print(f"✅ 对比度稳定: Std值变化正常 ({std_variation:.3f} ≤ 5.0)")

        # 分析颜色分布稳定性
        hist_correlations = []
        for i in range(1, len(frame_hists)):
            corr = cv2.compareHist(frame_hists[i-1], frame_hists[i], cv2.HISTCMP_CORREL)
            hist_correlations.append(corr)

        hist_correlations = np.array(hist_correlations)
        avg_correlation = np.mean(hist_correlations)

        print(f"\n颜色稳定性:")
        print(f"平均直方图相关性: {avg_correlation:.3f}")
        if avg_correlation < 0.95:
            print(f"⚠️  颜色不稳定: 相关性过低 ({avg_correlation:.3f} < 0.95)")
        else:
            print(f"✅ 颜色稳定: 相关性良好 ({avg_correlation:.3f} ≥ 0.95)")

        clip.close()
        return mean_variation, std_variation, avg_correlation

    except Exception as e:
        print(f"分析失败: {e}")
        return None, None, None

def compare_videos(original_path, processed_path):
    """比较原始视频和处理后视频的稳定性"""
    print("=" * 60)
    print("视频稳定性对比分析")
    print("=" * 60)

    # 分析原始视频
    print("\n🔍 分析原始视频:")
    orig_mean_var, orig_std_var, orig_color_corr = analyze_video_stability(original_path)

    # 分析处理后视频
    print(f"\n🔍 分析处理后视频:")
    proc_mean_var, proc_std_var, proc_color_corr = analyze_video_stability(processed_path)

    # 对比结果
    print("\n" + "=" * 60)
    print("对比结果")
    print("=" * 60)

    if all(v is not None for v in [orig_mean_var, proc_mean_var]):
        mean_improvement = orig_mean_var - proc_mean_var
        print(f"亮度稳定性改善: {mean_improvement:+.3f}")
        if mean_improvement > 0:
            print("✅ 亮度闪烁问题已改善")
        elif mean_improvement < 0:
            print("⚠️  亮度闪烁问题恶化")
        else:
            print("➡️  亮度稳定性无变化")

    if all(v is not None for v in [orig_std_var, proc_std_var]):
        std_improvement = orig_std_var - proc_std_var
        print(f"对比度稳定性改善: {std_improvement:+.3f}")
        if std_improvement > 0:
            print("✅ 对比度闪烁问题已改善")
        elif std_improvement < 0:
            print("⚠️  对比度闪烁问题恶化")
        else:
            print("➡️  对比度稳定性无变化")

    if all(v is not None for v in [orig_color_corr, proc_color_corr]):
        color_improvement = proc_color_corr - orig_color_corr
        print(f"颜色稳定性改善: {color_improvement:+.3f}")
        if color_improvement > 0:
            print("✅ 颜色稳定性已改善")
        elif color_improvement < 0:
            print("⚠️  颜色稳定性恶化")
        else:
            print("➡️  颜色稳定性无变化")

if __name__ == "__main__":
    if len(sys.argv) == 2:
        # 单个视频分析
        analyze_video_stability(sys.argv[1])
    elif len(sys.argv) == 3:
        # 对比分析
        compare_videos(sys.argv[1], sys.argv[2])
    else:
        print("用法:")
        print("  分析单个视频: python test_fix.py <视频路径>")
        print("  对比两个视频: python test_fix.py <原始视频> <处理后视频>")
        sys.exit(1)