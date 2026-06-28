# common/database.py
"""
数据库操作封装，使用 SQLite 存储时序数据。
提供建表、插入、查询、删除旧数据等操作。
"""
import sqlite3
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional

# 数据库文件存放路径（项目根目录下的 data 文件夹）
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "monitor.db")

class Database:
    def __init__(self, db_path: str = DB_PATH):
        """初始化数据库连接，确保目录存在并创建表"""
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self.db_path = db_path
        self._init_table()

    def _get_connection(self) -> sqlite3.Connection:
        """获取数据库连接（带行工厂，返回字典风格的行）"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_table(self):
        """创建监控数据表（如果不存在）"""
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS monitor_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    server_name TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # 创建索引加速查询和删除
            conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON monitor_data(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_server_metric ON monitor_data(server_name, metric_name)")

    def insert_data(self, server_name: str, metric_name: str, value: float, unit: str = "") -> int:
        """插入单条数据，返回插入的 ID"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "INSERT INTO monitor_data (server_name, metric_name, value, unit) VALUES (?, ?, ?, ?)",
                (server_name, metric_name, value, unit)
            )
            return cursor.lastrowid

    def insert_batch(self, data_list: List[Dict[str, Any]]) -> int:
        """
        批量插入数据
        :param data_list: 列表，每项包含 server_name, metric_name, value, unit（可选）
        :return: 插入的记录数
        """
        if not data_list:
            return 0
        with self._get_connection() as conn:
            cursor = conn.executemany(
                "INSERT INTO monitor_data (server_name, metric_name, value, unit) VALUES (?, ?, ?, ?)",
                [(d["server_name"], d["metric_name"], d["value"], d.get("unit", "")) for d in data_list]
            )
            return cursor.rowcount

    def query_data(
        self,
        server_name: str = None,
        metric_name: str = None,
        start_time: datetime = None,
        end_time: datetime = None,
        limit: int = 1000
    ) -> List[Dict[str, Any]]:
        """查询数据，支持按服务器、指标、时间范围过滤"""
        conditions = []
        params = []

        if server_name:
            conditions.append("server_name = ?")
            params.append(server_name)
        if metric_name:
            conditions.append("metric_name = ?")
            params.append(metric_name)
        if start_time:
            conditions.append("timestamp >= ?")
            params.append(start_time.isoformat())
        if end_time:
            conditions.append("timestamp <= ?")
            params.append(end_time.isoformat())

        where_clause = " AND ".join(conditions) if conditions else "1=1"
        sql = f"""
            SELECT id, server_name, metric_name, value, unit, timestamp
            FROM monitor_data
            WHERE {where_clause}
            ORDER BY timestamp DESC
            LIMIT ?
        """
        params.append(limit)

        with self._get_connection() as conn:
            cursor = conn.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]

    def delete_old_data(self, days: int = 30) -> int:
        """删除指定天数之前的数据，并执行 VACUUM 压缩数据库"""
        cutoff = datetime.now() - timedelta(days=days)
        with self._get_connection() as conn:
            cursor = conn.execute(
                "DELETE FROM monitor_data WHERE timestamp < ?",
                (cutoff.isoformat(),)
            )
            deleted = cursor.rowcount
            conn.execute("VACUUM")   # 回收空间
            return deleted

    def get_latest_value(self, server_name: str, metric_name: str) -> Optional[Dict[str, Any]]:
        """获取最新一条数据"""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT * FROM monitor_data WHERE server_name = ? AND metric_name = ? ORDER BY timestamp DESC LIMIT 1",
                (server_name, metric_name)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_statistics(self, server_name: str, metric_name: str, hours: int = 24) -> Dict[str, Any]:
        """获取最近N小时内指标的统计信息（min, max, avg, count）"""
        start_time = datetime.now() - timedelta(hours=hours)
        with self._get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT 
                    MIN(value) as min,
                    MAX(value) as max,
                    AVG(value) as avg,
                    COUNT(*) as count
                FROM monitor_data
                WHERE server_name = ? AND metric_name = ? AND timestamp >= ?
                """,
                (server_name, metric_name, start_time.isoformat())
            )
            row = cursor.fetchone()
            return dict(row) if row else {"min": 0, "max": 0, "avg": 0, "count": 0}