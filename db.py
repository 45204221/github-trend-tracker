# db.py
import sqlite3
from datetime import datetime
from config import DB_PATH

def get_connection():
    """获取数据库连接"""
    return sqlite3.connect(DB_PATH)

def init_db():
    """初始化数据库表"""
    with get_connection() as conn:
        cursor = conn.cursor()
        # 仓库基本信息表（最新快照）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS repositories (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE,
                full_name TEXT,
                url TEXT,
                description TEXT,
                language TEXT,
                stars INTEGER,
                forks INTEGER,
                last_fetched TEXT
            )
        ''')
        # 历史追踪表（每天一个快照）
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                repo_id INTEGER,
                stars INTEGER,
                forks INTEGER,
                fetched_at TEXT,
                FOREIGN KEY (repo_id) REFERENCES repositories (id)
            )
        ''')
        conn.commit()

def save_repository(repo_info):
    """保存或更新仓库信息（增量更新）"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO repositories
            (id, name, full_name, url, description, language, stars, forks, last_fetched)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            repo_info['id'],
            repo_info['name'],
            repo_info['full_name'],
            repo_info['url'],
            repo_info['description'],
            repo_info['language'],
            repo_info['stars'],
            repo_info['forks'],
            repo_info['last_fetched']
        ))
        conn.commit()
        return repo_info['id']

def save_history(repo_id, stars, forks, fetched_at):
    """保存历史快照"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO history (repo_id, stars, forks, fetched_at)
            VALUES (?, ?, ?, ?)
        ''', (repo_id, stars, forks, fetched_at))
        conn.commit()

def get_repositories(limit=100):
    """获取所有仓库（按最新stars排序）"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM repositories ORDER BY stars DESC LIMIT ?
        ''', (limit,))
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

def get_history(repo_id):
    """获取某个仓库的历史数据"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT fetched_at, stars, forks FROM history
            WHERE repo_id = ? ORDER BY fetched_at ASC
        ''', (repo_id,))
        rows = cursor.fetchall()
        return [{'date': row[0], 'stars': row[1], 'forks': row[2]} for row in rows]

def get_all_history():
    """获取所有历史数据（用于多仓库趋势）"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT r.name, h.fetched_at, h.stars, h.forks
            FROM history h JOIN repositories r ON h.repo_id = r.id
            ORDER BY h.fetched_at ASC
        ''')
        rows = cursor.fetchall()
        # 按仓库名组织数据
        history_dict = {}
        for name, date, stars, forks in rows:
            if name not in history_dict:
                history_dict[name] = []
            history_dict[name].append({'date': date, 'stars': stars, 'forks': forks})
        return history_dict

def search_repositories_by_keyword(keyword):
    """根据关键词搜索仓库（名称或描述匹配）"""
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM repositories
            WHERE name LIKE ? OR description LIKE ?
            ORDER BY stars DESC
        ''', (f'%{keyword}%', f'%{keyword}%'))
        rows = cursor.fetchall()
        columns = [description[0] for description in cursor.description]
        return [dict(zip(columns, row)) for row in rows]