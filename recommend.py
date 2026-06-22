# recommend.py
import db


def recommend_by_keyword(keyword):
    """根据关键词推荐仓库（基于名称和描述匹配）"""
    repos = db.search_repositories_by_keyword(keyword)
    if not repos:
        print(f"未找到与 '{keyword}' 相关的仓库")
        return []

    print(f"\n推荐与 '{keyword}' 相关的热门仓库（按Star数排序）:\n")
    for i, repo in enumerate(repos[:10], 1):
        print(f"{i}. {repo['name']} - ⭐ {repo['stars']} - {repo['language']}")
        print(f"   描述: {repo['description'][:100]}")
        print(f"   链接: {repo['url']}\n")
    return repos