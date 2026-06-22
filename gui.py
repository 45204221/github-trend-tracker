# gui.py
import tkinter as tk
from tkinter import scrolledtext, messagebox, simpledialog
import threading
import time
from tracker import GitHubTrendTracker
from report import export_csv, export_json, plot_star_trend, plot_language_distribution, generate_weekly_report
from recommend import recommend_by_keyword
import db


class GitHubTrackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub 热门仓库追踪器")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        # 定时任务控制标志
        self.scheduler_running = False
        self.scheduler_thread = None
        self.scheduler_interval = 0

        # 创建界面组件
        self.create_widgets()

        # 初始化数据库
        db.init_db()
        self.log("数据库初始化完成")

    def create_widgets(self):
        # 顶部按钮区域
        frame_buttons = tk.Frame(self.root)
        frame_buttons.pack(pady=10)

        btn_fetch = tk.Button(frame_buttons, text="立即抓取", command=self.fetch_repos, width=12)
        btn_fetch.grid(row=0, column=0, padx=5)

        btn_csv = tk.Button(frame_buttons, text="导出 CSV", command=self.export_csv, width=12)
        btn_csv.grid(row=0, column=1, padx=5)

        btn_json = tk.Button(frame_buttons, text="导出 JSON", command=self.export_json, width=12)
        btn_json.grid(row=0, column=2, padx=5)

        btn_trend = tk.Button(frame_buttons, text="Star趋势图", command=self.plot_trend, width=12)
        btn_trend.grid(row=0, column=3, padx=5)

        btn_lang = tk.Button(frame_buttons, text="语言分布图", command=self.plot_lang, width=12)
        btn_lang.grid(row=0, column=4, padx=5)

        btn_weekly = tk.Button(frame_buttons, text="生成周报", command=self.weekly_report, width=12)
        btn_weekly.grid(row=0, column=5, padx=5)

        btn_recommend = tk.Button(frame_buttons, text="关键词推荐", command=self.recommend, width=12)
        btn_recommend.grid(row=0, column=6, padx=5)

        # 关键词抓取区域
        frame_keyword = tk.Frame(self.root)
        frame_keyword.pack(pady=5)
        tk.Label(frame_keyword, text="关键词抓取:").pack(side=tk.LEFT, padx=5)
        self.keyword_entry = tk.Entry(frame_keyword, width=30)
        self.keyword_entry.pack(side=tk.LEFT, padx=5)
        btn_keyword_fetch = tk.Button(frame_keyword, text="开始抓取", command=self.keyword_fetch, width=10)
        btn_keyword_fetch.pack(side=tk.LEFT, padx=5)

        # 定时任务控制区域
        frame_scheduler = tk.Frame(self.root)
        frame_scheduler.pack(pady=10)

        tk.Label(frame_scheduler, text="定时抓取间隔(分钟):").pack(side=tk.LEFT, padx=5)
        self.interval_entry = tk.Entry(frame_scheduler, width=6)
        self.interval_entry.pack(side=tk.LEFT, padx=5)
        self.interval_entry.insert(0, "60")

        self.btn_start_scheduler = tk.Button(frame_scheduler, text="启动定时任务", command=self.start_scheduler,
                                             width=12)
        self.btn_start_scheduler.pack(side=tk.LEFT, padx=5)

        self.btn_stop_scheduler = tk.Button(frame_scheduler, text="停止定时任务", command=self.stop_scheduler, width=12,
                                            state=tk.DISABLED)
        self.btn_stop_scheduler.pack(side=tk.LEFT, padx=5)

        # 日志输出区域
        self.log_area = scrolledtext.ScrolledText(self.root, wrap=tk.WORD, height=25, font=("Consolas", 10))
        self.log_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    def log(self, message):
        """在文本框中添加日志"""
        self.log_area.insert(tk.END, message + "\n")
        self.log_area.see(tk.END)
        self.root.update_idletasks()

    def fetch_repos(self):
        """立即抓取（在线程中运行，避免界面卡死）"""

        def task():
            self.log("开始抓取 GitHub 热门仓库...")
            tracker = GitHubTrendTracker()
            try:
                repos = tracker.fetch_trending_repos()
                tracker.update_database(repos)
                self.log(f"抓取完成，共 {len(repos)} 个仓库")
            except Exception as e:
                self.log(f"抓取失败: {e}")

        threading.Thread(target=task, daemon=True).start()

    def export_csv(self):
        try:
            export_csv()
            self.log(f"CSV 导出成功，文件: trending_repos.csv")
        except Exception as e:
            self.log(f"CSV 导出失败: {e}")

    def export_json(self):
        try:
            export_json()
            self.log(f"JSON 导出成功，文件: trending_repos.json")
        except Exception as e:
            self.log(f"JSON 导出失败: {e}")

    def plot_trend(self):
        def task():
            try:
                self.log("正在生成 Star 趋势图...")
                plot_star_trend()  # 会弹出 matplotlib 窗口
                self.log("趋势图已保存为 star_trend.png")
            except Exception as e:
                self.log(f"生成趋势图失败: {e}")

        threading.Thread(target=task, daemon=True).start()

    def plot_lang(self):
        def task():
            try:
                self.log("正在生成语言分布图...")
                plot_language_distribution()
                self.log("语言分布图已保存为 language_dist.png")
            except Exception as e:
                self.log(f"生成语言分布图失败: {e}")

        threading.Thread(target=task, daemon=True).start()

    def weekly_report(self):
        try:
            generate_weekly_report()
            self.log("Markdown 周报已生成: weekly_report.md")
        except Exception as e:
            self.log(f"生成周报失败: {e}")

    def recommend(self):
        keyword = simpledialog.askstring("关键词推荐", "请输入关键词（如 python, machine-learning）:", parent=self.root)
        if keyword:
            try:
                repos = recommend_by_keyword(keyword)
                if repos:
                    self.log(f"\n推荐与 '{keyword}' 相关的仓库（前10条）：")
                    for i, repo in enumerate(repos[:10], 1):
                        self.log(f"{i}. {repo['name']} - ⭐ {repo['stars']} - {repo['language']}")
                else:
                    self.log(f"未找到与 '{keyword}' 相关的仓库")
            except Exception as e:
                self.log(f"推荐失败: {e}")

    def scheduler_worker(self, interval_minutes):
        """定时抓取工作线程"""
        tracker = GitHubTrendTracker()
        while self.scheduler_running:
            try:
                self.log(f"[定时任务] 开始抓取...")
                repos = tracker.fetch_trending_repos()
                tracker.update_database(repos)
                self.log(f"[定时任务] 抓取完成，共 {len(repos)} 个仓库")
            except Exception as e:
                self.log(f"[定时任务] 抓取失败: {e}")
            # 等待 interval 分钟
            for _ in range(interval_minutes * 60):
                if not self.scheduler_running:
                    break
                time.sleep(1)
        self.log("定时任务已停止")

    def start_scheduler(self):
        if self.scheduler_running:
            self.log("定时任务已在运行中")
            return
        try:
            interval = int(self.interval_entry.get())
            if interval <= 0:
                raise ValueError
        except ValueError:
            self.log("请输入正整数分钟间隔")
            return

        self.scheduler_interval = interval
        self.scheduler_running = True
        self.btn_start_scheduler.config(state=tk.DISABLED)
        self.btn_stop_scheduler.config(state=tk.NORMAL)
        self.scheduler_thread = threading.Thread(target=self.scheduler_worker, args=(interval,), daemon=True)
        self.scheduler_thread.start()
        self.log(f"定时任务已启动，每 {interval} 分钟抓取一次")

    def stop_scheduler(self):
        if not self.scheduler_running:
            return
        self.scheduler_running = False
        self.btn_start_scheduler.config(state=tk.NORMAL)
        self.btn_stop_scheduler.config(state=tk.DISABLED)
        self.log("正在停止定时任务...（当前抓取完成后停止）")
        # 线程会在下次循环检测到标志后自动退出

    def keyword_fetch(self):
        keyword = self.keyword_entry.get().strip()
        if not keyword:
            self.log("请输入关键词")
            return
        self.log(f"开始关键词抓取: {keyword}")

        def task():
            try:
                tracker = GitHubTrendTracker()
                repos = tracker.fetch_by_keyword(keyword)
                if not repos:
                    self.log("未抓取到任何仓库")
                    return
                # 存储到数据库
                tracker.update_database(repos)
                self.log(f"关键词抓取完成，共 {len(repos)} 个仓库已存入数据库")
                # 可选：显示前几条
                for i, repo in enumerate(repos[:5], 1):
                    self.log(f"  {i}. {repo['name']} - ⭐ {repo['stars']}")
            except Exception as e:
                self.log(f"关键词抓取失败: {e}")

        threading.Thread(target=task, daemon=True).start()

def run_gui():
    root = tk.Tk()
    app = GitHubTrackerGUI(root)
    root.mainloop()