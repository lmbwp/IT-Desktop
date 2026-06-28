# client/widgets/sidebar.py
"""
侧边栏导航控件。
功能：
- 显示菜单项（图标+文字）
- 支持折叠/展开（点击折叠按钮切换）
- 发出信号携带选中菜单索引，供主窗口切换页面
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide6.QtCore import Signal


class Sidebar(QWidget):
    """侧边栏，包含折叠按钮和菜单项"""
    menu_clicked = Signal(int)  # 信号，传递被点击菜单项的索引

    def __init__(self, menu_data, parent=None):
        """
        初始化侧边栏
        :param menu_data: 菜单数据，格式为 [(图标字符, 显示文字), ...]
        :param parent: 父控件
        """
        super().__init__(parent)
        self.menu_data = menu_data
        self.menu_buttons = []          # 保存所有菜单按钮
        self.original_texts = []        # 保存每个按钮的完整文字（展开时使用）
        self.is_expanded = True         # 当前是否展开状态
        self.setObjectName("sidebar")
        self.setFixedWidth(220)         # 展开宽度

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 10, 0, 10)
        self.layout.setSpacing(0)

        # 折叠/展开按钮（汉堡图标）
        self.toggle_btn = QPushButton("☰")
        self.toggle_btn.setObjectName("toggleBtn")
        self.toggle_btn.setFixedSize(60, 40)
        self.toggle_btn.clicked.connect(self.toggle)
        self.layout.addWidget(self.toggle_btn)

        # 创建菜单按钮
        for idx, (icon, label) in enumerate(self.menu_data):
            full_text = f"{icon}  {label}"
            btn = QPushButton(full_text)
            btn.setCheckable(True)
            btn.setAutoExclusive(True)   # 同组只能选中一个
            # 点击时发射信号，传递索引
            btn.clicked.connect(lambda checked, i=idx: self.menu_clicked.emit(i))
            self.layout.addWidget(btn)
            self.menu_buttons.append(btn)
            self.original_texts.append(full_text)

        self.layout.addStretch()

        # 默认选中第一项
        self.set_current(0)

    def toggle(self):
        """切换折叠/展开状态，更新按钮文字和宽度"""
        self.is_expanded = not self.is_expanded
        new_width = 220 if self.is_expanded else 60
        self.setFixedWidth(new_width)

        # 更新每个菜单按钮的文字
        for i, btn in enumerate(self.menu_buttons):
            if self.is_expanded:
                btn.setText(self.original_texts[i])   # 显示完整文字
            else:
                btn.setText(self.menu_data[i][0])     # 仅显示图标

    def set_current(self, index):
        """设置当前选中的菜单项（高亮）"""
        for i, btn in enumerate(self.menu_buttons):
            btn.setChecked(i == index)