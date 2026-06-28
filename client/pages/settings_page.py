# client/pages/settings_page.py
"""
系统设置页面（对应菜单"Colors"）。
提供配置项输入和保存功能。
当前为占位，可替换为完整的设置界面（输入框、保存按钮等）。
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class SettingsPage(QWidget):
    """系统设置页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel("系统设置 (Colors)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #ffffff; font-size: 24px;")
        layout.addWidget(label)