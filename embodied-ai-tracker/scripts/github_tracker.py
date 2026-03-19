#!/usr/bin/env python3
"""
GitHub仓库检索脚本

功能：检索具身智能领域的热门GitHub仓库
输出：JSON格式的仓库列表
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any

try:
    import requests
except ImportError:
    print("Error: requests package not installed. Run: pip install requests>=2.28.0")
    sys.exit(1)


def search_repositories(
    keywords: List[str],
    min_stars: int = 100,
    days: int = 30,
    max_results: int = 20,
    sort_by: str = "stars",
    github_token: str = None
) -> List[Dict[str, Any]]:
    """
    检索GitHub仓库
    
    Args:
        keywords: 搜索关键词列表
        min_stars: 最小star数
        days: 最近N天内有更新
        max_results: 最大返回结果数
        sort_by: 排序方式（stars, forks, updated）
        github_token: GitHub Personal Access Token（可选，提升速率限制）
    
    Returns:
        仓库列表（字典格式）
    """
    # 构建搜索查询
    # GitHub搜索语法：stars:>100 pushed:>2024-01-01
    date_threshold = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    
    keyword_query = " ".join(keywords)
    query = f"{keyword_query} stars:>={min_stars} pushed:>={date_threshold}"
    
    # 设置请求头
    headers = {
        "Accept": "application/vnd.github.v3+json"
    }
    
    if github_token:
        headers["Authorization"] = f"token {github_token}"
    
    # GitHub API端点
    url = "https://api.github.com/search/repositories"
    
    params = {
        "q": query,
        "sort": sort_by,
        "order": "desc",
        "per_page": min(max_results, 100)  # GitHub API限制每页最多100条
    }
    
    repos = []
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=30)
        
        # 检查HTTP状态码
        if response.status_code == 403:
            rate_limit = response.headers.get("X-RateLimit-Remaining", "unknown")
            reset_time = response.headers.get("X-RateLimit-Reset", "unknown")
            print(f"Error: GitHub API rate limit exceeded. Remaining: {rate_limit}, Reset at: {reset_time}", file=sys.stderr)
            print("Tip: Set GITHUB_TOKEN environment variable to increase rate limit.", file=sys.stderr)
            return []
        
        if response.status_code >= 400:
            print(f"Error: HTTP request failed with status {response.status_code}", file=sys.stderr)
            print(f"Response: {response.text}", file=sys.stderr)
            return []
        
        data = response.json()
        
        for item in data.get("items", []):
            repo = {
                "name": item["name"],
                "full_name": item["full_name"],
                "description": item["description"] if item["description"] else "",
                "stars": item["stargazers_count"],
                "forks": item["forks_count"],
                "watchers": item["watchers_count"],
                "open_issues": item["open_issues_count"],
                "language": item["language"] if item["language"] else "Unknown",
                "license": item["license"]["spdx_id"] if item.get("license") else "No license",
                "created_at": item["created_at"],
                "updated_at": item["updated_at"],
                "pushed_at": item["pushed_at"],
                "github_url": item["html_url"],
                "clone_url": item["clone_url"],
                "homepage": item["homepage"] if item["homepage"] else "",
                "is_fork": item["fork"],
                "archived": item.get("archived", False),
                "disabled": item.get("disabled", False),
                "topics": item.get("topics", []),
                "owner": {
                    "login": item["owner"]["login"],
                    "type": item["owner"]["type"],
                    "avatar_url": item["owner"]["avatar_url"]
                }
            }
            repos.append(repo)
    
    except requests.exceptions.RequestException as e:
        print(f"Error: Network request failed: {e}", file=sys.stderr)
        return []
    
    except json.JSONDecodeError as e:
        print(f"Error: Failed to parse JSON response: {e}", file=sys.stderr)
        return []
    
    except Exception as e:
        print(f"Error: Unexpected error: {e}", file=sys.stderr)
        return []
    
    return repos


def format_output(repos: List[Dict[str, Any]], output_format: str = "json") -> str:
    """
    格式化输出结果
    
    Args:
        repos: 仓库列表
        output_format: 输出格式（json或text）
    
    Returns:
        格式化后的字符串
    """
    if output_format == "json":
        return json.dumps(repos, indent=2, ensure_ascii=False)
    else:
        lines = []
        for i, repo in enumerate(repos, 1):
            lines.append(f"\n[{i}] {repo['full_name']}")
            lines.append(f"    Stars: {repo['stars']:,} | Forks: {repo['forks']:,} | Language: {repo['language']}")
            lines.append(f"    Updated: {repo['pushed_at'][:10]}")
            lines.append(f"    URL: {repo['github_url']}")
            if repo['description']:
                lines.append(f"    Description: {repo['description'][:150]}...")
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="检索具身智能领域的GitHub仓库",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 检索最近30天的热门仓库
  python github_tracker.py --days 30 --min_stars 100 --max_results 20
  
  # 自定义关键词
  python github_tracker.py --keywords "robot manipulation,sim-to-real" --min_stars 200
  
  # 使用GitHub Token提升速率限制
  export GITHUB_TOKEN=your_token_here
  python github_tracker.py --max_results 50
        """
    )
    
    parser.add_argument(
        "--keywords",
        type=str,
        default="embodied AI,robotics,large language model,robot learning",
        help="搜索关键词，多个关键词用逗号分隔（默认：embodied AI,robotics,large language model,robot learning）"
    )
    
    parser.add_argument(
        "--min_stars",
        type=int,
        default=100,
        help="最小star数（默认：100）"
    )
    
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="最近N天内有更新（默认：30）"
    )
    
    parser.add_argument(
        "--max_results",
        type=int,
        default=20,
        help="最大返回结果数（默认：20）"
    )
    
    parser.add_argument(
        "--sort_by",
        type=str,
        default="stars",
        choices=["stars", "forks", "updated"],
        help="排序方式（默认：stars）"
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
    
    # 获取GitHub Token（可选）
    github_token = os.getenv("GITHUB_TOKEN")
    if github_token:
        print("Using GitHub Token for higher rate limit", file=sys.stderr)
    
    # 执行搜索
    print(f"Searching GitHub for repositories updated in last {args.days} days...", file=sys.stderr)
    print(f"Keywords: {', '.join(keywords)}", file=sys.stderr)
    print(f"Minimum stars: {args.min_stars}", file=sys.stderr)
    
    repos = search_repositories(
        keywords=keywords,
        min_stars=args.min_stars,
        days=args.days,
        max_results=args.max_results,
        sort_by=args.sort_by,
        github_token=github_token
    )
    
    # 格式化输出
    output = format_output(repos, args.output)
    
    # 输出结果
    if args.output_file:
        with open(args.output_file, "w", encoding="utf-8") as f:
            f.write(output)
        print(f"Results saved to {args.output_file}", file=sys.stderr)
    else:
        print(output)
    
    print(f"Found {len(repos)} repositories", file=sys.stderr)


if __name__ == "__main__":
    main()
