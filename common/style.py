# common/style.py
"""
样式加载器：读取 styles/ 目录下的所有 .qss 文件，按文件名顺序合并。
对外暴露 DARK_STYLE 字符串。
"""
import os

# 样式文件所在目录
_STYLES_DIR = os.path.join(os.path.dirname(__file__), "styles")

def _load_styles() -> str:
    """按文件名顺序读取并合并所有 .qss 文件"""
    styles = []
    # 获取所有 .qss 文件并排序（确保顺序固定）
    qss_files = sorted([f for f in os.listdir(_STYLES_DIR) if f.endswith('.qss')])
    for filename in qss_files:
        filepath = os.path.join(_STYLES_DIR, filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                styles.append(content)
        except FileNotFoundError:
            print(f"警告：样式文件 {filename} 未找到")
    return "\n".join(styles)

DARK_STYLE = _load_styles()