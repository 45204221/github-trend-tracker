# tracker.py
import requests
import re
from datetime import datetime, timedelta
from config import GITHUB_API_URL, PER_PAGE, SORT, ORDER, QUERY
import db
import certifi

class GitHubTrendTracker:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'GitHubTrendTracker/1.0'})
        # 跳过 SSL 验证（解决证书问题）
        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        self.verify = False

    def fetch_by_keyword(self, keyword, per_page=50):
        """
        根据用户输入的关键词抓取仓库（按 star 数降序，限定在仓库名中匹配）
        返回仓库列表，与 fetch_trending_repos 格式一致
        """
        if not keyword or not keyword.strip():
            return []
        # 构建查询：只搜索仓库名中包含该关键词（不区分大小写）
        query = f"{keyword.strip()} in:name"
        params = {
            'q': query,
            'sort': 'stars',
            'order': 'desc',
            'per_page': per_page
        }
        try:
            response = self.session.get(GITHUB_API_URL, params=params, verify=self.verify, timeout=10)
            response.raise_for_status()
            data = response.json()
            repos = []
            for item in data.get('items', []):
                description = item.get('description') or ''
                description = re.sub(r'\s+', ' ', description).strip()
                repo_info = {
                    'id': item['id'],
                    'name': item['name'],
                    'full_name': item['full_name'],
                    'url': item['html_url'],
                    'description': description,
                    'language': item.get('language') or 'Unknown',
                    'stars': item['stargazers_count'],
                    'forks': item['forks_count'],
                    'last_fetched': datetime.now().isoformat()
                }
                repos.append(repo_info)
            return repos
        except Exception as e:
            print(f"关键词抓取失败: {e}")
            import traceback
            traceback.print_exc()
            return []

    def fetch_trending_repos(self, since_days=7):
        # 使用 %Y 得到四位数年份
        date_limit = (datetime.now() - timedelta(days=since_days)).strftime('%Y-%m-%d')
        query = f"pushed:>{date_limit}"
        params = {
            'q': query,
            'sort': SORT,
            'order': ORDER,
            'per_page': PER_PAGE
        }

        import urllib3
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
        response = self.session.get(GITHUB_API_URL, params=params, verify=False)
        response.raise_for_status()
        data = response.json()

        repos = []
        for item in data.get('items', []):
            import re
            description = item.get('description') or ''
            description = re.sub(r'\s+', ' ', description).strip()

            repo_info = {
                'id': item['id'],
                'name': item['name'],
                'full_name': item['full_name'],
                'url': item['html_url'],
                'description': description,
                'language': item.get('language') or 'Unknown',
                'stars': item['stargazers_count'],
                'forks': item['forks_count'],
                'last_fetched': datetime.now().isoformat()
            }
            repos.append(repo_info)
        return repos

    def update_database(self, repos):
        """将抓取的数据存入数据库（增量更新）"""
        fetched_at = datetime.now().isoformat()
        for repo in repos:
            repo_id = db.save_repository(repo)
            # 保存历史快照
            db.save_history(repo_id, repo['stars'], repo['forks'], fetched_at)

    def run_once(self, since_days=7):
        """执行一次完整抓取并更新数据库"""
        print("开始抓取GitHub热门仓库...")
        repos = self.fetch_trending_repos(since_days)
        print(f"抓取到 {len(repos)} 个仓库")
        self.update_database(repos)
        print("数据库更新完成")
        return repos