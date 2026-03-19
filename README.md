# Embodied AI Tracker

具身智能领域前沿动态追踪器，自动检索Arxiv论文、GitHub热门仓库，生成飞书文档报告。

## 功能特性

- **Arxiv论文追踪**：自动检索具身智能领域的最新论文，支持关键词过滤、时间范围筛选
- **GitHub仓库发现**：追踪热门开源项目，支持stars、更新时间、编程语言等筛选条件
- **飞书文档生成**：自动创建结构化的飞书文档，方便团队协作和分享
- **智能内容筛选**：基于质量标准自动筛选高价值内容
- **领域知识库**：内置具身智能领域关键词、知名机构、筛选标准等知识

## 快速开始

### 环境要求

- Python 3.7+
- 飞书账号（用于创建文档）

### 安装依赖

```bash
pip install -r requirements.txt
```

### 使用方法

#### 1. 检索Arxiv论文

```bash
python embodied-ai-tracker/scripts/arxiv_tracker.py \
  --keywords "embodied AI,robotics" \
  --days 7 \
  --max_results 30
```

#### 2. 检索GitHub仓库

```bash
python embodied-ai-tracker/scripts/github_tracker.py \
  --keywords "embodied AI,robot learning" \
  --min_stars 100 \
  --days 30 \
  --max_results 20
```

#### 3. 创建飞书文档

首次使用需要配置飞书OAuth凭证：

1. 访问 [飞书开放平台](https://open.feishu.cn/app) 创建应用
2. 在"凭证与基础信息"页面获取App ID和App Secret
3. 开通文档相关权限（docs:doc:readonly, docs:doc等）
4. 配置OAuth凭证

```bash
python embodied-ai-tracker/scripts/feishu_publisher.py \
  --title "具身智能日报-$(date +%Y%m%d)" \
  --content_file ./daily_report.json
```

## 目录结构

```
embodied-ai-tracker/
├── SKILL.md                          # Skill入口文档
├── scripts/
│   ├── arxiv_tracker.py              # Arxiv论文检索脚本
│   ├── github_tracker.py             # GitHub仓库检索脚本
│   └── feishu_publisher.py           # 飞书文档创建脚本
├── references/
│   └── embodied-ai-topics.md         # 具身智能领域知识库
└── assets/
    └── document-template.json        # 飞书文档结构模板
```

## 参数说明

### arxiv_tracker.py

| 参数 | 说明 | 默认值 |
|------|------|--------|
| --keywords | 搜索关键词（逗号分隔） | embodied AI,robotics,embodied intelligence |
| --days | 检索最近N天的论文 | 7 |
| --max_results | 最大返回结果数 | 50 |
| --categories | 论文类别过滤（如cs.RO,cs.AI） | 无 |
| --output | 输出格式（json/text） | json |

### github_tracker.py

| 参数 | 说明 | 默认值 |
|------|------|--------|
| --keywords | 搜索关键词（逗号分隔） | embodied AI,robotics,large language model |
| --min_stars | 最小star数 | 100 |
| --days | 最近N天内有更新 | 30 |
| --max_results | 最大返回结果数 | 20 |
| --sort_by | 排序方式（stars/forks/updated） | stars |
| --output | 输出格式（json/text） | json |

### feishu_publisher.py

| 参数 | 说明 | 必需 |
|------|------|------|
| --title | 文档标题 | 是 |
| --content_file | 内容JSON文件路径 | 二选一 |
| --content | 文档内容（JSON字符串） | 二选一 |
| --output | 输出格式（json/text） | 否 |

## 使用场景

### 场景1：每日例行追踪

```bash
# 检索最近1天的论文
python embodied-ai-tracker/scripts/arxiv_tracker.py --days 1 --max_results 20

# 检索最近7天的热门仓库
python embodied-ai-tracker/scripts/github_tracker.py --days 7 --min_stars 50 --max_results 15

# 创建飞书文档
python embodied-ai-tracker/scripts/feishu_publisher.py --title "具身智能日报-$(date +%Y%m%d)"
```

### 场景2：特定主题深度追踪

```bash
# 追踪"robot manipulation"相关研究
python embodied-ai-tracker/scripts/arxiv_tracker.py \
  --keywords "robot manipulation,grasping,dexterous" \
  --days 30 --max_results 50

python embodied-ai-tracker/scripts/github_tracker.py \
  --keywords "robot manipulation,grasping" \
  --min_stars 200 --days 60 --max_results 30
```

### 场景3：周报生成

```bash
# 每周一生成上周动态汇总
python embodied-ai-tracker/scripts/arxiv_tracker.py --days 7 --max_results 50
python embodied-ai-tracker/scripts/github_tracker.py --days 7 --min_stars 100 --max_results 30
```

## API速率限制

- **Arxiv API**：3秒/次请求，脚本已内置延迟控制
- **GitHub API**：未授权60次/小时，配置Token后5000次/小时
- **飞书API**：遵循官方速率限制

### GitHub Token配置（可选）

```bash
export GITHUB_TOKEN=your_personal_access_token
```

## 领域知识库

`references/embodied-ai-topics.md` 包含：

- 具身智能核心关键词
- 知名学术机构和公司列表
- 论文和仓库筛选标准
- 热门研究方向

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！
