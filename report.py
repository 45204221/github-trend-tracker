# report.py
import csv
import json
import matplotlib.pyplot as plt
import matplotlib

matplotlib.use('Agg')  # 非交互式后端，适合脚本运行
from datetime import datetime, timedelta
from config import CSV_EXPORT_PATH, JSON_EXPORT_PATH, WEEKLY_REPORT_PATH
import db


def export_csv(repos=None):
    """导出当前热门仓库为CSV"""
    if repos is None:
        repos = db.get_repositories()
    with open(CSV_EXPORT_PATH, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'full_name', 'stars', 'forks', 'language', 'description', 'url'])
        writer.writeheader()
        for repo in repos:
            writer.writerow({
                'name': repo['name'],
                'full_name': repo['full_name'],
                'stars': repo['stars'],
                'forks': repo['forks'],
                'language': repo['language'],
                'description': repo['description'],
                'url': repo['url']
            })
    print(f"CSV导出完成: {CSV_EXPORT_PATH}")


def export_json(repos=None):
    """导出当前热门仓库为JSON"""
    if repos is None:
        repos = db.get_repositories()
    with open(JSON_EXPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(repos, f, indent=2, ensure_ascii=False)
    print(f"JSON导出完成: {JSON_EXPORT_PATH}")


def plot_star_trend(repo_names=None):
    """
    绘制指定仓库的star历史趋势图
    如果没有指定，则绘制star数最多的前5个仓库
    """
    history = db.get_all_history()
    if not history:
        print("暂无历史数据，请先运行抓取任务")
        return

    # 如果没有指定仓库，取最新stars最高的前5个
    if repo_names is None:
        repos = db.get_repositories(limit=5)
        repo_names = [r['name'] for r in repos]

    plt.figure(figsize=(12, 6))
    for name in repo_names:
        if name in history:
            data = history[name]
            dates = [d['date'][:10] for d in data]  # 只取日期部分
            stars = [d['stars'] for d in data]
            plt.plot(dates, stars, marker='o', label=name)

    plt.xlabel('日期')
    plt.ylabel('Star数')
    plt.title('热门仓库Star趋势')
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig('star_trend.png')
    plt.show()
    print("趋势图已保存为 star_trend.png")


def plot_language_distribution():
    """绘制语言分布饼图"""
    repos = db.get_repositories()
    lang_count = {}
    for repo in repos:
        lang = repo['language']
        lang_count[lang] = lang_count.get(lang, 0) + 1

    if not lang_count:
        print("无数据")
        return

    plt.figure(figsize=(10, 8))
    labels = list(lang_count.keys())
    sizes = list(lang_count.values())
    plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title('热门仓库语言分布')
    plt.axis('equal')
    plt.savefig('language_dist.png')
    plt.show()
    print("语言分布图已保存为 language_dist.png")


def generate_weekly_report():
    """生成Markdown格式周报"""
    repos = db.get_repositories(limit=20)  # 取前20热门
    history = db.get_all_history()

    # 计算本周新增仓库（简单逻辑：last_fetched在最近7天内且历史记录少）
    week_ago = (datetime.now() - timedelta(days=7)).isoformat()
    new_repos = [r for r in repos if r['last_fetched'] > week_ago]

    # 计算star增长最快的仓库（需要历史数据，比较首尾）
    growth = []
    for name, hist in history.items():
        if len(hist) >= 2:
            start_stars = hist[0]['stars']
            end_stars = hist[-1]['stars']
            growth.append((name, end_stars - start_stars))
    growth.sort(key=lambda x: x[1], reverse=True)
    top_growth = growth[:5]

    with open(WEEKLY_REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write("# GitHub 热门仓库周报\n\n")
        f.write(f"生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        f.write("## 🔥 本周最热仓库 TOP20\n\n")
        f.write("| 排名 | 仓库名 | Star数 | 语言 | 描述 |\n")
        f.write("|------|--------|--------|------|------|\n")
        for i, repo in enumerate(repos[:20], 1):
            desc = repo['description'][:50] + '...' if len(repo['description']) > 50 else repo['description']
            f.write(f"| {i} | [{repo['name']}]({repo['url']}) | {repo['stars']} | {repo['language']} | {desc} |\n")

        f.write("\n## 🆕 本周新增热门仓库\n\n")
        if new_repos:
            for repo in new_repos:
                f.write(f"- [{repo['name']}]({repo['url']}) - ⭐ {repo['stars']}\n")
        else:
            f.write("无新增仓库\n")

        f.write("\n## 📈 Star增长最快 TOP5\n\n")
        for name, delta in top_growth:
            f.write(f"- {name}: +{delta} stars\n")

        f.write("\n## 📊 语言分布\n\n")
        f.write("![语言分布图](language_dist.png)\n")
        f.write("\n## 📉 Star趋势示例\n\n")
        f.write("![趋势图](star_trend.png)\n")

    print(f"周报已生成: {WEEKLY_REPORT_PATH}")