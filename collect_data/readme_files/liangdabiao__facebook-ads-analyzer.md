# Facebook Ads Analyzer

智能 Facebook 广告数据分析工具，基于不同广告目标自动评估广告表现，提供优化建议和投放策略。

## 项目概述

Facebook Ads Analyzer 是一个专业的广告数据分析系统，能够：
- 自动分析 Facebook Ads Manager 导出的 CSV 数据
- 根据不同广告目标（互动/转化/流量）智能评估广告表现
- 识别最佳和最差广告
- 生成详细的诊断报告和优化建议
- 提供数据驱动的投放策略方案

## 核心原理

### 1. 智能评分系统

系统采用**加权综合评分算法**，根据不同广告目标动态调整指标权重：

#### 互动目标（Interaction）
```
综合得分 = 消息成本(40%) + 消息数量(30%) + CTR(15%) + CPC(10%) + 互动率(5%)
```
- 适用于：WhatsApp 消息、Messenger 对话等
- 核心关注：单次消息成本、消息对话数量

#### 转化目标（Conversion）
```
综合得分 = 转化率(35%) + CPA(30%) + CTR(15%) + CPC(10%) + 互动率(10%)
```
- 适用于：表单提交、购买转化等
- 核心关注：转化率、单次转化成本

#### 流量目标（Traffic）
```
综合得分 = CTR(40%) + CPC(30%) + CPM(15%) + 互动率(10%) + 覆盖人数(5%)
```
- 适用于：网站访问、应用下载等
- 核心关注：点击率、单次点击成本

### 2. 广告评级机制

根据综合得分自动将广告分为三个等级：

| 评级 | 得分范围 | 占比 | 操作建议 |
|------|---------|------|---------|
| 🟢 优秀 | > 47分 | Top 20% | 增加预算 30-50%，拓展受众 |
| 🟡 中等 | 26-47分 | Middle 60% | A/B 测试，优化定向 |
| 🔴 差 | < 26分 | Bottom 20% | 暂停或重新设计 |

### 3. 智能诊断引擎

系统自动分析广告表现，识别问题并提供针对性建议：

**优秀广告诊断**：
- 识别优势指标（高 CTR、低 CPC、低消息成本）
- 提供扩展建议（增加预算、拓展受众、A/B 测试）

**中等广告诊断**：
- 识别待优化指标
- 提供改进建议（测试新素材、优化受众、细化定位）

**差广告诊断**：
- 识别核心问题（低 CTR、高 CPC、无转化、无消息）
- 提供具体改进方向（更换素材、重新定位、暂停投放）

### 4. 数据驱动的判断标准

系统基于实际数据分布制定判断标准：

- **消息成本阈值**：基于数据分位数分析，超过 P75 分位数视为偏高
- **消息转化率阈值**：低于 P25 分位数视为偏低
- **CTR 阈值**：低于 2% 视为偏低，高于 5% 视为优秀
- **CPC 阈值**：高于 $2.0 视为偏高，低于 $1.0 视为优秀

## 快速开始

### 前置要求

```bash
安装好 claude code
```

### 基本使用

1. **准备数据**：从 Facebook Ads Manager 导出 CSV 文件
2. **指定目标**：明确广告目标（互动/转化/流量）
3. **运行分析**：



### 使用 Claude 自动分析


```bash
你：  对 data23.csv进行facebook广告分析
CC :  工作....
```

直接告诉 Claude 你的需求：

```
请分析这个 Facebook 广告数据：data23.csv
我的广告目标是增加消息对话（互动目标）
```

Claude 会自动：
1. 识别你的广告目标
2. 加载并处理数据
3. 应用对应的权重配置
4. 生成分析报告和优化建议

## 功能特性

### 核心指标计算

| 指标 | 说明 | 计算公式 |
|------|------|---------|
| CTR | 点击率 | 点击量 / 展示次数 × 100% |
| CPC | 单次点击费用 | 花费 / 点击量 |
| CPM | 千次展示费用 | 花费 / 展示次数 × 1000 |
| 转化率 | 转化比例 | 潜在客户 / 点击量 × 100% |
| 消息成本 | 单次消息费用 | 花费 / 消息对话次数 |
| 互动率 | 互动比例 | 公共主页互动 / 展示次数 × 100% |

