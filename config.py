# config.py
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'github_trend.db')
CSV_EXPORT_PATH = os.path.join(BASE_DIR, 'trending_repos.csv')
JSON_EXPORT_PATH = os.path.join(BASE_DIR, 'trending_repos.json')
WEEKLY_REPORT_PATH = os.path.join(BASE_DIR, 'weekly_report.md')

# GitHub API 配置
GITHUB_API_URL = "https://api.github.com/search/repositories"
# 每次抓取数量
PER_PAGE = 50
# 排序方式（按 stars 降序模拟热门）
SORT = "stars"
ORDER = "desc"
# 查询条件：最近7天创建或更新的仓库（可选，增加新鲜度）
QUERY = "pushed:>2026-03-31"  # 实际使用时动态计算日期