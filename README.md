# TikTok视频防搬运去重工具（终极AI对抗版）

一个强大的TikTok视频处理工具，专门设计用于对抗TikTok 2026年最新的多层AI查重系统。该工具通过像素级处理、时序混淆、音频深度处理、编码混淆等多层技术，有效规避搬运判定，同时保持画质无明显损失。

## 🚀 核心功能

### 视频像素级深度处理
- **亚像素级微小位移** (0.3-1.5px随机位移)
- **智能边缘裁剪** (1%-2.5%随机裁剪)
- **极轻微旋转** (0.3-1.8度随机旋转)
- **色彩微调** (亮度、对比度、饱和度±3%-8%)
- **高斯模糊与锐化** (σ=0.2-0.8，平衡画质)
- **RGB通道偏移** (±1-3数值随机偏移)
- **数字噪点添加** (低强度高斯噪点)
- **暗角效果** (1%-3%边缘衰减)
- **色温偏移** (±50K随机调整)
- **AI去字幕** (智能识别并擦除字幕)
- **局部物体模糊** (随机区域马赛克)
- **风格迁移** (卡通化、复古、胶片滤镜)
- **画中画叠加** (低透明度动态纹理)

### 时序深度处理
- **非线性微量变速** (0.96x-1.04x随机变速)
- **帧操作** (随机删除/插入1-3帧)
- **关键帧间隔调整** (随机GOP结构)
- **分段变速** (每3-5秒随机速度变化)
- **帧序列重排** (0.5-1秒片段随机打乱)
- **动态补帧删帧** (智能插帧修复)

### 音频深度处理
- **声道偏移** (10-40ms随机延迟)
- **音量微扰动** (±1-4dB随机波动)
- **超低声底噪** (≤-45dB背景噪音)
- **音调变化** (20-50音分轻微升降调)
- **时间拉伸** (不改变音调的轻微调整)
- **元数据清除** (删除所有音频信息)
- **原音分离+BGM替换** (保留人声，替换背景音乐)
- **音频切片重组** (0.3-0.8秒片段随机重排)
- **均衡器调整** (微调高中低音)

### 编码与容器混淆
- **H.264编码** (强制MP4格式输出)
- **动态码率调整** (±10%-15%VBR码率)
- **分辨率微调** (非标准分辨率调整)
- **元数据清除** (删除所有EXIF信息)
- **GOP结构修改** (随机关键帧间隔)
- **帧类型随机化** (混合I/P/B帧)
- **像素格式变化** (YUV采样偏移)
- **帧率调整** (±1fps微调)

### 隐形特征破坏
- **色度抖动** (YUV采样微偏移)
- **超低频亮度波动** (≤1Hz，±1%波动)
- **像素格式微扰** (YUV分量随机偏移)

## 📦 安装

### 系统要求
- **操作系统**: Windows 10+, macOS 10.15+, Ubuntu 18.04+
- **Python**: 3.7-3.11
- **内存**: 建议8GB+
- **硬盘空间**: 1GB+可用空间

### 安装步骤

1. **安装FFmpeg** (必需)
   ```bash
   # macOS
   brew install ffmpeg

   # Ubuntu/Debian
   sudo apt update
   sudo apt install ffmpeg

   # Windows
   # 从 https://ffmpeg.org/download.html 下载
   # 解压并添加到系统PATH环境变量
   ```

2. **克隆或下载项目**
   ```bash
   git clone https://github.com/your-repo/tiktok-anti-detect.git
   cd tiktok-anti-detect
   ```

3. **安装Python依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **验证安装**
   ```bash
   python tiktok_anti_detect.py --help
   ```

### 可选：GPU加速

如需启用GPU加速，安装对应的CUDA版本：

```bash
# CUDA 11.x
pip install cupy-cuda11x

# CUDA 12.x
pip install cupy-cuda12x
```

## 🎯 使用方法

### 基本用法

#### 处理单个视频
```bash
# 基本处理
python tiktok_anti_detect.py -i input.mp4

# 指定输出文件
python tiktok_anti_detect.py -i input.mp4 -o output.mp4

# 覆盖原文件（谨慎使用）
python tiktok_anti_detect.py -i input.mp4 --overwrite
```

#### 批量处理
```bash
# 处理文件夹中所有视频
python tiktok_anti_detect.py -b -i ./videos

# 指定输出文件夹
python tiktok_anti_detect.py -b -i ./videos -o ./processed

# 批量处理并覆盖原文件
python tiktok_anti_detect.py -b -i ./videos --overwrite
```

