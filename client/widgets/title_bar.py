# client/widgets/title_bar.py
"""
自定义标题栏控件。
功能：
- 显示窗口标题
- 提供最小化、最大化/还原、关闭按钮
- 支持鼠标拖拽移动窗口（非最大化状态）
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel
from PySide6.QtCore import Qt


class TitleBar(QWidget):
    """自定义标题栏，继承自QWidget，作为主窗口的顶部栏"""

    def __init__(self, parent):
        """
        初始化标题栏
        :param parent: 父窗口（通常为主窗口），用于控制窗口状态
        """
        super().__init__(parent)
        self.parent = parent
        self.setObjectName("titleBar")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # 窗口标题标签
        self.title_label = QLabel("暗黑管理客户端")
        self.title_label.setStyleSheet("color: #d4d4d4; font-size: 14px; padding-left: 12px;")
        layout.addWidget(self.title_label)

        layout.addStretch()

        # 最小化按钮
        self.min_btn = QPushButton("─")
        self.min_btn.setFixedSize(30, 30)
        self.min_btn.clicked.connect(self.parent.showMinimized)
        layout.addWidget(self.min_btn)

        # 最大化/还原按钮
        self.max_btn = QPushButton("□")
        self.max_btn.setFixedSize(30, 30)
        self.max_btn.clicked.connect(self.toggle_maximize)
        layout.addWidget(self.max_btn)

        # 关闭按钮
        self.close_btn = QPushButton("✕")
        self.close_btn.setObjectName("closeBtn")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.clicked.connect(self.parent.close)
        layout.addWidget(self.close_btn)

    def toggle_maximize(self):
        """切换窗口最大化/正常状态，并更新按钮图标"""
        if self.parent.isMaximized():
            self.parent.showNormal()
            self.max_btn.setText("□")
        else:
            self.parent.showMaximized()
            self.max_btn.setText("❐")

    def mousePressEvent(self, event):
        """记录鼠标按下位置，用于拖拽"""
        if event.button() == Qt.LeftButton:
            self.parent.drag_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        """拖拽移动窗口（非最大化时）"""
        if hasattr(self.parent, 'drag_pos') and self.parent.drag_pos is not None:
            if event.buttons() == Qt.LeftButton and not self.parent.isMaximized():
                delta = event.globalPosition().toPoint() - self.parent.drag_pos
                self.parent.move(self.parent.pos() + delta)
                self.parent.drag_pos = event.globalPosition().toPoint()