### 数据聚合

系统自动按广告维度聚合数据：
- 账户名称
- 广告系列名称
- 广告组名称
- 广告名称
- 国家/地区

聚合指标包括：
- 总花费、总展示次数、总点击量
- 总互动、总潜在客户、总消息
- 投放天数、平均频次

### 报告生成

系统生成三个文件：

1. **results.csv** - 详细分析结果
   - 每个广告的完整指标
   - 综合得分和评级
   - 排名和分类

2. **analysis_report.md** - 完整分析报告
   - 核心指标汇总
   - Top 10 最佳广告
   - Bottom 10 最差广告
   - 立即行动建议
   - 优秀/差广告详细分析

3. **strategy_proposal.md** - 投放策略方案
   - 保守策略
   - 平衡策略
   - 激进策略

## 技术架构

### 项目结构

```
facebook-ads-analyzer/
├── scripts/
│   ├── analyzer.py          # 主分析器（核心）
│   ├── preprocessor.py      # 数据预处理
│   ├── metrics.py           # 指标计算
│   ├── diagnostic.py        # 诊断和建议
│   └── reporter.py          # 报告生成
├── SKILL.md                 # Skill 定义
├── QUICKSTART.md            # 快速开始指南
├── EXAMPLES.md              # 使用示例
└── REFERENCE.md             # API 参考
```

### 核心类

#### FacebookAdsAnalyzer
主分析器，协调整个分析流程：

```python
class FacebookAdsAnalyzer:
    def __init__(self, goal: str = None)
    def load_data(self, file_path: str)
    def analyze(self) -> Dict
    def generate_report(self, output_dir: str = None)
```

#### DataPreprocessor
数据预处理模块：

```python
class DataPreprocessor:
    def process(self, file_path: str) -> Tuple[pd.DataFrame, Dict]
    def validate_columns(self, df: pd.DataFrame) -> bool
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame
```

#### MetricsCalculator
指标计算模块：

```python
class MetricsCalculator:
    def calculate_all_metrics(self, df: pd.DataFrame) -> pd.DataFrame
    def aggregate_by_ad(self, df: pd.DataFrame) -> pd.DataFrame
    def calculate_composite_score(self, df: pd.DataFrame) -> pd.DataFrame
    def classify_ads(self, df: pd.DataFrame) -> pd.DataFrame
```

#### AdDiagnostic
诊断和建议模块：

```python
class AdDiagnostic:
    def recommend_excellent_ads(self, df: pd.DataFrame) -> List[Dict]
    def recommend_medium_ads(self, df: pd.DataFrame) -> List[Dict]
    def recommend_poor_ads(self, df: pd.DataFrame) -> List[Dict]
    def diagnose_ad(self, row: pd.Series, goal: str) -> List[str]
```

#### ReportGenerator
报告生成模块：

```python
class ReportGenerator:
    def generate_report(self, analysis_results: Dict, output_dir: str = None)
    def _generate_core_indicators(self, df: pd.DataFrame) -> str
    def _generate_top_bottom_ads(self, df: pd.DataFrame) -> str
    def _generate_immediate_actions(self, df: pd.DataFrame, goal: str) -> str
```

### 分析流程

```
1. 数据加载
   ↓
2. 数据验证和清洗
   ↓
3. 指标计算（CTR, CPC, CPM, 转化率, 消息成本等）
   ↓
4. 按广告维度聚合
   ↓
5. 应用目标权重配置
   ↓
6. 计算综合得分
   ↓
7. 广告评级（优秀/中等/差）
   ↓
8. 问题诊断和建议
   ↓
9. 生成报告
```

## 使用示例

### 示例 1：互动目标分析

```bash
python analyzer.py data23.csv results.csv --goal interaction
```

**输出重点**：
- 消息成本分析
- 消息转化率评估
- 互动效果诊断
- 基于消息指标的优化建议

### 示例 2：转化目标分析

```bash
python analyzer.py data23.csv results.csv --goal conversion
```

**输出重点**：
- 转化率分析
- CPA（转化成本）评估
- 转化效果诊断
- 基于转化指标的优化建议

