# main.py
"""
应用程序入口文件。
初始化 QApplication，加载全局样式表，创建并显示主窗口。
"""
import sys
import os
# 将项目根目录添加到 Python 路径，确保模块导入正常
sys.path.insert(0, os.path.dirname(__file__))

from PySide6.QtWidgets import QApplication
from common.style import DARK_STYLE
from client.main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyleSheet(DARK_STYLE)   # 应用全局暗黑样式
    window = MainWindow()
    window.show()
    sys.exit(app.exec())