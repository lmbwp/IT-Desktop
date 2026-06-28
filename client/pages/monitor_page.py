# client/pages/monitor_page.py
"""
监控仪表板页面，显示实时图表和数据统计。
包含：
- Matplotlib 折线图展示历史趋势
- 当前指标卡片显示最新值
- 定时刷新图表
"""
import sys
from datetime import datetime, timedelta
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFrame
from PySide6.QtCore import QTimer, Qt

import matplotlib
matplotlib.use('Qt5Agg')  # 使用Qt后端
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from common.database import Database


class MonitorPage(QWidget):
    """监控图表页面"""

    def __init__(self, db: Database = None, parent=None):
        super().__init__(parent)
        self.db = db or Database()
        self.hours_to_show = 24  # 默认显示最近24小时
        self.metrics = ["cpu_usage", "memory_usage", "response_time", "disk_usage"]
        self.metric_labels = {
            "cpu_usage": "CPU使用率 (%)",
            "memory_usage": "内存使用率 (%)",
            "response_time": "响应时间 (ms)",
            "disk_usage": "磁盘使用率 (%)"
        }
        self.metric_colors = {
            "cpu_usage": "#4caf50",
            "memory_usage": "#2196f3",
            "response_time": "#ff9800",
            "disk_usage": "#f44336"
        }

        self._init_ui()
        self._refresh_chart()

        # 定时刷新图表（每60秒）
        self.refresh_timer = QTimer()
        self.refresh_timer.timeout.connect(self._refresh_chart)
        self.refresh_timer.start(60000)

    def _init_ui(self):
        """初始化界面布局"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        # 顶部：标题 + 控制按钮
        header = QHBoxLayout()
        title = QLabel("📊 服务器监控")
        title.setStyleSheet("color: #ffffff; font-size: 20px; font-weight: bold;")
        header.addWidget(title)

        header.addStretch()

        # 刷新按钮
        refresh_btn = QPushButton("🔄 刷新")
        refresh_btn.clicked.connect(self._refresh_chart)
        header.addWidget(refresh_btn)

        # 时间范围选择（简单示例，可扩展为下拉菜单）
        self.time_label = QLabel("最近 24 小时")
        self.time_label.setStyleSheet("color: #aaaaaa;")
        header.addWidget(self.time_label)

        main_layout.addLayout(header)

        # 图表区域（Matplotlib）
        self.figure = Figure(facecolor='#1e1e1e', dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_facecolor('#1e1e1e')
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setMinimumHeight(400)
        main_layout.addWidget(self.canvas)

        # 底部：当前指标卡片（显示最新值）
        cards_layout = QHBoxLayout()
        self.cards = {}
        for metric in self.metrics:
            card = self._create_metric_card(metric)
            cards_layout.addWidget(card)
            self.cards[metric] = card

        main_layout.addLayout(cards_layout)

    def _create_metric_card(self, metric_name: str) -> QFrame:
        """创建一个指标卡片（显示名称和最新值）"""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #2b2b2b;
                border-radius: 8px;
                padding: 12px 16px;
                min-height: 60px;
            }
        """)
        layout = QVBoxLayout(card)

        name_label = QLabel(self.metric_labels.get(metric_name, metric_name))
        name_label.setStyleSheet("color: #aaaaaa; font-size: 12px; text-transform: uppercase;")

        value_label = QLabel("--")
        value_label.setStyleSheet("color: #ffffff; font-size: 20px; font-weight: bold;")
        value_label.setObjectName("value")

        layout.addWidget(name_label)
        layout.addWidget(value_label)

        # 保存值标签引用
        card.value_label = value_label
        return card

    def _refresh_chart(self):
        """刷新图表数据和指标卡片"""
        end_time = datetime.now()
        start_time = end_time - timedelta(hours=self.hours_to_show)

        self.ax.clear()
        self.ax.set_facecolor('#1e1e1e')

        # 为每个指标绘制曲线
        for metric in self.metrics:
            data = self.db.query_data(
                metric_name=metric,
                start_time=start_time,
                end_time=end_time,
                limit=500
            )

            if data:
                data_sorted = sorted(data, key=lambda x: x["timestamp"])
                timestamps = [d["timestamp"] for d in data_sorted]
                values = [d["value"] for d in data_sorted]

                self.ax.plot(
                    timestamps,
                    values,
                    label=self.metric_labels.get(metric, metric),
                    color=self.metric_colors.get(metric, "#ffffff"),
                    linewidth=2
                )

                if data_sorted:
                    latest = data_sorted[-1]["value"]
                    self.cards[metric].value_label.setText(f"{latest:.1f}")
            else:
                self.cards[metric].value_label.setText("--")

        # 设置图表样式
        self.ax.set_xlabel("时间", color="#aaaaaa")
        self.ax.set_ylabel("指标值", color="#aaaaaa")
        self.ax.legend(loc='upper left', facecolor='#2b2b2b', edgecolor='#3a3a3a', labelcolor='#d4d4d4')
        self.ax.tick_params(colors='#aaaaaa')
        self.ax.grid(color='#3a3a3a', linestyle='--', alpha=0.5)
        self.ax.set_xlim(start_time, end_time)

        self.figure.autofmt_xdate()
        self.canvas.draw()