### 示例 3：流量目标分析

```bash
python analyzer.py data23.csv results.csv --goal traffic
```

**输出重点**：
- CTR 分析
- CPC 评估
- 流量效果诊断
- 基于流量指标的优化建议

## 数据格式要求

### CSV 文件格式

从 Facebook Ads Manager 导出的 CSV 文件，需包含以下列：

**必需列**：
- 账户名称
- 广告系列名称
- 广告组名称
- 广告名称
- 单日
- 国家/地区
- 展示次数
- 已花费金额 (USD)

**可选列**（用于增强分析）：
- 点击量（全部）
- 点击率（全部）
- 单次点击费用（全部）
- 公共主页互动
- 潜在客户人数
- 消息对话发起次数
- 频次
- 链接点击量

### 编码要求

- UTF-8 编码（推荐）
- UTF-8 with BOM（Facebook 默认导出格式）

## 常见问题

### Q: 如何选择广告目标？

**A: 根据你的业务目标选择**：

- 选择 **互动目标**：如果你关注消息对话、WhatsApp 消息等互动行为
- 选择 **转化目标**：如果你关注表单提交、购买等转化行为
- 选择 **流量目标**：如果你关注网站访问、应用下载等流量行为

### Q: 为什么需要指定广告目标？

**A: 不同目标关注不同的指标**：

- 互动目标：关注消息成本、消息数量
- 转化目标：关注转化率、CPA
- 流量目标：关注 CTR、CPC

指定目标后，系统会应用对应的权重配置，提供更准确的分析和建议。

### Q: 评分标准如何确定？

**A: 基于数据驱动的统计分析**：

- 分析实际数据的分布情况
- 使用分位数（P25, P75）确定阈值
- 结合行业经验调整
- 不同目标有不同的评级阈值

### Q: 如何解读分析报告？

**A: 按以下顺序阅读**：

1. **核心指标汇总** - 了解整体表现
2. **Top 10 最佳广告** - 识别成功案例
3. **Bottom 10 最差广告** - 发现问题广告
4. **立即行动** - 优先处理事项
5. **优秀/差广告详细分析** - 深入理解原因
6. **投放策略方案** - 制定行动计划

### Q: 如何应用优化建议？

**A: 按优先级执行**：

**立即行动**（本周内）：
- 暂停差广告
- 增加优秀广告预算
- 修复明显问题

**短期优化**（2-4 周）：
- A/B 测试中等广告
- 优化受众定向
- 轮换素材

**长期策略**（1-3 个月）：
- 拓展相似受众
- 测试新的广告创意
- 优化投放策略

## 最佳实践

### 1. 定期分析

建议每周进行一次分析，跟踪广告表现趋势。

### 2. 数据质量

确保 CSV 文件：
- 来自同一时间周期
- 包含完整的广告数据
- 使用正确的列名

### 3. 目标明确

始终明确你的广告目标，选择对应的分析模式。

### 4. 行动导向

将分析结果转化为具体行动，持续优化广告表现。

### 5. 记录变化

记录每次优化和调整，跟踪效果，形成最佳实践。

## 技术支持

### 文档

- [QUICKSTART.md](.claude/skills/facebook-ads-analyzer/QUICKSTART.md) - 5 分钟快速上手
- [EXAMPLES.md](.claude/skills/facebook-ads-analyzer/EXAMPLES.md) - 详细使用示例
- [REFERENCE.md](.claude/skills/facebook-ads-analyzer/REFERENCE.md) - 完整 API 参考

### 故障排除

**问题：列名不匹配**
- 解决：确保 CSV 来自 Facebook Ads Manager，使用中文列名

**问题：结果为空**
- 解决：检查 CSV 文件是否有数据行（不只是表头）

**问题：编码错误**
- 解决：确保 CSV 使用 UTF-8 编码

**问题：评分不合理**
- 解决：检查是否指定了正确的广告目标

## 许可证

本项目仅供学习和研究使用。

## 更新日志

### v1.0.0 (2026-01-10)
- 初始版本发布
- 支持三种广告目标（互动/转化/流量）
- 智能评分系统
- 自动诊断和建议
- 完整的报告生成
