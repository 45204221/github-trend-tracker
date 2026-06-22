# main.py
import sys
import argparse
from tracker import GitHubTrendTracker
from report import export_csv, export_json, plot_star_trend, plot_language_distribution, generate_weekly_report
from recommend import recommend_by_keyword
import db


def main():
    parser = argparse.ArgumentParser(description='GitHub热门仓库追踪器')
    parser.add_argument('--fetch', action='store_true', help='执行一次抓取并更新数据库')
    parser.add_argument('--schedule', action='store_true', help='启动定时抓取任务（交互式间隔）')
    parser.add_argument('--export-csv', action='store_true', help='导出CSV报告')
    parser.add_argument('--export-json', action='store_true', help='导出JSON报告')
    parser.add_argument('--plot-trend', nargs='*', help='绘制star趋势图，可指定仓库名')
    parser.add_argument('--plot-lang', action='store_true', help='绘制语言分布饼图')
    parser.add_argument('--weekly', action='store_true', help='生成Markdown周报')
    parser.add_argument('--recommend', type=str, help='根据关键词推荐仓库')
    parser.add_argument('--gui', action='store_true', help='启动图形界面模式')
    parser.add_argument('--keyword', type=str, help='根据关键词抓取仓库并存入数据库')

    args = parser.parse_args()

    # 如果指定了 --gui 或者没有任何参数（且不是其他命令），则启动 GUI
    if args.gui or (len(sys.argv) == 1):
        from gui import run_gui
        run_gui()
        return

    # 原有命令行模式
    db.init_db()

    if args.fetch:
        tracker = GitHubTrendTracker()
        tracker.run_once()
    elif args.schedule:
        from scheduler import start_scheduler_interactive
        start_scheduler_interactive()
    elif args.export_csv:
        export_csv()
    elif args.export_json:
        export_json()
    elif args.plot_trend is not None:
        plot_star_trend(args.plot_trend if args.plot_trend else None)
    elif args.plot_lang:
        plot_language_distribution()
    elif args.weekly:
        generate_weekly_report()
    elif args.recommend:
        recommend_by_keyword(args.recommend)


    elif args.keyword:

        tracker = GitHubTrendTracker()

        repos = tracker.fetch_by_keyword(args.keyword)

        if repos:

            tracker.update_database(repos)

            print(f"关键词 '{args.keyword}' 抓取完成，共 {len(repos)} 个仓库")

        else:

            print("未抓取到任何仓库")

    else:
        parser.print_help()

if __name__ == '__main__':
    main()