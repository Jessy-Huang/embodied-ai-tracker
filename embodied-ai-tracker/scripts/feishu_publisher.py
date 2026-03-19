#!/usr/bin/env python3
"""
飞书文档发布脚本

功能：创建飞书文档并返回访问链接
授权：OAuth（需要用户配置CLIENT_ID和CLIENT_SECRET）
"""

import argparse
import json
import os
import sys
from typing import Dict, Any, List

try:
    from coze_workload_identity import requests
except ImportError:
    print("Error: coze_workload_identity not available. Please ensure the runtime environment is properly configured.", file=sys.stderr)
    sys.exit(1)


# 飞书API配置
FEISHU_API_BASE = "https://open.feishu.cn/open-apis"

# Skill ID（构建时确定）
SKILL_ID = "7618968713751969832"


def get_access_token() -> str:
    """
    从环境变量获取飞书访问令牌
    
    Returns:
        访问令牌
    """
    credential_key = f"COZE_FEISHU_DOC_{SKILL_ID}"
    access_token = os.getenv(credential_key)
    
    if not access_token:
        raise ValueError(
            f"Missing Feishu OAuth credentials. "
            f"Please configure the 'feishu_doc' credential. "
            f"Expected environment variable: {credential_key}"
        )
    
    return access_token


def create_document(
    access_token: str,
    title: str,
    content: Dict[str, Any]
) -> Dict[str, Any]:
    """
    创建飞书文档
    
    Args:
        access_token: 访问令牌
        title: 文档标题
        content: 文档内容（JSON格式，遵循assets/document-template.json的结构）
    
    Returns:
        创建结果（包含文档ID和URL）
    """
    url = f"{FEISHU_API_BASE}/docx/v1/documents"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # 构建文档创建请求
    # 飞书文档API需要先创建文档，再添加内容
    payload = {
        "title": title
    }
    
    try:
        # 步骤1：创建空文档
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        
        if response.status_code >= 400:
            raise Exception(f"Failed to create document: HTTP {response.status_code}, {response.text}")
        
        data = response.json()
        code = data.get("code", 0)
        if code != 0:
            raise Exception(f"Feishu API error[{code}]: {data.get('msg', 'Unknown error')}")
        
        document_id = data.get("data", {}).get("document", {}).get("document_id")
        if not document_id:
            raise Exception("Failed to get document_id from response")
        
        # 步骤2：添加文档内容
        document_url = f"https://feishu.cn/docx/{document_id}"
        
        # 构建文档内容块
        blocks = build_document_blocks(content)
        
        if blocks:
            # 批量创建内容块
            blocks_url = f"{FEISHU_API_BASE}/docx/v1/documents/{document_id}/blocks/batch_create"
            
            blocks_payload = {
                "index": 0,
                "children": blocks
            }
            
            blocks_response = requests.post(blocks_url, headers=headers, json=blocks_payload, timeout=30)
            
            if blocks_response.status_code >= 400:
                print(f"Warning: Failed to add content blocks: HTTP {blocks_response.status_code}", file=sys.stderr)
            else:
                blocks_data = blocks_response.json()
                if blocks_data.get("code", 0) != 0:
                    print(f"Warning: Content blocks error: {blocks_data.get('msg', 'Unknown error')}", file=sys.stderr)
        
        return {
            "document_id": document_id,
            "document_url": document_url,
            "title": title,
            "status": "created"
        }
    
    except requests.exceptions.RequestException as e:
        raise Exception(f"Network request failed: {e}")
    
    except Exception as e:
        raise Exception(f"Failed to create document: {e}")


