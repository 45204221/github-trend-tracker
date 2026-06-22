import sqlite3
import os

def list_tables(cursor):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    return [t[0] for t in cursor.fetchall()]

def get_columns(cursor, table):
    cursor.execute(f"PRAGMA table_info({table})")
    return [col[1] for col in cursor.fetchall()]

def get_time_column(table):
    if table == 'repositories':
        return 'last_fetched'
    elif table == 'history':
        return 'fetched_at'
    else:
        return None

def main():
    db_path = 'github_trend.db'
    if not os.path.exists(db_path):
        print(f"错误：数据库文件 '{db_path}' 不存在。")
        return

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    tables = list_tables(cursor)
    if not tables:
        print("数据库中没有表。")
        conn.close()
        return

    print("可用的表：")
    for i, t in enumerate(tables, 1):
        print(f"  {i}. {t}")

    # 选择表
    while True:
        choice = input("\n请选择表（输入编号或表名）: ").strip()
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(tables):
                table = tables[idx]
                break
            else:
                print("编号超出范围，请重新输入。")
        else:
            if choice in tables:
                table = choice
                break
            else:
                print(f"表 '{choice}' 不存在，请重新输入。")

    # 输入记录条数
    while True:
        try:
            limit = input("请输入要查看的记录条数（输入0查看所有）: ").strip()
            limit = int(limit)
            if limit >= 0:
                break
            else:
                print("请输入非负整数。")
        except ValueError:
            print("无效输入，请输入整数。")

    # 确定排序字段
    time_col = get_time_column(table)
    if time_col:
        order_clause = f"ORDER BY {time_col} DESC"
    else:
        order_clause = ""
        print(f"注意：表 '{table}' 没有时间字段，将按默认顺序显示。")

    # 查询数据
    if limit > 0:
        query = f"SELECT * FROM {table} {order_clause} LIMIT ?"
        cursor.execute(query, (limit,))
    else:
        query = f"SELECT * FROM {table} {order_clause}"
        cursor.execute(query)

    rows = cursor.fetchall()
    columns = get_columns(cursor, table)

    if not rows:
        print("没有符合条件的记录。")
        conn.close()
        return

    print(f"\n共找到 {len(rows)} 条记录（按{'时间倒序' if time_col else '默认顺序'}）:\n")
    for idx, row in enumerate(rows, 1):
        print(f"--- 记录 {idx} ---")
        for col, val in zip(columns, row):
            # 对长文本进行截断显示（可选）
            if isinstance(val, str) and len(val) > 80:
                val = val[:77] + "..."
            print(f"  {col}: {val}")
        print()

    conn.close()

if __name__ == "__main__":
    main()