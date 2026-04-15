#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键安装脚本 - TikTok防检测工具
"""

import os
import sys
import subprocess
import platform
import shutil
from pathlib import Path

def print_banner():
    """打印安装横幅"""
    print("=" * 60)
    print("  TikTok视频防搬运去重工具 - 一键安装脚本")
    print("=" * 60)
    print()

def check_python_version():
    """检查Python版本"""
    print("检查Python版本...")
    version = sys.version_info
    if version.major == 3 and 7 <= version.minor <= 11:
        print(f"✓ Python {version.major}.{version.minor}.{version.micro} 符合要求")
        return True
    else:
        print(f"✗ Python {version.major}.{version.minor}.{version.micro} 不符合要求")
        print("需要Python 3.7-3.11版本")
        return False

def check_ffmpeg():
    """检查FFmpeg是否安装"""
    print("\n检查FFmpeg...")
    try:
        result = subprocess.run(['ffmpeg', '-version'],
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"✓ FFmpeg已安装: {version_line}")
            return True
        else:
            print("✗ FFmpeg检查失败")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("✗ FFmpeg未安装或不在PATH中")
        return False

def install_ffmpeg():
    """安装FFmpeg"""
    print("\n安装FFmpeg...")
    system = platform.system().lower()

    if system == "darwin":  # macOS
        print("检测到macOS系统")
        try:
            # 检查Homebrew
            brew_check = subprocess.run(['brew', '--version'],
                                      capture_output=True, text=True)
            if brew_check.returncode == 0:
                print("使用Homebrew安装FFmpeg...")
                result = subprocess.run(['brew', 'install', 'ffmpeg'],
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✓ FFmpeg安装成功")
                    return True
                else:
                    print("✗ Homebrew安装FFmpeg失败")
                    print(result.stderr)
            else:
                print("✗ Homebrew未安装，请先安装Homebrew")
                print("访问: https://brew.sh/")
        except Exception as e:
            print(f"✗ 安装FFmpeg时出错: {e}")

    elif system == "linux":  # Linux
        print("检测到Linux系统")
        try:
            # 检查包管理器
            if shutil.which('apt'):  # Ubuntu/Debian
                print("使用apt安装FFmpeg...")
                subprocess.run(['sudo', 'apt', 'update'], check=True)
                result = subprocess.run(['sudo', 'apt', 'install', '-y', 'ffmpeg'],
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✓ FFmpeg安装成功")
                    return True
            elif shutil.which('yum'):  # CentOS/RHEL
                print("使用yum安装FFmpeg...")
                result = subprocess.run(['sudo', 'yum', 'install', '-y', 'ffmpeg'],
                                      capture_output=True, text=True)
                if result.returncode == 0:
                    print("✓ FFmpeg安装成功")
                    return True
            else:
                print("✗ 未找到支持的包管理器")
        except Exception as e:
            print(f"✗ 安装FFmpeg时出错: {e}")

    elif system == "windows":  # Windows
        print("检测到Windows系统")
        print("请手动安装FFmpeg:")
        print("1. 访问 https://ffmpeg.org/download.html")
        print("2. 下载Windows版本")
        print("3. 解压并添加到系统PATH环境变量")
        print("4. 重新运行此安装脚本")

    return False

def install_python_dependencies():
    """安装Python依赖"""
    print("\n安装Python依赖...")

    requirements_file = "requirements.txt"
    if not os.path.exists(requirements_file):
        print(f"✗ 找不到依赖文件: {requirements_file}")
        return False

    try:
        print("使用pip安装依赖...")
        result = subprocess.run([sys.executable, '-m', 'pip', 'install', '-r', requirements_file],
                              capture_output=True, text=True)

        if result.returncode == 0:
            print("✓ Python依赖安装成功")
            return True
        else:
            print("✗ Python依赖安装失败")
            print(result.stderr)
            return False

    except Exception as e:
        print(f"✗ 安装依赖时出错: {e}")
        return False

def check_gpu_support():
    """检查GPU支持"""
    print("\n检查GPU支持...")
    try:
        # 检查NVIDIA GPU
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
        if result.returncode == 0:
            print("✓ 检测到NVIDIA GPU")
            print("提示: 可以安装CUDA版本的cupy以获得GPU加速")
            print("安装命令: pip install cupy-cuda11x 或 cupy-cuda12x")
            return True
        else:
            print("未检测到NVIDIA GPU，将使用CPU处理")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError):
        print("未检测到NVIDIA GPU，将使用CPU处理")
        return False

def create_shortcuts():
    """创建快捷方式"""
    print("\n创建快捷方式...")
    system = platform.system().lower()

    if system == "windows":
        # Windows快捷方式
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            shortcut_path = os.path.join(desktop, "TikTok防检测工具.bat")

            with open(shortcut_path, 'w') as f:
                f.write(f'@echo off\n')
                f.write(f'cd /d "{os.getcwd()}"\n')
                f.write(f'python tiktok_anti_detect.py %*\n')
                f.write(f'pause\n')

            print(f"✓ 已创建桌面快捷方式: {shortcut_path}")
        except Exception as e:
            print(f"✗ 创建快捷方式失败: {e}")

    elif system in ["darwin", "linux"]:
        # macOS/Linux快捷方式
        try:
            desktop = os.path.join(os.path.expanduser("~"), "Desktop")
            if os.path.exists(desktop):
                shortcut_path = os.path.join(desktop, "TikTok防检测工具.command")

                with open(shortcut_path, 'w') as f:
                    f.write(f'#!/bin/bash\n')
                    f.write(f'cd "{os.getcwd()}"\n')
                    f.write(f'python3 tiktok_anti_detect.py "$@"\n')
                    f.write(f'read -p "按回车键继续..."\n')

                os.chmod(shortcut_path, 0o755)
                print(f"✓ 已创建桌面快捷方式: {shortcut_path}")
        except Exception as e:
            print(f"✗ 创建快捷方式失败: {e}")

def run_test():
    """运行测试"""
    print("\n运行功能测试...")
    try:
        if os.path.exists("test_tool.py"):
            result = subprocess.run([sys.executable, 'test_tool.py'],
                                  capture_output=True, text=True, timeout=60)

            if result.returncode == 0:
                print("✓ 功能测试通过")
                return True
            else:
                print("✗ 功能测试失败")
                print(result.stdout)
                print(result.stderr)
                return False
        else:
            print("⚠ 测试文件不存在，跳过测试")
            return True

    except subprocess.TimeoutExpired:
        print("✗ 功能测试超时")
        return False
    except Exception as e:
        print(f"✗ 功能测试异常: {e}")
        return False

def print_usage():
    """打印使用说明"""
    print("\n" + "=" * 60)
    print("  安装完成！使用说明")
    print("=" * 60)
    print()
    print("基本用法:")
    print("  python tiktok_anti_detect.py -i input.mp4")
    print("  python tiktok_anti_detect.py -b -i ./videos -o ./processed")
    print()
    print("常用命令:")
    print("  # 处理单个文件")
    print("  python tiktok_anti_detect.py -i video.mp4 -o output.mp4")
    print()
    print("  # 批量处理")
    print("  python tiktok_anti_detect.py -b -i ./input_folder -o ./output_folder")
    print()
    print("  # 查看帮助")
    print("  python tiktok_anti_detect.py --help")
    print()
    print("详细文档请查看: README.md")
    print()

def main():
    """主安装函数"""
    print_banner()

    # 检查Python版本
    if not check_python_version():
        sys.exit(1)

    # 检查FFmpeg
    if not check_ffmpeg():
        print("\nFFmpeg是必需的，正在尝试安装...")
        if not install_ffmpeg():
            print("\n✗ FFmpeg安装失败，请手动安装后重试")
            sys.exit(1)

    # 安装Python依赖
    if not install_python_dependencies():
        print("\n✗ Python依赖安装失败")
        sys.exit(1)

    # 检查GPU支持
    check_gpu_support()

    # 创建快捷方式
    create_shortcuts()

    # 运行测试
    if not run_test():
        print("\n⚠ 功能测试失败，但安装可能仍然成功")
        print("您可以手动测试工具功能")

    # 打印使用说明
    print_usage()

    print("🎉 安装完成！")
    return 0

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n安装被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n安装过程中出现错误: {e}")
        sys.exit(1)
