#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试脚本 - 验证TikTok防检测工具功能
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tiktok_anti_detect import TikTokAntiDetector
import logging

def create_test_video(output_path: str, duration: int = 5, size: tuple = (640, 480)):
    """创建测试视频文件"""
    import cv2
    import numpy as np

    # 创建简单的测试视频
    fps = 30
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, size)

    for i in range(duration * fps):
        # 创建渐变背景
        frame = np.zeros((size[1], size[0], 3), dtype=np.uint8)

        # 随时间变化的渐变
        progress = i / (duration * fps)
        frame[:, :, 0] = int(255 * progress)  # Blue
        frame[:, :, 1] = int(255 * (1 - abs(progress - 0.5) * 2))  # Green
        frame[:, :, 2] = int(255 * (1 - progress))  # Red

        # 添加一些动态元素
        center_x = int(size[0] * 0.5 + size[0] * 0.3 * np.sin(progress * 4 * np.pi))
        center_y = int(size[1] * 0.5 + size[1] * 0.3 * np.cos(progress * 4 * np.pi))

        cv2.circle(frame, (center_x, center_y), 20, (255, 255, 255), -1)

        out.write(frame)

    out.release()
    print(f"测试视频已创建: {output_path}")


def test_single_file_processing():
    """测试单文件处理功能"""
    print("\n=== 测试单文件处理 ===")

    # 创建测试文件
    test_dir = tempfile.mkdtemp()
    input_video = os.path.join(test_dir, "test_input.mp4")
    output_video = os.path.join(test_dir, "test_output.mp4")

    try:
        # 创建测试视频
        create_test_video(input_video, duration=3, size=(640, 480))

        # 初始化检测器
        detector = TikTokAntiDetector()

        # 测试单文件处理
        print(f"处理输入文件: {input_video}")
        success = detector.process_single_file(input_video, output_video)

        if success:
            print(f"✓ 单文件处理成功")
            print(f"  输入: {os.path.getsize(input_video)} 字节")
            print(f"  输出: {os.path.getsize(output_video)} 字节")

            # 验证输出文件存在且可读
            if os.path.exists(output_video):
                print(f"✓ 输出文件验证成功")
            else:
                print(f"✗ 输出文件不存在")
                return False
        else:
            print(f"✗ 单文件处理失败")
            return False

        return True

    except Exception as e:
        print(f"✗ 单文件处理异常: {e}")
        return False

    finally:
        # 清理测试文件
        shutil.rmtree(test_dir, ignore_errors=True)


def test_batch_processing():
    """测试批量处理功能"""
    print("\n=== 测试批量处理 ===")

    # 创建测试目录
    test_dir = tempfile.mkdtemp()
    input_dir = os.path.join(test_dir, "input")
    output_dir = os.path.join(test_dir, "output")

    try:
        os.makedirs(input_dir)
        os.makedirs(output_dir)

        # 创建多个测试视频
        test_files = []
        for i in range(3):
            video_path = os.path.join(input_dir, f"test_{i}.mp4")
            create_test_video(video_path, duration=2, size=(640, 480))
            test_files.append(video_path)

        print(f"创建了 {len(test_files)} 个测试视频")

        # 初始化检测器
        detector = TikTokAntiDetector()

        # 测试批量处理
        print(f"批量处理目录: {input_dir}")
        processed, errors = detector.process_batch(input_dir, output_dir)

        print(f"批量处理结果: 成功 {processed} 个，失败 {errors} 个")

        # 验证输出文件
        output_files = [f for f in os.listdir(output_dir) if f.endswith('.mp4')]
        print(f"输出文件数量: {len(output_files)}")

        if processed > 0 and len(output_files) == processed:
            print(f"✓ 批量处理成功")
            return True
        else:
            print(f"✗ 批量处理失败")
            return False

    except Exception as e:
        print(f"✗ 批量处理异常: {e}")
        return False

    finally:
        # 清理测试文件
        shutil.rmtree(test_dir, ignore_errors=True)


def test_configuration_loading():
    """测试配置加载功能"""
    print("\n=== 测试配置加载 ===")

    try:
        # 测试默认配置
        detector1 = TikTokAntiDetector()
        print(f"✓ 默认配置加载成功")

        # 测试自定义配置
        config_path = os.path.join(tempfile.gettempdir(), "test_config.json")
        test_config = {
            "pixel_shift_range": [0.5, 1.0],
            "speed_range": [0.98, 1.02],
            "use_gpu": False
        }

        import json
        with open(config_path, 'w') as f:
            json.dump(test_config, f)

        detector2 = TikTokAntiDetector(config_path)
        print(f"✓ 自定义配置加载成功")

        # 清理
        os.remove(config_path)

        return True

    except Exception as e:
        print(f"✗ 配置加载异常: {e}")
        return False


def test_video_format_detection():
    """测试视频格式检测"""
    print("\n=== 测试视频格式检测 ===")

    try:
        detector = TikTokAntiDetector()

        # 测试支持的视频格式
        supported_formats = ['.mp4', '.avi', '.mov', '.mkv']
        unsupported_formats = ['.txt', '.jpg', '.pdf']

        for fmt in supported_formats:
            if detector._is_video_file(f"test{fmt}"):
                print(f"✓ {fmt} 格式检测正确")
            else:
                print(f"✗ {fmt} 格式检测失败")
                return False

        for fmt in unsupported_formats:
            if not detector._is_video_file(f"test{fmt}"):
                print(f"✓ {fmt} 格式检测正确")
            else:
                print(f"✗ {fmt} 格式检测失败")
                return False

        return True

    except Exception as e:
        print(f"✗ 格式检测异常: {e}")
        return False


def main():
    """主测试函数"""
    print("TikTok防检测工具功能测试")
    print("=" * 50)

    # 设置日志级别
    logging.getLogger().setLevel(logging.WARNING)

    tests = [
        ("视频格式检测", test_video_format_detection),
        ("配置加载", test_configuration_loading),
        ("单文件处理", test_single_file_processing),
        ("批量处理", test_batch_processing),
    ]

    results = []

    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"✗ {test_name} 测试异常: {e}")
            results.append((test_name, False))

    # 显示测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)

    passed = 0
    for test_name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{test_name:.<20} {status}")
        if result:
            passed += 1

    print(f"\n总计: {passed}/{len(results)} 测试通过")

    if passed == len(results):
        print("🎉 所有测试通过！工具功能正常。")
        return 0
    else:
        print("⚠️  部分测试失败，请检查错误信息。")
        return 1


if __name__ == "__main__":
    sys.exit(main())
