# WHU Weekend · 武大周末

武大学生自己的周末去处发现平台。发现武大周边好吃的、好玩的、值得打卡的——来自真实同学的推荐。

## 界面预览

> 截图待补充  
> *建议：运行项目后截取首页和详情页，替换为实际截图*

## 功能

- **地点发现** — 首页按主题推荐：今日推荐、隐藏小店、学生价、情侣约会、citywalk 等
- **搜索筛选** — 按关键词搜索，按分类筛选
- **地点详情** — 查看地点信息、评分、图片、推荐语
- **用户系统** — 注册、登录、个人收藏
- **收藏地点** — 收藏想去的地方，集中管理
- **点评打分** — 对去过的地方写点评、打 1–5 星
- **上传照片** — 分享你拍到的真实场景

## 技术栈

| 前端 | 后端 | 数据库 |
| --- | --- | --- |
| Bootstrap 5 | Python Flask | SQLite |
| 自定义 CSS | SQLAlchemy ORM | |
| Vanilla JS | Flask-Login | |

## 快速开始

### 环境要求

- Python 3.10+
- pip

### 安装

```bash
# 1. 克隆仓库
git clone <仓库地址>
cd whu-weekend

# 2. 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate
# Mac / Linux
# source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 填充测试数据（可选）
python seed.py

# 5. 启动
python app.py
```

访问 http://127.0.0.1:5000

### 说明

- 首次运行会自动创建 SQLite 数据库（`instance/whu.db`）
- `seed.py` 会写入 50+ 条测试地点数据；已有数据时自动跳过
- 不执行 seed.py 也能启动，但首页会没有数据

## 项目结构

```
whu-weekend/
├── app.py                 # Flask 应用入口 + 路由
├── config.py              # 配置
├── models.py              # 数据模型
├── seed.py                # 测试数据填充
├── requirements.txt       # Python 依赖
├── .gitignore
├── instance/              # SQLite 数据库（本地生成，不上传）
├── static/
│   ├── css/
│   │   ├── style.css      # 全局样式
│   │   └── auth.css       # 登录/注册页样式
│   ├── js/
│   │   └── main.js        # 前端交互
│   └── uploads/           # 用户上传图片
└── templates/
    ├── base.html          # 基础布局
    ├── index.html         # 首页
    ├── spot.html          # 地点详情
    ├── login.html         # 登录
    ├── register.html      # 注册
    └── includes/
        ├── navbar.html
        ├── spot_card.html
        └── toast.html
```

## 团队协作

### Git 工作流建议

```
main        稳定分支，可运行版本
  └─ feat/*  功能开发分支
  └─ fix/*   修复分支
```

流程：

1. 从 main 创建功能分支：`git checkout -b feat/xxx`
2. 开发完成后提交：`git commit -m "feat: 添加xxx功能"`
3. 推送到远程：`git push origin feat/xxx`
4. 创建 Pull Request，合并到 main

### 分工建议

| 模块 | 文件 | 适合 |
| --- | --- | --- |
| 路由与后端逻辑 | `app.py` | 后端开发 |
| 数据模型 | `models.py` | 后端开发 |
| 页面模板 | `templates/*.html` | 前端开发 |
| 样式 | `static/css/*.css` | 前端开发 |
| 前端交互 | `static/js/main.js` | 前端开发 |
| 样式和文案 | `templates/` + `static/css/` | UI/UX 设计 |

### 容易冲突的文件

- `app.py` — 多人同时加路由容易冲突，建议每人负责独立功能
- `templates/index.html` — 首页的推荐模块调整，建议事先沟通

## License

MIT
