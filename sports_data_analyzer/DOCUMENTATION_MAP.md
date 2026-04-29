# Sports Data Analyzer - Documentation Map

## 📚 文档地图

本包包含完整的文档系统，帮助您快速上手和使用体育数据分析器。

### 🗺️ 文档导航

#### 1. 快速开始 (5分钟上手)
**文件**: `README.md`
- 项目概述和重要声明
- 30秒快速开始
- 核心组件介绍
- 关键功能概览

**适用**: 新手入门，快速了解包的基本功能

#### 2. 模块详细指南 (深入理解)
**文件**: `MODULE_GUIDE.md`
- 完整的包结构说明
- 每个模块的详细功能介绍
- 使用示例和最佳实践
- 常见工作流程
- 错误处理和性能优化

**适用**: 想要深入理解每个模块功能的开发者

#### 3. 外部文档 (补充资源)

**英文完整文档**: `../SPORTS_ANALYZER_README.md`
- 最详细的英文文档
- 完整的安装和使用指南
- 高级用法示例

**中文使用说明**: `../中文使用说明.md`
- 完整的中文使用指南
- 详细的安装步骤
- 各种功能的具体示例
- 学习要点和重要提醒

**快速参考指南**: `../快速参考指南.md`
- 快速上手指南
- 常用代码片段
- 核心类快速参考
- 常见问题解决

## 🎯 使用路径推荐

### 新手路径 (推荐)
1. **第1步**: 阅读 `README.md` (5分钟)
2. **第2步**: 运行 `../example_usage.py` 看实际效果
3. **第3步**: 运行 `../test_sports_analyzer.py` 验证安装
4. **第4步**: 查看 `../快速参考指南.md` 获取常用代码片段

### 深入学习路径
1. **第1步**: 完成新手路径
2. **第2步**: 阅读 `MODULE_GUIDE.md` 了解模块详情
3. **第3步**: 查看 `../中文使用说明.md` 获取详细教程
4. **第4步**: 阅读源代码注释了解实现细节

### 开发者路径
1. **第1步**: 阅读 `MODULE_GUIDE.md`
2. **第2步**: 查看源代码和注释
3. **第3步**: 运行测试用例
4. **第4步**: 参考 `../SPORTS_ANALYZER_README.md` 的高级用法

## 📖 文档内容概览

### README.md 包含
```
- ⚠️ 重要声明 (教育用途)
- 🚀 快速开始代码
- 📦 安装说明
- 🎯 核心组件使用示例
- 📊 主要功能介绍
- 🎓 教育价值说明
- ⚠️ 免责声明
```

### MODULE_GUIDE.md 包含
```
- 📋 包结构总览
- 📊 data_collectors 模块详解
- 🔍 analysis 模块详解
- 🎯 models 模块详解
- 🛠 utils 模块详解
- 📝 导入模式
- 🔄 常见工作流程
- ⚙️ 配置和设置
- 🔧 错误处理
- 🚀 性能考虑
- 🧪 测试指南
- 🔗 集成示例
- ✅ 最佳实践
```

## 🔍 快速查找指南

### 需要计算期望值?
查看: `README.md` 第3节 或 `../快速参考指南.md` 第1节

### 需要凯利投注规模?
查看: `README.md` 第4节 或 `../快速参考指南.md` 第2节

### 需要套利检测?
查看: `README.md` 第5节 或 `../快速参考指南.md` 第3节

### 需要赔率转换?
查看: `../快速参考指南.md` 第4节

### 需要了解模块结构?
查看: `MODULE_GUIDE.md` 第1-5节

### 需要工作流程示例?
查看: `MODULE_GUIDE.md` 第7节 "Common Workflows"

### 需要错误处理?
查看: `MODULE_GUIDE.md` 第9节 "Error Handling"

## 🚀 快速代码示例

### 从包内文档开始
```python
# 1. 查看 README.md 中的快速开始
from sports_data_analyzer import OddsAnalyzer, BettingModel

# 2. 初始化分析器
analyzer = OddsAnalyzer()
model = BettingModel(bankroll=1000.0)

# 3. 计算期望值
from sports_data_analyzer.utils import create_mock_odds_data
mock_data = create_mock_odds_data(5)
ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)
```

## 📞 获取帮助

### 1. 查看包内文档
```bash
# 在 Python 中查看
import sports_data_analyzer
help(sports_data_analyzer)
```

### 2. 运行示例
```bash
cd ..
python example_usage.py
```

### 3. 运行测试
```bash
cd ..
python test_sports_analyzer.py
```

### 4. 查看日志
```bash
tail -f sports_analyzer.log
```

## 🔗 相关文件位置

```
项目根目录/
├── sports_data_analyzer/           # 主包目录
│   ├── README.md                  # 快速开始 (包内)
│   ├── MODULE_GUIDE.md            # 模块详细指南 (包内)
│   ├── DOCUMENTATION_MAP.md        # 本文档 (包内)
│   └── ...                        # 源代码文件
├── SPORTS_ANALYZER_README.md       # 完整英文文档
├── 中文使用说明.md                 # 完整中文文档
├── 快速参考指南.md                 # 快速参考
├── example_usage.py                # 示例脚本
└── test_sports_analyzer.py         # 测试脚本
```

## 💡 使用建议

1. **新手**: 从 `README.md` 开始，然后运行示例
2. **进阶用户**: 阅读 `MODULE_GUIDE.md` 了解详细信息
3. **中文用户**: 同时参考 `../中文使用说明.md`
4. **快速查询**: 使用 `../快速参考指南.md`
5. **开发者**: 深入阅读源代码和 `MODULE_GUIDE.md`

## 🎓 学习目标

通过阅读这些文档，您将学会：
- ✅ 如何使用体育数据分析器
- ✅ 概率论和期望值计算
- ✅ 风险管理和凯利准则
- ✅ 套利机会识别
- ✅ 市场效率分析
- ✅ 趋势识别和统计分析

---

**提示**: 建议先阅读 `README.md` 快速上手，然后根据需要查阅其他文档深入学习特定功能。