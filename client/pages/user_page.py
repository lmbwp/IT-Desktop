# client/pages/user_page.py
"""
用户管理页面（对应菜单"Controls"）。
用于展示和管理用户列表，包含表格和操作按钮。
当前为占位，可替换为完整的用户管理界面（表格、增删改按钮等）。
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PySide6.QtCore import Qt


class UserPage(QWidget):
    """用户管理页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        label = QLabel("用户管理 (Controls)")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet("color: #ffffff; font-size: 24px;")
        layout.addWidget(label)