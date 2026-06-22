# 🚀 GitHub 热门仓库追踪器 (GitHub Trend Tracker)

[



](https://python.org)
[



](LICENSE)
[



](#)

## 📖 项目简介

**GitHub 热门仓库追踪器** 是一个自动化工具，用于抓取 GitHub 上的热门仓库数据，追踪其 Star 数、Fork 数的历史变化趋势，并生成可视化的图表与报告。

项目支持 **命令行 (CLI)** 与 **图形界面 (GUI)** 两种交互方式，方便不同用户快速使用，能提供便捷的数据采集与分析能力。

---

## ✨ 核心功能

### 基本功能（满分 70 分）

| 功能 | 描述 |
| ------ |------ |
| 🌐 **网络编程** | 使用 `requests` 调用 GitHub API 获取仓库数据 |
| 📝 **数据处理** | 正则表达式清洗仓库描述，字符串处理提取信息 |
| 🗂️ **数据结构** | 使用字典/列表高效存储仓库信息 |
| 🧩 **模块化设计** | 功能拆分为独立模块（抓取、存储、报告、推荐等），逻辑清晰 |
| 🗄️ **SQLite 存储** | 存储仓库快照与历史追踪数据，支持增量更新 |
| 📊 **数据可视化** | `matplotlib` 绘制 Star 趋势图与语言分布饼图 |
| 📁 **文件导出** | 支持导出 CSV / JSON 格式的报告 |

### 加分功能（满分 30 分）

| 功能 | 描述 |
| ------ |------ |
| ⏱️ **定时抓取 + 增量更新** | 可自定义时间间隔自动抓取，只更新变化的仓库，历史数据累积 |
| 🔍 **关键词推荐** | 输入任意关键词（如 `machine learning`），智能推荐相关热门仓库 |
| 📧 **Markdown 周报** | 自动生成美观的周报（.md 格式），包含 TOP20、增长最快仓库、语言分布等 |

---

## 🖥️ 图形界面亮点（额外增强）

- **一键操作**：所有功能均通过按钮触发，无需记忆命令。
- **实时日志**：操作结果和提示信息实时显示在滚动文本框中。
- **定时任务控制**：支持启动/停止定时抓取，间隔可自由设置（分钟级）。
- **线程安全**：耗时任务在后台线程运行，界面永不卡顿。

---

## 🛠️ 技术栈

- **语言**：Python 3.8+
- **网络请求**：Requests
- **数据存储**：SQLite3
- **可视化**：Matplotlib
- **定时调度**：Schedule
- **图形界面**：Tkinter（标准库）
- **版本管理**：Git

---

## 📦 安装与运行

### 1. 克隆项目

```
git clone https://github.com/yourusername/github-trend-tracker.git
cd github-trend-tracker
```

### 2. 安装依赖

请确保已安装 Python 3.8+ 环境。

```
pip install -r requirements.txt
```

`requirements.txt`** 内容：**

```
requests
matplotlib
schedule
```

### 3. 运行程序

**图形界面模式（推荐）：**

```
python main.py
# 或
python main.py --gui
```

**命令行模式：**

```
python main.py --fetch          # 抓取一次数据
python main.py --export-csv     # 导出 CSV
python main.py --export-json    # 导出 JSON
python main.py --plot-trend     # 绘制趋势图
python main.py --plot-lang      # 绘制语言分布图
python main.py --weekly         # 生成周报
python main.py --recommend "python" # 关键词推荐
```

---

## 🎮 图形界面使用指南

| 区域 | 操作说明 |
| ------ |------ |
| **按钮区** | 点击"立即抓取"获取最新热门仓库；点击"导出 CSV/JSON"保存数据；点击"Star趋势图"或"语言分布图"生成可视化图表。 |
| **关键词推荐** | 点击按钮后输入关键词（如 machine learning），系统会在日志区显示匹配的仓库列表。 |
| **定时任务区** | 设置间隔（分钟），点击"启动定时任务"后台自动抓取，点击"停止定时任务"安全结束。 |
| **日志输出区** | 所有操作结果、错误信息、抓取进度均实时显示，方便监控。 |

---

## 📂 项目文件结构

```
github-trend-tracker/
├── main.py               # 程序入口（支持 CLI 和 GUI）
├── gui.py                # 图形界面实现
├── tracker.py            # 核心抓取逻辑（API 调用、正则解析）
├── db.py                 # SQLite 数据库操作（建表、增删改查）
├── report.py             # 报告生成（CSV/JSON/图表/Markdown）
├── recommend.py          # 关键词推荐功能
├── scheduler.py          # 定时任务调度（交互式间隔）
├── config.py             # 配置文件（路径、API 参数等）
├── requirements.txt      # 依赖列表
├── README.md             # 项目文档
└── 运行时生成的文件：
    ├── github_trend.db           # SQLite 数据库
    ├── trending_repos.csv        # CSV 报告
    ├── trending_repos.json       # JSON 报告
    ├── star_trend.png            # Star 趋势图
    ├── language_dist.png         # 语言分布图
    └── weekly_report.md          # Markdown 周报
```

---

## ⚙️ 配置说明（可选）

**GitHub API 令牌：**
未认证时每小时限制 60 次请求。如需更高频率，请在 `tracker.py` 的 `__init__` 方法中添加：

```
self.session.headers.update({'Authorization': 'token YOUR_ACCESS_TOKEN'})
```

*令牌可在 GitHub Settings → Developer settings → Personal access tokens 生成（无需勾选任何权限）。*

**数据库路径：**
默认保存在项目根目录，可在 `config.py` 中修改 `DB_PATH`。

---

## 📊 功能展示截图（示例）

| Star 趋势图 | 语言分布图 |
| ------ |------ |



|



|

**Markdown 周报预览**



*(首次运行后会自动生成上述文件，请自行替换为实际截图)*

---

## 🧪 测试与验证

- **基本功能测试**：运行 `--fetch` 后检查数据库是否有新记录，运行 `--plot-trend` 是否生成图片。
- **增量更新测试**：连续两次抓取，观察 history 表是否追加了新快照。
- **定时任务测试**：设置间隔 1 分钟，观察日志是否每分钟自动抓取一次。
- **推荐功能测试**：输入 `python`，检查是否返回包含 python 的仓库。

---

## 📝 注意事项

1. **网络要求**：GitHub API 在国内可能需要代理，否则可能超时。建议在 requests 中添加 proxies 参数或使用 VPN。
2. **首次抓取无历史趋势**：趋势图需要至少两次不同时间的抓取记录才会显示变化。
3. **定时任务停止**：图形界面中点击"停止定时任务"后，当前正在进行的抓取会完成，但不会启动下一次。
4. **Matplotlib 中文显示**：若系统缺少中文字体，图表中的中文会显示为方框。可在 `report.py` 中修改字体设置或使用英文标签。

---

## 🤝 贡献与许可

本项目为课程作业，代码完全开源，基于 **MIT 许可**。欢迎 fork 和修改。

---

## 📬 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 邮箱：your-email@example.com
