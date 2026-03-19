---
name: embodied-ai-tracker
description: 自动追踪具身智能领域前沿动态，包括Arxiv论文、GitHub热门仓库及各大公司/实验室进展，整理生成飞书文档；当用户需要追踪具身智能领域最新研究、获取领域前沿动态或定期生成技术报告时使用
dependency:
  python:
    - arxiv>=1.4.0
    - requests>=2.28.0
    - python-dateutil>=2.8.0
---

# 具身智能前沿追踪器

## 任务目标
- 本 Skill 用于：每日自动追踪具身智能领域的前沿研究动态
- 能力包含：Arxiv论文检索、GitHub热门仓库发现、行业动态汇总、飞书文档生成
- 触发条件：用户需要获取具身智能领域最新进展、定期生成技术报告、追踪特定研究方向

## 前置准备

### 依赖安装
```bash
pip install arxiv>=1.4.0 requests>=2.28.0 python-dateutil>=2.8.0
```

### 凭证配置
- **飞书文档授权**：首次使用时需配置飞书OAuth凭证（CLIENT_ID和CLIENT_SECRET）
- **GitHub Token（可选）**：提升API速率限制，可在环境变量中配置 `GITHUB_TOKEN`

## 操作步骤

### 标准流程

#### 步骤1：检索Arxiv论文
调用 `scripts/arxiv_tracker.py` 检索近期发表的具身智能相关论文。

**参数说明**：
- `--keywords`：搜索关键词，多个关键词用逗号分隔（默认：`embodied AI,robotics,embodied intelligence`）
- `--days`：检索最近N天的论文（默认：7）
- `--max_results`：最大返回结果数（默认：50）

**执行示例**：
```bash
python scripts/arxiv_tracker.py --keywords "embodied AI,robot learning" --days 7 --max_results 30
```

**输出**：JSON格式的论文列表，包含标题、作者、摘要、发布日期、链接等信息。

#### 步骤2：检索GitHub热门仓库
调用 `scripts/github_tracker.py` 检索具身智能相关的热门开源项目。

**参数说明**：
- `--keywords`：搜索关键词（默认：`embodied AI,robotics,large language model`）
- `--min_stars`：最小star数（默认：100）
- `--days`：最近N天内有更新（默认：30）
- `--max_results`：最大返回结果数（默认：20）

**执行示例**：
```bash
python scripts/github_tracker.py --keywords "embodied AI,robotics" --min_stars 100 --days 30 --max_results 20
```

**输出**：JSON格式的仓库列表，包含名称、描述、stars数、更新时间、链接等信息。

#### 步骤3：智能体内容筛选与总结
智能体根据以下标准筛选和总结关键内容：

**论文筛选标准**：
- 优先选择顶级会议/期刊论文（CVPR、ICRA、CoRL、RSS等）
- 关注知名实验室/公司（Stanford、MIT、OpenAI、DeepMind、Tesla等）
- 评估论文创新性、实用性和影响力
- 提取核心贡献和技术亮点

**仓库筛选标准**：
- Stars数和近期增长趋势
- 代码质量和文档完整性
- 社区活跃度和维护状态
- 与具身智能的相关性

**总结框架**：
- 标题和核心问题
- 技术方案和创新点
- 实验结果或应用场景
- 局限性和未来方向

#### 步骤4：生成飞书文档
调用 `scripts/feishu_publisher.py` 创建飞书文档并发送给用户。

**参数说明**：
- `--title`：文档标题（默认：`具身智能前沿动态-[日期]`）
- `--content_file`：内容JSON文件路径（智能体根据前述步骤生成）

**执行示例**：
```bash
python scripts/feishu_publisher.py --title "具身智能前沿动态-20250118" --content_file ./daily_report.json
```

**输出**：飞书文档URL，用户可直接访问。

### 可选分支

#### 分支A：仅检索论文
当用户只需要论文信息时，仅执行步骤1和步骤3。

#### 分支B：自定义关键词追踪
用户可指定特定的研究方向（如"robot manipulation"、"sim-to-real"），在步骤1和步骤2中使用自定义关键词。

#### 分支C：补充公司/实验室动态
智能体使用网络搜索功能，检索特定公司/实验室的最新动态：
- 搜索关键词：`[公司名] embodied AI latest news`
- 重点关注：产品发布、技术博客、开源项目、学术论文

## 资源索引

### 必要脚本
- [scripts/arxiv_tracker.py](scripts/arxiv_tracker.py)：Arxiv论文检索脚本
- [scripts/github_tracker.py](scripts/github_tracker.py)：GitHub仓库检索脚本
- [scripts/feishu_publisher.py](scripts/feishu_publisher.py)：飞书文档创建脚本

### 领域参考
- [references/embodied-ai-topics.md](references/embodied-ai-topics.md)：具身智能领域知识库
  - 核心关键词和主题
  - 知名公司/实验室列表
  - 筛选和评估标准

### 输出资产
- [assets/document-template.json](assets/document-template.json)：飞书文档结构模板
  - 章节组织规范
  - 内容格式示例

## 注意事项

### API速率限制
- **Arxiv API**：3秒/次请求，脚本已内置延迟控制
- **GitHub API**：未授权60次/小时，配置Token后5000次/小时
- **飞书API**：遵循官方速率限制，建议避免频繁调用

### 内容质量保证
- 智能体应优先选择高质量、高相关性的内容
- 避免包含重复或低价值的信息
- 确保总结准确反映原文核心观点

### 凭证安全
- 所有凭证通过环境变量或OAuth流程获取
- 脚本中不硬编码任何敏感信息
- 飞书OAuth token自动刷新，无需手动维护

### 错误处理
- 若API调用失败，脚本会返回明确的错误信息
- 智能体应根据错误提示调整参数或重试
- 若飞书文档创建失败，可将内容以Markdown格式提供给用户

## 使用示例

### 示例1：每日例行追踪
```bash
# 1. 检索论文
python scripts/arxiv_tracker.py --days 1 --max_results 20

# 2. 检索仓库
python scripts/github_tracker.py --days 7 --min_stars 50 --max_results 15

# 3. 智能体筛选和总结（自然语言指导）
# 智能体根据返回结果，筛选最具价值的5篇论文和5个仓库，生成总结

# 4. 创建飞书文档
python scripts/feishu_publisher.py --title "具身智能日报-$(date +%Y%m%d)"
```

### 示例2：特定主题深度追踪
```bash
# 追踪"robot manipulation"相关研究
python scripts/arxiv_tracker.py --keywords "robot manipulation,grasping,dexterous" --days 30 --max_results 50
python scripts/github_tracker.py --keywords "robot manipulation,grasping" --min_stars 200 --days 60 --max_results 30
```

### 示例3：周报生成
```bash
# 每周一生成上周动态汇总
python scripts/arxiv_tracker.py --days 7 --max_results 50
python scripts/github_tracker.py --days 7 --min_stars 100 --max_results 30
# 智能体整合内容，生成结构化周报
```
