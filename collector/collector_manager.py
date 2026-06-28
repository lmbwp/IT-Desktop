# collector/collector_manager.py
"""
采集任务管理器 – 使用持久化线程和定时器，避免反复创建线程。
"""
from PySide6.QtCore import QThread, Signal, QObject, QTimer
from datetime import datetime, timedelta

from common.database import Database
from collector.server_collector import ServerCollector


class CollectorWorker(QObject):
    """采集工作对象，运行在子线程中，内部包含定时器"""
    data_collected = Signal(int)   # 成功插入的记录数
    error_occurred = Signal(str)   # 错误信息

    def __init__(self, collector: ServerCollector, db: Database, server_name: str):
        super().__init__()
        self.collector = collector
        self.db = db
        self.server_name = server_name
        self.timer = None

    def start(self, interval_sec: int):
        """在子线程中启动定时采集（由线程的 started 信号触发）"""
        self.timer = QTimer()
        self.timer.timeout.connect(self.do_collect)
        self.timer.start(interval_sec * 1000)
        # 立即执行一次采集
        self.do_collect()

    def stop(self):
        """停止定时器（由主线程调用）"""
        if self.timer:
            self.timer.stop()
            self.timer.deleteLater()
            self.timer = None

    def do_collect(self):
        """执行一次采集并入库（由定时器触发）"""
        try:
            data = self.collector.collect(self.server_name)
            if data:
                count = self.db.insert_batch(data)
                self.data_collected.emit(count)
        except Exception as e:
            self.error_occurred.emit(str(e))


class CollectorManager(QObject):
    """采集管理器 – 管理采集线程和每日清理任务"""
    data_collected = Signal(int)
    error_occurred = Signal(str)

    def __init__(self, server_name: str = "test-server", collect_interval: int = 60, retention_days: int = 7):
        super().__init__()
        self.server_name = server_name
        self.collect_interval = collect_interval
        self.retention_days = retention_days
        self.db = Database()
        self.collector = ServerCollector()

        # ---------- 创建持久化的采集线程 ----------
        self.thread = QThread()
        self.worker = CollectorWorker(self.collector, self.db, self.server_name)
        self.worker.moveToThread(self.thread)

        # 信号转发
        self.worker.data_collected.connect(self.data_collected.emit)
        self.worker.error_occurred.connect(self.error_occurred.emit)

        # 线程启动时，启动 worker 的定时采集
        self.thread.started.connect(lambda: self.worker.start(self.collect_interval))
        # 线程结束时，清理 worker 和线程自身（保证资源释放）
        self.thread.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        # ---------- 清理定时器（每天凌晨3点触发） ----------
        self.cleanup_timer = QTimer()
        self.cleanup_timer.timeout.connect(self._trigger_cleanup)
        self._schedule_daily_cleanup()

    def start(self):
        """启动采集线程和清理任务"""
        self.thread.start()
        self.cleanup_timer.start(24 * 60 * 60 * 1000)  # 24小时

    def stop(self):
        """停止所有任务（由主窗口关闭时调用）"""
        self.cleanup_timer.stop()
        if self.worker:
            self.worker.stop()
        if self.thread.isRunning():
            self.thread.quit()
            self.thread.wait()

    def _trigger_cleanup(self):
        """执行数据清理（删除过期记录）"""
        try:
            count = self.db.delete_old_data(self.retention_days)
            print(f"[Cleanup] 已删除 {count} 条超过 {self.retention_days} 天的数据")
        except Exception as e:
            self.error_occurred.emit(f"清理错误: {e}")

    def _schedule_daily_cleanup(self):
        """计算到明天凌晨3点的延迟，首次清理由单次定时器触发"""
        now = datetime.now()
        next_cleanup = now.replace(hour=3, minute=0, second=0, microsecond=0)
        if now >= next_cleanup:
            next_cleanup += timedelta(days=1)
        delay_ms = int((next_cleanup - now).total_seconds() * 1000)
        QTimer.singleShot(delay_ms, self._trigger_cleanup)