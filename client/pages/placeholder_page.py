# client/pages/placeholder_page.py
"""
通用占位页面，用于尚未实现功能的菜单项。
显示传入的标题文字，便于后续替换为实际页面。
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class PlaceholderPage(QWidget):
    """占位页面，显示自定义标题"""

    def __init__(self, title="占位页面", parent=None):
        """
        初始化占位页面
        :param title: 页面显示的标题文字
        :param parent: 父控件
        """
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel(f"这是 {title}")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #d4d4d4; font-size: 24px;")
        layout.addWidget(label)