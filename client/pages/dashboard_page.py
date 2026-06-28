# client/pages/dashboard_page.py
"""
仪表板页面（对应菜单"Home"）。
展示关键数据指标卡片、渠道分布、设备分布等。
注：当前为简化占位，实际可替换为完整的仪表板布局（含卡片、进度条等）。
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class DashboardPage(QWidget):
    """仪表板页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel("仪表板 (Dashboard)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #ffffff; font-size: 24px;")
        layout.addWidget(label)
        # 此处可以添加卡片、进度条等复杂控件