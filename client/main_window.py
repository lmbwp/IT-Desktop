# client/main_window.py
"""
主窗口类 – 组装整个应用程序界面。
包含：
- 无边框圆角窗口
- 自定义标题栏（拖拽、窗口控制按钮）
- 可折叠侧边栏（菜单导航）
- 右侧堆叠页面（根据菜单切换）
- 数据采集管理器（定时采集、自动清理）
- 窗口关闭时自动停止采集任务
"""
import sys
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget
)
from PySide6.QtCore import Qt

# 自定义控件
from client.widgets.title_bar import TitleBar
from client.widgets.sidebar import Sidebar

# 各个页面
from client.pages.monitor_page import MonitorPage          # 监控仪表板
from client.pages.ssh_page import SSHPage                  # SSH 管理
from client.pages.dashboard_page import DashboardPage      # 仪表板（备用）
from client.pages.user_page import UserPage                # 用户管理
from client.pages.settings_page import SettingsPage        # 系统设置
from client.pages.log_page import LogPage                  # 日志查看
from client.pages.placeholder_page import PlaceholderPage  # 占位页面

# 数据采集管理器（如果不需要可注释掉）
from collector.collector_manager import CollectorManager


class MainWindow(QMainWindow):
    """应用程序主窗口"""

    def __init__(self):
        super().__init__()
        # 设置无边框和透明背景，以实现自定义圆角
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setMinimumSize(1000, 680)
        self.drag_pos = None   # 用于拖拽

        # 中央容器（带圆角背景）
        central_widget = QWidget()
        central_widget.setObjectName("centralContainer")
        self.setCentralWidget(central_widget)

        # 主布局（垂直：标题栏 + 内容区）
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ---------- 标题栏 ----------
        self.title_bar = TitleBar(self)
        main_layout.addWidget(self.title_bar)

        # ---------- 内容区（水平：侧边栏 + 页面堆叠） ----------
        content_widget = QWidget()
        content_widget.setObjectName("contentArea")
        content_layout = QHBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # 侧边栏菜单数据（图标 + 标签）
        self.menu_data = [
            ("📊", "监控"),       # 索引0 -> MonitorPage
            ("🖥️", "SSH管理"),    # 索引1 -> SSHPage
            ("📋", "仪表板"),     # 索引2 -> DashboardPage
            ("👥", "用户管理"),   # 索引3 -> UserPage
            ("⚙️", "系统设置"),   # 索引4 -> SettingsPage
            ("📜", "日志"),       # 索引5 -> LogPage
            ("🌙", "主题"),       # 索引6 -> PlaceholderPage
        ]

        # 侧边栏
        self.sidebar = Sidebar(self.menu_data)
        self.sidebar.menu_clicked.connect(self.switch_page)
        content_layout.addWidget(self.sidebar)

        # 右侧堆叠页面
        self.stacked_widget = QStackedWidget()
        self.create_pages()
        content_layout.addWidget(self.stacked_widget, 1)  # 占满剩余空间

        main_layout.addWidget(content_widget, 1)

        # ---------- 默认选中第一个菜单 ----------
        self.sidebar.set_current(0)
        self.switch_page(0)

        # ---------- 启动数据采集管理器 ----------
        # 若不需要自动采集，可以注释掉以下代码
        self.collector_mgr = CollectorManager(
            server_name="test-server",
            collect_interval=60,   # 采集间隔（秒）
            retention_days=7       # 数据保留天数
        )
        self.collector_mgr.data_collected.connect(self._on_data_collected)
        self.collector_mgr.error_occurred.connect(self._on_collector_error)
        self.collector_mgr.start()

    # ---------- 创建所有页面（顺序必须与菜单索引一致） ----------
    def create_pages(self):
        """创建页面并添加到堆叠中"""
        # 清空现有页面
        while self.stacked_widget.count() > 0:
            self.stacked_widget.removeWidget(self.stacked_widget.widget(0))

        # 按菜单顺序添加页面
        self.stacked_widget.addWidget(MonitorPage())                 # 索引0
        self.stacked_widget.addWidget(SSHPage())                     # 索引1
        self.stacked_widget.addWidget(DashboardPage())               # 索引2
        self.stacked_widget.addWidget(UserPage())                    # 索引3
        self.stacked_widget.addWidget(SettingsPage())                # 索引4
        self.stacked_widget.addWidget(LogPage())                     # 索引5
        self.stacked_widget.addWidget(PlaceholderPage("主题页面"))    # 索引6

    # ---------- 切换页面 ----------
    def switch_page(self, index: int):
        """根据索引切换到对应的页面"""
        self.stacked_widget.setCurrentIndex(index)

    # ---------- 采集管理器信号处理 ----------
    def _on_data_collected(self, count: int):
        """数据采集成功回调（可在状态栏显示或日志记录）"""
        print(f"[Collector] 已插入 {count} 条新数据")

    def _on_collector_error(self, error: str):
        """采集错误回调"""
        print(f"[Collector] 错误: {error}")

    # ---------- 窗口关闭事件 ----------
    def closeEvent(self, event):
        """关闭窗口时停止采集管理器，防止后台线程残留"""
        if hasattr(self, 'collector_mgr'):
            self.collector_mgr.stop()
        event.accept()