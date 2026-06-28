# common/ssh_client.py
"""
Paramiko SSH 客户端封装，支持连接、命令执行、SFTP 文件传输。
所有操作均为同步阻塞，建议在 QThread 中调用以避免 UI 卡顿。
"""
import paramiko
import os
from typing import Tuple, Optional


class SSHClient:
    """SSH 客户端，封装连接、命令执行和文件传输"""

    def __init__(self):
        self.client = None
        self.sftp = None
        self.connected = False

    def connect(self, host: str, port: int = 22, username: str = "", password: str = "", 
                key_filename: str = "", timeout: int = 10) -> Tuple[bool, str]:
        """
        建立 SSH 连接
        :return: (是否成功, 错误信息)
        """
        try:
            self.client = paramiko.SSHClient()
            self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            
            connect_kwargs = {
                "hostname": host,
                "port": port,
                "username": username,
                "timeout": timeout
            }
            if password:
                connect_kwargs["password"] = password
            elif key_filename:
                connect_kwargs["key_filename"] = key_filename
            else:
                return False, "请提供密码或密钥文件"
            
            self.client.connect(**connect_kwargs)
            self.connected = True
            # 打开 SFTP 会话
            self.sftp = self.client.open_sftp()
            return True, "连接成功"
        except Exception as e:
            return False, str(e)

    def disconnect(self):
        """断开连接"""
        if self.sftp:
            self.sftp.close()
        if self.client:
            self.client.close()
        self.connected = False

    def execute_command(self, command: str, timeout: int = 30) -> Tuple[str, str]:
        """
        执行命令，返回 (stdout, stderr)
        """
        if not self.connected:
            return "", "未连接"
        try:
            stdin, stdout, stderr = self.client.exec_command(command, timeout=timeout)
            out = stdout.read().decode('utf-8', errors='ignore')
            err = stderr.read().decode('utf-8', errors='ignore')
            return out, err
        except Exception as e:
            return "", str(e)

    def upload_file(self, local_path: str, remote_path: str, callback=None) -> Tuple[bool, str]:
        """
        上传文件，callback 为进度回调 (已传字节, 总字节)
        """
        if not self.connected:
            return False, "未连接"
        try:
            if not os.path.exists(local_path):
                return False, "本地文件不存在"
            total_size = os.path.getsize(local_path)
            # 使用 sftp.put 并传入回调
            self.sftp.put(local_path, remote_path, callback=callback)
            return True, "上传成功"
        except Exception as e:
            return False, str(e)

    def download_file(self, remote_path: str, local_path: str, callback=None) -> Tuple[bool, str]:
        """
        下载文件，callback 为进度回调 (已传字节, 总字节)
        """
        if not self.connected:
            return False, "未连接"
        try:
            total_size = self.sftp.stat(remote_path).st_size
            # 确保本地目录存在
            os.makedirs(os.path.dirname(os.path.abspath(local_path)), exist_ok=True)
            self.sftp.get(remote_path, local_path, callback=callback)
            return True, "下载成功"
        except Exception as e:
            return False, str(e)