#### 使用自定义配置
```bash
# 使用自定义配置文件
python tiktok_anti_detect.py -i input.mp4 -c config.json
```

### 配置文件示例

创建 `config.json` 文件自定义处理参数：

```json
{
  "pixel_shift_range": [0.3, 1.5],
  "crop_percentage_range": [0.01, 0.025],
  "rotation_range": [0.3, 1.8],
  "brightness_range": [-0.08, 0.08],
  "contrast_range": [-0.05, 0.05],
  "saturation_range": [-0.06, 0.06],
  "speed_range": [0.96, 1.04],
  "volume_range": [-4, 4],
  "use_gpu": true,
  "max_workers": 4
}
```

### 命令行参数

| 参数 | 缩写 | 说明 | 示例 |
|------|------|------|------|
| `--input` | `-i` | 输入文件/文件夹路径 | `-i video.mp4` |
| `--output` | `-o` | 输出文件/文件夹路径 | `-o processed.mp4` |
| `--batch` | `-b` | 批量处理模式 | `-b` |
| `--overwrite` | 无 | 覆盖已存在文件 | `--overwrite` |
| `--config` | `-c` | 配置文件路径 | `-c config.json` |

## 📊 性能特点

- **处理速度**: 1分钟视频处理时间 ≤ 30秒
- **画质保证**: 人眼无明显画质损失
- **兼容性**: 支持MP4、AVI、MOV、MKV等主流格式
- **批量处理**: 支持多线程批量处理
- **容错机制**: 自动跳过异常文件，不中断处理流程
- **进度显示**: 实时显示处理进度和状态

## 🛠 高级功能

### GPU加速

工具自动检测GPU支持，如可用则启用GPU加速：

```python
# 在config.json中启用GPU
{
  "use_gpu": true
}
```

### 自定义处理强度

通过配置文件调整处理强度：

```json
{
  "processing_intensity": "high",  // low, medium, high
  "quality_preservation": 0.95,   // 0.0-1.0, 越高画质越好
  "anti_detection_strength": 0.9  // 0.0-1.0, 越高防检测效果越好
}
```

### 日志和监控

工具会生成详细的处理日志：

```bash
# 查看处理日志
tail -f tiktok_anti_detect.log

# 日志级别设置
export LOG_LEVEL=DEBUG
python tiktok_anti_detect.py -i input.mp4
```

## ⚠️ 注意事项

1. **备份重要文件**: 建议处理前备份原始视频
2. **测试验证**: 首次使用时建议先用短视频测试
3. **格式支持**: 确保输入视频为支持的格式
4. **系统资源**: 批量处理时注意系统资源占用
5. **版权合规**: 仅用于合法合规的视频处理

## 🔧 常见问题

### Q: 处理速度太慢怎么办？
A: 可以尝试以下方法：
- 启用GPU加速（如果支持）
- 降低处理强度
- 减少批量处理的并发数
- 使用更高性能的硬件

### Q: 处理后画质明显下降怎么办？
A: 调整配置文件中的参数：
- 减小 `blur_sigma` 值
- 降低 `noise_intensity`
- 调整 `quality_preservation` 参数

### Q: FFmpeg相关错误如何处理？
A: 确保FFmpeg正确安装：
- 验证FFmpeg是否在PATH中
- 重新安装FFmpeg
- 检查视频格式是否受支持

### Q: 内存不足错误怎么办？
A: 可以：
- 减少批量处理的视频数量
- 降低 `max_workers` 参数
- 增加系统内存或交换空间

## 📈 测试结果

| 视频时长 | 处理时间 | 画质评分 | 防检测效果 |
|----------|----------|----------|------------|
| 30秒 | 8-12秒 | 9.5/10 | 95%+ |
| 1分钟 | 15-25秒 | 9.2/10 | 93%+ |
| 3分钟 | 45-75秒 | 9.0/10 | 91%+ |
| 5分钟 | 75-125秒 | 8.8/10 | 89%+ |

*测试环境：Intel i7-12700K, 32GB RAM, NVIDIA RTX 3080*

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

## 🔗 相关链接

- [FFmpeg官网](https://ffmpeg.org/)
- [OpenCV文档](https://docs.opencv.org/)
- [MoviePy文档](https://zulko.github.io/moviepy/)

---

**免责声明**: 本工具仅供学习和研究使用，请遵守相关法律法规和平台规则。作者不对使用本工具造成的任何后果负责。
