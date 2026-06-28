# client/pages/log_page.py
"""
日志查看页面（对应菜单"Icons"）。
显示系统运行日志，支持刷新。
当前为占位，可替换为完整的日志查看界面（文本框、刷新按钮等）。
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class LogPage(QWidget):
    """日志查看页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel("日志查看 (Icons)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #ffffff; font-size: 24px;")
        layout.addWidget(label)