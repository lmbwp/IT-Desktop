cxmtDesktop
├── main.py                         # 程序入口
├── common\
├── ssh_client.py          # SSH 客户端封装（Paramiko）
│   ├── __init__.py
│   ├── style.py                    # 样式加载器
│   └── styles\                     # 样式文件目录
│       ├── __init__.py
│       ├── 00_global.qss           # 全局基础样式（窗口、容器）
│       ├── 01_titlebar.qss         # 标题栏样式
│       ├── 02_sidebar.qss          # 侧边栏样式
│       ├── 03_content.qss          # 内容区域样式
│       ├── 04_cards.qss            # 卡片、进度条等组件
│       ├── 05_tables.qss           # 表格样式
│       └── 06_controls.qss         # 按钮、输入框等通用控件
└── client\
    ├── __init__.py                 # 客户端核心模块标识
    ├── main_window.py              # 主窗口（组装界面）
    ├── widgets\                    # 自定义控件
    │   ├── __init__.py
    │   ├── title_bar.py            # 标题栏（含窗口控制按钮）
    │   └── sidebar.py              # 侧边栏（可折叠菜单）
    └── pages\                      # 各个页面
        ├── __init__.py
        ├── dashboard_page.py       # 仪表板页面
        ├── user_page.py            # 用户管理页面
        ├── settings_page.py        # 系统设置页面
        ├── log_page.py             # 日志查看页面
        ├── placeholder_page.py     # 占位页面（用于未实现的菜单项）
        └── ssh_page.py            # SSH 管理页面（连接、命令、文件传输）