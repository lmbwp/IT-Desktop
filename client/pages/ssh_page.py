# client/pages/ssh_page.py
"""
SSH 管理页面，提供连接、命令执行、文件传输界面。
所有耗时操作在后台线程中执行，避免 UI 冻结。
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QProgressBar,
    QGroupBox, QFileDialog, QMessageBox, QSpinBox, QCheckBox
)
from PySide6.QtCore import QThread, Signal, Qt, QObject
import os

from common.ssh_client import SSHClient


class SSHWorker(QObject):
    """后台工作线程，执行 SSH 操作"""
    finished = Signal(object)       # 返回结果 (成功标志, 消息或数据)
    output_received = Signal(str)   # 命令输出 (stdout)
    error_received = Signal(str)    # 命令错误 (stderr)
    progress_updated = Signal(int, int)  # 文件传输进度 (已传, 总)

    def __init__(self, ssh_client: SSHClient):
        super().__init__()
        self.ssh = ssh_client
        self.command = ""
        self.local_path = ""
        self.remote_path = ""
        self.action = ""   # "command", "upload", "download"

    def run_command(self, command: str):
        self.action = "command"
        self.command = command
        self._do_work()

    def upload(self, local_path: str, remote_path: str):
        self.action = "upload"
        self.local_path = local_path
        self.remote_path = remote_path
        self._do_work()

    def download(self, remote_path: str, local_path: str):
        self.action = "download"
        self.remote_path = remote_path
        self.local_path = local_path
        self._do_work()

    def _do_work(self):
        """执行具体操作（在工作线程中运行）"""
        try:
            if self.action == "command":
                out, err = self.ssh.execute_command(self.command)
                if err:
                    self.error_received.emit(err)
                else:
                    self.output_received.emit(out)
                self.finished.emit((True, "命令执行完成"))
            elif self.action == "upload":
                def progress_cb(transferred, total):
                    self.progress_updated.emit(transferred, total)
                success, msg = self.ssh.upload_file(self.local_path, self.remote_path, progress_cb)
                self.finished.emit((success, msg))
            elif self.action == "download":
                def progress_cb(transferred, total):
                    self.progress_updated.emit(transferred, total)
                success, msg = self.ssh.download_file(self.remote_path, self.local_path, progress_cb)
                self.finished.emit((success, msg))
        except Exception as e:
            self.finished.emit((False, str(e)))


class SSHPage(QWidget):
    """SSH 管理页面"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ssh = SSHClient()
        self.worker = None
        self.thread = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # ---------- 连接区域 ----------
        conn_group = QGroupBox("SSH 连接设置")
        conn_layout = QGridLayout(conn_group)

        # 主机
        conn_layout.addWidget(QLabel("主机:"), 0, 0)
        self.host_edit = QLineEdit("192.168.1.100")
        conn_layout.addWidget(self.host_edit, 0, 1)

        # 端口
        conn_layout.addWidget(QLabel("端口:"), 0, 2)
        self.port_spin = QSpinBox()
        self.port_spin.setRange(1, 65535)
        self.port_spin.setValue(22)
        conn_layout.addWidget(self.port_spin, 0, 3)

        # 用户名
        conn_layout.addWidget(QLabel("用户名:"), 1, 0)
        self.user_edit = QLineEdit("root")
        conn_layout.addWidget(self.user_edit, 1, 1)

        # 密码
        conn_layout.addWidget(QLabel("密码:"), 1, 2)
        self.pass_edit = QLineEdit()
        self.pass_edit.setEchoMode(QLineEdit.Password)
        conn_layout.addWidget(self.pass_edit, 1, 3)

        # 密钥文件
        conn_layout.addWidget(QLabel("密钥文件:"), 2, 0)
        self.key_edit = QLineEdit()
        self.key_edit.setPlaceholderText("可选，私钥文件路径")
        conn_layout.addWidget(self.key_edit, 2, 1, 1, 2)
        self.key_btn = QPushButton("浏览...")
        self.key_btn.clicked.connect(self._browse_key)
        conn_layout.addWidget(self.key_btn, 2, 3)

        # 连接按钮 + 状态
        self.connect_btn = QPushButton("连接")
        self.connect_btn.clicked.connect(self._toggle_connection)
        conn_layout.addWidget(self.connect_btn, 3, 0, 1, 2)
        self.status_label = QLabel("未连接")
        self.status_label.setStyleSheet("color: #aaaaaa;")
        conn_layout.addWidget(self.status_label, 3, 2, 1, 2)

        layout.addWidget(conn_group)

        # ---------- 命令执行区域 ----------
        cmd_group = QGroupBox("执行命令")
        cmd_layout = QVBoxLayout(cmd_group)

        cmd_input_layout = QHBoxLayout()
        self.cmd_edit = QLineEdit()
        self.cmd_edit.setPlaceholderText("输入命令，如 ls -la")
        cmd_input_layout.addWidget(self.cmd_edit)
        self.exec_btn = QPushButton("执行")
        self.exec_btn.clicked.connect(self._execute_command)
        cmd_input_layout.addWidget(self.exec_btn)
        cmd_layout.addLayout(cmd_input_layout)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)
        self.output_text.setStyleSheet("font-family: Consolas, monospace;")
        cmd_layout.addWidget(self.output_text)

        layout.addWidget(cmd_group, 1)

        # ---------- 文件传输区域 ----------
        file_group = QGroupBox("文件传输 (SFTP)")
        file_layout = QGridLayout(file_group)

        # 本地路径
        file_layout.addWidget(QLabel("本地文件:"), 0, 0)
        self.local_file_edit = QLineEdit()
        self.local_file_edit.setPlaceholderText("本地文件路径")
        file_layout.addWidget(self.local_file_edit, 0, 1)
        self.local_browse_btn = QPushButton("浏览...")
        self.local_browse_btn.clicked.connect(self._browse_local_file)
        file_layout.addWidget(self.local_browse_btn, 0, 2)

        # 远程路径
        file_layout.addWidget(QLabel("远程路径:"), 1, 0)
        self.remote_file_edit = QLineEdit()
        self.remote_file_edit.setPlaceholderText("远程路径，如 /tmp/file.txt")
        file_layout.addWidget(self.remote_file_edit, 1, 1)

        # 传输按钮
        upload_btn = QPushButton("上传 →")
        upload_btn.clicked.connect(self._upload_file)
        download_btn = QPushButton("← 下载")
        download_btn.clicked.connect(self._download_file)

        btn_layout = QHBoxLayout()
        btn_layout.addWidget(upload_btn)
        btn_layout.addWidget(download_btn)
        btn_layout.addStretch()
        file_layout.addLayout(btn_layout, 2, 0, 1, 3)

        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        file_layout.addWidget(self.progress_bar, 3, 0, 1, 3)

        layout.addWidget(file_group)

        # 初始化状态
        self._update_ui_state(False)

    def _browse_key(self):
        """选择私钥文件"""
        file_path, _ = QFileDialog.getOpenFileName(self, "选择私钥文件", "", "所有文件 (*)")
        if file_path:
            self.key_edit.setText(file_path)

    def _browse_local_file(self):
        """选择本地文件（用于上传）"""
        file_path, _ = QFileDialog.getOpenFileName(self, "选择本地文件")
        if file_path:
            self.local_file_edit.setText(file_path)

    def _toggle_connection(self):
        """连接/断开切换"""
        if self.ssh.connected:
            self._disconnect()
        else:
            self._connect()

    def _connect(self):
        """建立连接"""
        host = self.host_edit.text().strip()
        port = self.port_spin.value()
        username = self.user_edit.text().strip()
        password = self.pass_edit.text()
        key_file = self.key_edit.text().strip()

        if not host or not username:
            QMessageBox.warning(self, "警告", "请填写主机和用户名")
            return
        if not password and not key_file:
            QMessageBox.warning(self, "警告", "请提供密码或私钥")
            return

        # 禁用界面
        self.connect_btn.setEnabled(False)
        self.connect_btn.setText("连接中...")
        self.status_label.setText("正在连接...")
        self.status_label.setStyleSheet("color: #ff9800;")

        # 在线程中连接
        self.thread = QThread()
        self.worker = SSHWorker(self.ssh)
        self.worker.moveToThread(self.thread)

        # 由于连接方法是同步的，我们直接在 worker 中创建一个连接任务
        # 但 worker 没有专门连接的方法，我们使用一个自定义任务
        # 为了简单，我们继承 SSHWorker 并添加 connect 方法，或直接使用 lambda
        # 更简单：直接在线程中执行 connect，但为了保持一致性，我们采用 QThread 的 run
        # 我们定义一个连接任务
        class ConnectWorker(QObject):
            finished = Signal(bool, str)
            def __init__(self, ssh_client, host, port, username, password, key_file):
                super().__init__()
                self.ssh = ssh_client
                self.host = host
                self.port = port
                self.username = username
                self.password = password
                self.key_file = key_file
            def do_connect(self):
                success, msg = self.ssh.connect(
                    self.host, self.port, self.username, self.password, self.key_file
                )
                self.finished.emit(success, msg)

        self.connect_worker = ConnectWorker(self.ssh, host, port, username, password, key_file)
        self.connect_worker.moveToThread(self.thread)
        self.thread.started.connect(self.connect_worker.do_connect)
        self.connect_worker.finished.connect(self._on_connect_finished)
        self.thread.start()

    def _on_connect_finished(self, success, msg):
        """连接完成回调"""
        self.thread.quit()
        self.thread.wait()
        self.connect_btn.setEnabled(True)
        if success:
            self.status_label.setText("已连接")
            self.status_label.setStyleSheet("color: #4caf50;")
            self.connect_btn.setText("断开")
            self._update_ui_state(True)
            QMessageBox.information(self, "成功", "连接成功！")
        else:
            self.status_label.setText("连接失败")
            self.status_label.setStyleSheet("color: #f44336;")
            self.connect_btn.setText("连接")
            self._update_ui_state(False)
            QMessageBox.critical(self, "连接失败", f"错误信息：{msg}")

    def _disconnect(self):
        """断开连接"""
        self.ssh.disconnect()
        self.status_label.setText("未连接")
        self.status_label.setStyleSheet("color: #aaaaaa;")
        self.connect_btn.setText("连接")
        self._update_ui_state(False)
        self.output_text.clear()
        self.progress_bar.setVisible(False)

    def _update_ui_state(self, connected: bool):
        """更新界面控件状态"""
        self.exec_btn.setEnabled(connected)
        self.cmd_edit.setEnabled(connected)
        # 文件传输相关
        self.local_file_edit.setEnabled(connected)
        self.remote_file_edit.setEnabled(connected)
        self.local_browse_btn.setEnabled(connected)
        # 连接按钮本身已经启用

    def _execute_command(self):
        """执行命令"""
        command = self.cmd_edit.text().strip()
        if not command:
            return
        self.output_text.append(f"> {command}")
        self.exec_btn.setEnabled(False)

        # 在工作线程中执行
        self.thread = QThread()
        self.worker = SSHWorker(self.ssh)
        self.worker.moveToThread(self.thread)
        self.worker.output_received.connect(self._on_command_output)
        self.worker.error_received.connect(self._on_command_error)
        self.worker.finished.connect(self._on_command_finished)
        self.thread.started.connect(lambda: self.worker.run_command(command))
        self.thread.start()

    def _on_command_output(self, text):
        self.output_text.append(text)

    def _on_command_error(self, text):
        self.output_text.append(f"错误: {text}")

    def _on_command_finished(self, result):
        self.exec_btn.setEnabled(True)
        self.thread.quit()
        self.thread.wait()

    def _upload_file(self):
        local = self.local_file_edit.text().strip()
        remote = self.remote_file_edit.text().strip()
        if not local or not remote:
            QMessageBox.warning(self, "警告", "请填写本地和远程路径")
            return
        if not os.path.exists(local):
            QMessageBox.warning(self, "警告", "本地文件不存在")
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        self.thread = QThread()
        self.worker = SSHWorker(self.ssh)
        self.worker.moveToThread(self.thread)
        self.worker.progress_updated.connect(self._update_progress)
        self.worker.finished.connect(self._on_transfer_finished)
        self.thread.started.connect(lambda: self.worker.upload(local, remote))
        self.thread.start()

    def _download_file(self):
        remote = self.remote_file_edit.text().strip()
        local = self.local_file_edit.text().strip()
        if not remote or not local:
            QMessageBox.warning(self, "警告", "请填写本地和远程路径")
            return

        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)

        self.thread = QThread()
        self.worker = SSHWorker(self.ssh)
        self.worker.moveToThread(self.thread)
        self.worker.progress_updated.connect(self._update_progress)
        self.worker.finished.connect(self._on_transfer_finished)
        self.thread.started.connect(lambda: self.worker.download(remote, local))
        self.thread.start()

    def _update_progress(self, transferred, total):
        if total > 0:
            self.progress_bar.setMaximum(total)
            self.progress_bar.setValue(transferred)

    def _on_transfer_finished(self, result):
        success, msg = result
        self.progress_bar.setVisible(False)
        self.thread.quit()
        self.thread.wait()
        if success:
            QMessageBox.information(self, "成功", msg)
        else:
            QMessageBox.critical(self, "失败", f"传输失败：{msg}")