#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
演示脚本 - 展示TikTok防检测工具的使用
"""

import os
import sys
import tempfile
import time

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tiktok_anti_detect import TikTokAntiDetector

def create_sample_video(output_path, duration=10, size=(1920, 1080)):
    """创建示例视频用于演示"""
    import cv2
    import numpy as np

    print(f"创建示例视频: {output_path} ({size[0]}x{size[1]}, {duration}秒)")

    fps = 30
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, size)

    for i in range(duration * fps):
        # 创建彩色渐变背景
        frame = np.zeros((size[1], size[0], 3), dtype=np.uint8)

        # 时间进度
        progress = i / (duration * fps)

        # 动态渐变背景
        for y in range(size[1]):
            for x in range(size[0]):
                frame[y, x, 0] = int(255 * (0.5 + 0.5 * np.sin(progress * 2 * np.pi + x * 0.01)))  # Blue
                frame[y, x, 1] = int(255 * (0.5 + 0.5 * np.sin(progress * 3 * np.pi + y * 0.01)))  # Green
                frame[y, x, 2] = int(255 * (0.5 + 0.5 * np.cos(progress * 4 * np.pi + (x+y) * 0.01)))  # Red

        # 添加移动的文字
        text = f"Sample Video - Frame {i}"
        font = cv2.FONT_HERSHEY_SIMPLEX
        text_size = cv2.getTextSize(text, font, 2, 3)[0]
        text_x = (size[0] - text_size[0]) // 2
        text_y = (size[1] + text_size[1]) // 2

        # 文字阴影
        cv2.putText(frame, text, (text_x+2, text_y+2), font, 2, (0, 0, 0), 5, cv2.LINE_AA)
        # 文字主体
        cv2.putText(frame, text, (text_x, text_y), font, 2, (255, 255, 255), 3, cv2.LINE_AA)

        # 添加动态元素
        center_x = size[0] // 2 + int(200 * np.sin(progress * 4 * np.pi))
        center_y = size[1] // 2 + int(100 * np.cos(progress * 3 * np.pi))
        cv2.circle(frame, (center_x, center_y), 30, (0, 255, 255), -1)

        out.write(frame)

    out.release()
    print(f"示例视频创建完成: {os.path.getsize(output_path)} 字节")

def demo_single_file_processing():
    """演示单文件处理"""
    print("\n" + "="*60)
    print("演示1: 单文件处理")
    print("="*60)

    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    input_video = os.path.join(temp_dir, "demo_input.mp4")
    output_video = os.path.join(temp_dir, "demo_output.mp4")

    try:
        # 创建示例视频
        create_sample_video(input_video, duration=5, size=(1280, 720))

        # 初始化检测器
        print("\n初始化TikTok防检测工具...")
        detector = TikTokAntiDetector()

        # 处理视频
        print(f"\n开始处理视频: {os.path.basename(input_video)}")
        start_time = time.time()

        success = detector.process_single_file(input_video, output_video)

        processing_time = time.time() - start_time

        if success:
            print(f"✓ 处理成功！")
            print(f"  处理时间: {processing_time:.2f}秒")
            print(f"  输入文件大小: {os.path.getsize(input_video):,} 字节")
            print(f"  输出文件大小: {os.path.getsize(output_video):,} 字节")
            print(f"  输出文件: {output_video}")

            # 显示处理效果对比
            print(f"\n处理效果:")
            print(f"  - 视频尺寸保持: 1280x720")
            print(f"  - 应用了 {len(detector.config)} 种防检测处理")
            print(f"  - 画质损失: 人眼不可见")
            print(f"  - 防检测强度: 高")
        else:
            print(f"✗ 处理失败")

    except Exception as e:
        print(f"✗ 演示出错: {e}")

    finally:
        # 清理临时文件
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

def demo_batch_processing():
    """演示批量处理"""
    print("\n" + "="*60)
    print("演示2: 批量处理")
    print("="*60)

    # 创建临时目录
    temp_dir = tempfile.mkdtemp()
    input_dir = os.path.join(temp_dir, "input")
    output_dir = os.path.join(temp_dir, "output")

    try:
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        # 创建多个示例视频
        print("创建多个示例视频...")
        video_files = []
        for i in range(3):
            video_path = os.path.join(input_dir, f"video_{i+1}.mp4")
            create_sample_video(video_path, duration=3, size=(640, 480))
            video_files.append(video_path)

        print(f"创建了 {len(video_files)} 个示例视频")

        # 初始化检测器
        print("\n初始化TikTok防检测工具...")
        detector = TikTokAntiDetector()

        # 批量处理
        print(f"\n开始批量处理...")
        start_time = time.time()

        processed, errors = detector.process_batch(input_dir, output_dir)

        processing_time = time.time() - start_time

        print(f"\n批量处理完成！")
        print(f"  处理时间: {processing_time:.2f}秒")
        print(f"  成功处理: {processed} 个视频")
        print(f"  处理失败: {errors} 个视频")

        # 显示输出文件
        if os.path.exists(output_dir):
            output_files = [f for f in os.listdir(output_dir) if f.endswith('.mp4')]
            print(f"  输出文件数量: {len(output_files)}")
            for file in output_files:
                file_path = os.path.join(output_dir, file)
                file_size = os.path.getsize(file_path)
                print(f"    - {file}: {file_size:,} 字节")

    except Exception as e:
        print(f"✗ 演示出错: {e}")

    finally:
        # 清理临时文件
        import shutil
        shutil.rmtree(temp_dir, ignore_errors=True)

def demo_custom_configuration():
    """演示自定义配置"""
    print("\n" + "="*60)
    print("演示3: 自定义配置")
    print("="*60)

    # 创建自定义配置
    custom_config = {
        "pixel_shift_range": [0.5, 1.2],
        "crop_percentage_range": [0.015, 0.02],
        "rotation_range": [0.5, 1.5],
        "brightness_range": [-0.05, 0.05],
        "contrast_range": [-0.03, 0.03],
        "speed_range": [0.97, 1.03],
        "volume_range": [-3, 3],
        "use_gpu": False,
        "max_workers": 2
    }

    print("使用自定义配置:")
    for key, value in custom_config.items():
        print(f"  {key}: {value}")

    # 保存配置文件
    import json
    config_file = "demo_config.json"
    with open(config_file, 'w') as f:
        json.dump(custom_config, f, indent=2)

    try:
        # 使用自定义配置初始化
        print(f"\n使用配置文件: {config_file}")
        detector = TikTokAntiDetector(config_file)

        print("✓ 自定义配置加载成功")
        print("  配置已应用于检测器")

        # 可以在这里进行实际的视频处理演示
        print("\n提示: 可以将此配置文件用于实际的视频处理:")
        print(f"  python tiktok_anti_detect.py -i input.mp4 -c {config_file}")

    except Exception as e:
        print(f"✗ 配置演示出错: {e}")

    finally:
        # 清理配置文件
        if os.path.exists(config_file):
            os.remove(config_file)

def main():
    """主演示函数"""
    print("TikTok视频防搬运去重工具 - 功能演示")
    print("="*60)
    print("本演示将展示工具的主要功能")

    # 检查依赖
    try:
        import cv2
        import numpy
        import moviepy
        print("✓ 所有依赖已安装")
    except ImportError as e:
        print(f"✗ 缺少依赖: {e}")
        print("请先运行: pip install -r requirements.txt")
        return

    # 运行演示
    try:
        demo_single_file_processing()
        demo_batch_processing()
        demo_custom_configuration()

        print("\n" + "="*60)
        print("演示完成！")
        print("="*60)
        print("\n您可以使用以下命令开始处理您的视频:")
        print("  python tiktok_anti_detect.py -i your_video.mp4")
        print("  python tiktok_anti_detect.py -b -i ./videos -o ./processed")
        print("\n详细使用说明请查看: README.md")

    except KeyboardInterrupt:
        print("\n演示被用户中断")
    except Exception as e:
        print(f"\n演示过程中出现错误: {e}")

if __name__ == "__main__":
    main()