def build_document_blocks(content: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    将JSON内容转换为飞书文档块格式
    
    Args:
        content: 文档内容（JSON格式）
    
    Returns:
        飞书文档块列表
    """
    blocks = []
    
    # 添加标题块（H1）
    if content.get("title"):
        blocks.append({
            "block_type": 3,  # heading1
            "heading1": {
                "elements": [{"text_run": {"content": content["title"]}}]
            }
        })
    
    # 遍历章节
    for section in content.get("sections", []):
        # 章节标题（H2）
        blocks.append({
            "block_type": 4,  # heading2
            "heading2": {
                "elements": [{"text_run": {"content": section.get("title", "")}}]
            }
        })
        
        # 章节内容
        section_id = section.get("id", "")
        
        if section_id == "overview":
            # 概览部分：添加概要信息
            overview_content = section.get("content", {})
            overview_text = f"本期共追踪 {overview_content.get('total_papers', 0)} 篇论文，{overview_content.get('total_repos', 0)} 个GitHub仓库。"
            blocks.append({
                "block_type": 2,  # text
                "text": {
                    "elements": [{"text_run": {"content": overview_text}}]
                }
            })
            
            # 添加亮点列表
            highlights = overview_content.get("key_highlights", [])
            for highlight in highlights:
                blocks.append({
                    "block_type": 12,  # bullet
                    "bullet": {
                        "elements": [{"text_run": {"content": f"• {highlight}"}}]
                    }
                })
        
        elif section_id in ["papers", "github_repos", "industry_news"]:
            # 论文、仓库、新闻部分
            for subsection in section.get("subsections", []):
                # 子章节标题（H3）
                blocks.append({
                    "block_type": 5,  # heading3
                    "heading3": {
                        "elements": [{"text_run": {"content": subsection.get("title", "")}}]
                    }
                })
                
                # 添加项目列表
                for item in subsection.get("items", []):
                    item_block = format_item_block(item, section_id)
                    if item_block:
                        blocks.extend(item_block)
    
    return blocks


def format_item_block(item: Dict[str, Any], section_type: str) -> List[Dict[str, Any]]:
    """
    格式化单个项目为飞书文档块
    
    Args:
        item: 项目数据
        section_type: 章节类型（papers/github_repos/industry_news）
    
    Returns:
        文档块列表
    """
    blocks = []
    
    if section_type == "papers":
        # 论文格式
        title = item.get("title", "")
        authors = ", ".join(item.get("authors", [])[:3])
        arxiv_id = item.get("arxiv_id", "")
        summary = item.get("summary", {}).get("problem", "") or item.get("summary", "")[:300]
        
        blocks.append({
            "block_type": 2,  # text
            "text": {
                "elements": [
                    {"text_run": {"content": f"📌 {title}", "text_element_style": {"bold": True}}},
                    {"text_run": {"content": f"\n作者: {authors}\narXiv: {arxiv_id}\n摘要: {summary}..."}}
                ]
            }
        })
    
    elif section_type == "github_repos":
        # 仓库格式
        name = item.get("full_name", "")
        stars = item.get("stars", 0)
        description = item.get("description", "")[:200]
        url = item.get("github_url", "")
        
        blocks.append({
            "block_type": 2,  # text
            "text": {
                "elements": [
                    {"text_run": {"content": f"⭐ {name}", "text_element_style": {"bold": True}}},
                    {"text_run": {"content": f"\nStars: {stars:,}\n描述: {description}\n链接: {url}"}}
                ]
            }
        })
    
    elif section_type == "industry_news":
        # 新闻格式
        title = item.get("title", "")
        source = item.get("source", "")
        summary = item.get("summary", "")[:200]
        
        blocks.append({
            "block_type": 2,  # text
            "text": {
                "elements": [
                    {"text_run": {"content": f"📰 {title}", "text_element_style": {"bold": True}}},
                    {"text_run": {"content": f"\n来源: {source}\n摘要: {summary}"}}
                ]
            }
        })
    
    return blocks


def main():
    parser = argparse.ArgumentParser(
        description="创建飞书文档",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 创建文档
  python feishu_publisher.py --title "具身智能日报-20250118" --content_file ./daily_report.json
  
  # 直接传递JSON内容
  python feishu_publisher.py --title "测试文档" --content '{"title":"测试","sections":[]}'
        """
    )
    
    parser.add_argument(
        "--title",
        type=str,
        required=True,
        help="文档标题"
    )
    
    parser.add_argument(
        "--content_file",
        type=str,
        default=None,
        help="内容JSON文件路径（与--content二选一）"
    )
    
    parser.add_argument(
        "--content",
        type=str,
        default=None,
        help="文档内容（JSON字符串，与--content_file二选一）"
    )
    
    parser.add_argument(
        "--output",
        type=str,
        default="json",
        choices=["json", "text"],
        help="输出格式（默认：json）"
    )
    
    args = parser.parse_args()
    
    # 读取内容
    if args.content_file:
        try:
            with open(args.content_file, "r", encoding="utf-8") as f:
                content = json.load(f)
        except Exception as e:
            print(f"Error: Failed to read content file: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.content:
        try:
            content = json.loads(args.content)
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON content: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Error: Please provide either --content_file or --content", file=sys.stderr)
        sys.exit(1)
    
    # 获取访问令牌
    try:
        access_token = get_access_token()
        print("Successfully obtained access token", file=sys.stderr)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    
    # 创建文档
    try:
        result = create_document(access_token, args.title, content)
        
        if args.output == "json":
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(f"\nDocument created successfully!")
            print(f"Title: {result['title']}")
            print(f"URL: {result['document_url']}")
            print(f"Document ID: {result['document_id']}")
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
