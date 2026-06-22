# scheduler.py
import schedule
import time
import signal
import sys
from tracker import GitHubTrendTracker

# 全局标志，用于控制定时循环是否继续
scheduler_running = True


def job():
    """定时执行的任务：抓取并更新数据库"""
    print("\n[定时任务] 开始抓取 GitHub 热门仓库...")
    tracker = GitHubTrendTracker()
    try:
        repos = tracker.fetch_trending_repos()
        tracker.update_database(repos)
        print(f"[定时任务] 抓取完成，共 {len(repos)} 个仓库")
    except Exception as e:
        print(f"[定时任务] 抓取失败: {e}")


def signal_handler(sig, frame):
    """处理 Ctrl+C 信号，优雅退出定时循环"""
    global scheduler_running
    print("\n定时任务已由用户终止。")
    scheduler_running = False
    # 不调用 sys.exit()，让函数返回上层菜单


def start_scheduler_interactive():
    """启动定时调度器（交互式输入间隔，支持 Ctrl+C 返回）"""
    global scheduler_running
    scheduler_running = True

    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)

    # 交互输入间隔（分钟）
    while True:
        try:
            interval = int(input("请输入定时抓取的时间间隔（分钟，必须是正整数）："))
            if interval <= 0:
                print("间隔必须是正整数，请重新输入。")
                continue
            break
        except ValueError:
            print("输入无效，请输入一个整数。")

    # 先立即执行一次
    print("立即执行第一次抓取...")
    job()

    # 设置定时任务
    schedule.every(interval).minutes.do(job)
    print(f"\n定时任务已启动，每 {interval} 分钟抓取一次")
    print("按 Ctrl+C 可以随时停止定时任务并返回主菜单\n")

    # 定时循环
    while scheduler_running:
        schedule.run_pending()
        time.sleep(10)

    # 清理：取消所有定时任务
    schedule.clear()
    # 恢复默认的 SIGINT 处理（避免影响后续菜单）
    signal.signal(signal.SIGINT, signal.default_int_handler)