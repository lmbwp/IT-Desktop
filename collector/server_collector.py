# collector/server_collector.py
"""
模拟测试服务器数据采集器。
实际使用时，可替换为调用真实 API 获取 CPU、内存等指标。
"""
import random
from typing import List, Dict, Any

class ServerCollector:
    """模拟采集器，生成随机指标数据"""

    def __init__(self, server_url: str = "http://localhost:8080"):
        self.server_url = server_url
        # 可采集的指标列表
        self.metrics = ["cpu_usage", "memory_usage", "response_time", "disk_usage"]

    def collect(self, server_name: str = "test-server") -> List[Dict[str, Any]]:
        """
        模拟采集一次数据，返回指标列表
        :param server_name: 服务器标识
        :return: 列表，每项包含 server_name, metric_name, value, unit
        """
        data = []
        # CPU 使用率 10~90%
        data.append({
            "server_name": server_name,
            "metric_name": "cpu_usage",
            "value": round(random.uniform(10, 90), 1),
            "unit": "%"
        })
        # 内存使用率 20~85%
        data.append({
            "server_name": server_name,
            "metric_name": "memory_usage",
            "value": round(random.uniform(20, 85), 1),
            "unit": "%"
        })
        # 响应时间 10~500ms
        data.append({
            "server_name": server_name,
            "metric_name": "response_time",
            "value": round(random.uniform(10, 500), 1),
            "unit": "ms"
        })
        # 磁盘使用率 10~80%
        data.append({
            "server_name": server_name,
            "metric_name": "disk_usage",
            "value": round(random.uniform(10, 80), 1),
            "unit": "%"
        })
        return data