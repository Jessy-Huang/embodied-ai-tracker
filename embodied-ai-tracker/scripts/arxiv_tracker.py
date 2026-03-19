#!/usr/bin/env python3
"""
Arxiv论文检索脚本

功能：检索具身智能领域的最新Arxiv论文
输出：JSON格式的论文列表
"""

import argparse
import json
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any

try:
    import arxiv
except ImportError:
    print("Error: arxiv package not installed. Run: pip install arxiv>=1.4.0")
    sys.exit(1)


def search_papers(
    keywords: List[str],
    days: int = 7,
    max_results: int = 50,
    categories: List[str] = None
) -> List[Dict[str, Any]]:
    """
    检索Arxiv论文
    
    Args:
        keywords: 搜索关键词列表
        days: 检索最近N天的论文
        max_results: 最大返回结果数
        categories: 论文类别过滤（如cs.RO, cs.AI, cs.LG等）
    
    Returns:
        论文列表（字典格式）
    """
    # 构建搜索查询
    # Arxiv搜索语法：ti:标题, abs:摘要, au:作者, cat:类别
    keyword_query = " OR ".join([f"(all:{kw})" for kw in keywords])
    
    # 添加类别过滤
    if categories:
        category_query = " OR ".join([f"cat:{cat}" for cat in categories])
        query = f"({keyword_query}) AND ({category_query})"
    else:
        query = keyword_query
    
    # 计算日期范围
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    # 执行搜索
    search = arxiv.Search(
        query=query,
        max_results=max_results,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending
    )
    
    papers = []
    
    try:
        for result in search.results():
            # 过滤日期范围
            if result.published.replace(tzinfo=None) < start_date:
                continue
            
            paper = {
                "title": result.title,
                "authors": [author.name for author in result.authors],
                "summary": result.summary.replace("\n", " ").strip(),
                "publish_date": result.published.strftime("%Y-%m-%d"),
                "update_date": result.updated.strftime("%Y-%m-%d"),
                "arxiv_id": result.entry_id.split("/")[-1],
                "arxiv_url": result.entry_id,
                "pdf_url": result.pdf_url,
                "categories": result.categories,
                "primary_category": result.primary_category,
                "comment": result.comment if result.comment else "",
                "journal_ref": result.journal_ref if result.journal_ref else "",
                "doi": result.doi if result.doi else ""
            }
            papers.append(paper)
    
    except Exception as e:
        print(f"Error during search: {e}", file=sys.stderr)
        return []
    
    return papers


def format_output(papers: List[Dict[str, Any]], output_format: str = "json") -> str:
    """
    格式化输出结果
    
    Args:
        papers: 论文列表
        output_format: 输出格式（json或text）
    
    Returns:
        格式化后的字符串
    """
    if output_format == "json":
        return json.dumps(papers, indent=2, ensure_ascii=False)
    else:
        lines = []
        for i, paper in enumerate(papers, 1):
            lines.append(f"\n[{i}] {paper['title']}")
            lines.append(f"    Authors: {', '.join(paper['authors'][:3])}")
            if len(paper['authors']) > 3:
                lines[-1] += f" et al. ({len(paper['authors'])} authors total)"
            lines.append(f"    Published: {paper['publish_date']}")
            lines.append(f"    arXiv: {paper['arxiv_id']}")
            lines.append(f"    URL: {paper['arxiv_url']}")
            lines.append(f"    Summary: {paper['summary'][:200]}...")
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="检索具身智能领域的Arxiv论文",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 检索最近7天的论文
  python arxiv_tracker.py --days 7 --max_results 30
  
  # 自定义关键词
  python arxiv_tracker.py --keywords "robot learning,manipulation" --days 14
  
  # 指定类别
  python arxiv_tracker.py --categories cs.RO,cs.AI --max_results 50
        """
    )
    
    parser.add_argument(
        "--keywords",
        type=str,
        default="embodied AI,robotics,embodied intelligence,robot learning",
        help="搜索关键词，多个关键词用逗号分隔（默认：embodied AI,robotics,embodied intelligence,robot learning）"
    )
    
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="检索最近N天的论文（默认：7）"
    )
    
    parser.add_argument(
        "--max_results",
        type=int,
        default=50,
        help="最大返回结果数（默认：50）"
    )
    
    parser.add_argument(
        "--categories",
        type=str,
        default=None,
        help="论文类别过滤，多个类别用逗号分隔（如：cs.RO,cs.AI）"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="json",
        choices=["json", "text"],
        help="输出格式（默认：json）"
    )
    
    parser.add_argument(
        "--output_file",
        type=str,
        default=None,
        help="输出文件路径（默认：stdout）"
    )
    
    args = parser.parse_args()
    
    # 解析关键词
    keywords = [kw.strip() for kw in args.keywords.split(",")]
    
    # 解析类别
    categories = None
    if args.categories:
        categories = [cat.strip() for cat in args.categories.split(",")]
    
    # 执行搜索
    print(f"Searching Arxiv for papers from last {args.days} days...", file=sys.stderr)
    print(f"Keywords: {', '.join(keywords)}", file=sys.stderr)
    
    papers = search_papers(
        keywords=keywords,
        days=args.days,
        max_results=args.max_results,
        categories=categories
    )
    
    # 格式化输出
    output = format_output(papers, args.output)
    
    # 输出结果
    if args.output_file:
        with open(args.output_file, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Results saved to {args.output_file}", file=sys.stderr)
    else:
        print(output)
    
    print(f"Found {len(papers)} papers", file=sys.stderr)


if __name__ == "__main__":
    main()
