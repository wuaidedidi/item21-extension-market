# 可插拔扩展中心与模块市场

> 让企业内部插件从发布、审核、安装、升级到统计形成可追踪的闭环。

## 🛠 技术栈
- Frontend: Vue 3 + Vite + Element Plus + Pinia + Vue Router + Zod
- Backend: Python FastAPI + SQLAlchemy 2.x + Pydantic
- Database: SQLite，数据库文件位于后端容器 `/app/data/app.db`
- Infra: 单 Dockerfile，后端同时托管前端静态资源

## 🚀 启动指南 (How to Run)
1. 进入 `environment/` 目录。
2. 执行：`docker build -t extension-market -f Dockerfile .`
3. 启动容器：`docker run --rm -p 8000:8000 extension-market`
4. 打开 `http://localhost:8000` 完成登录和验收。

## 🔗 服务地址 (Services)
- Frontend: http://localhost:8000
- Backend Swagger: http://localhost:8000/docs
- Health Check: http://localhost:8000/health
- Database: SQLite 文件位于容器内 `/app/data/app.db`

## 🧪 测试账号
- Admin: `admin` / `123456`
- Reviewer: `reviewer` / `123456`
- Developer: `dev01` / `123456`
- User: `user01` / `123456`

首次启动会自动创建表结构并写入演示数据；若 `admin` 已存在，系统会自动修正为启用的管理员账号并重置密码为 `123456`。

## 📷 功能介绍
- 模块发布管理：开发者创建模块、编辑说明、提交审核。
- 审核流转管理：审核员或管理员通过、驳回模块，并保留审核日志。
- 插件分类管理：管理员维护分类，删除有关联模块的分类时会返回友好提示。
- 安装记录管理：用户安装启用模块，系统记录安装版本、启用状态与升级提醒。
- 版本更新管理：开发者发布新版本，系统通知已安装用户并记录升级历史。
- 评分评论管理：已安装用户可评分评论，平均评分实时回写模块。
- 使用统计：看板展示今日安装数、模块总数、待审核数、平均评分、活跃用户数和趋势图。
- 兼容性说明：模块详情页展示平台、版本范围和兼容说明。

## 🏗️ System Architecture
```mermaid
flowchart LR
  User[企业用户 / 开发者 / 审核员 / 管理员] --> FE[Vue 3 + Element Plus 前端]
  FE --> API[FastAPI REST API]
  API --> Auth[JWT 鉴权与角色权限]
  API --> Service[模块市场业务服务]
  Service --> ORM[SQLAlchemy 2.x ORM]
  ORM --> DB[(SQLite app.db)]
```

核心模块职责：
- `auth`：登录、注册、个人中心、密码修改与当前用户信息。
- `extensions`：模块发布、审核、安装、升级、评论、版本与兼容性说明。
- `categories`：分类增删改查与关联保护。
- `dashboard`：数据指标与趋势统计。

## 💾 Database Design
```mermaid
erDiagram
  users ||--o{ extensions : develops
  extension_categories ||--o{ extensions : classifies
  extensions ||--o{ version_releases : has
  extensions ||--o{ install_records : installed
  extensions ||--o{ review_logs : reviewed
  extensions ||--o{ comments : receives
  extensions ||--o{ compatibility_notes : documents
  users ||--o{ install_records : installs
  users ||--o{ comments : writes
  users ||--o{ review_logs : audits
  extensions ||--o{ usage_stats : aggregates
```

关键数据配置：
- Type: SQLite
- Backend Path: `/app/data/app.db`
- Persistence: Docker Volume `sqlite_data`
- ORM: SQLAlchemy 2.x，禁止拼接原始 SQL 字符串

## 🔌 接口说明
- `POST /api/auth/login`：登录并返回访问令牌。
- `POST /api/auth/register`：注册普通使用者账号。
- `GET /api/dashboard/metrics`：获取看板指标。
- `GET /api/extensions`：分页查询模块列表。
- `POST /api/extensions`：开发者创建模块。
- `POST /api/extensions/{id}/submit`：提交审核。
- `POST /api/extensions/{id}/review`：审核通过或驳回。
- `POST /api/extensions/{id}/install`：安装并启用模块。
- `POST /api/extensions/{id}/versions`：发布新版本并通知安装用户。
- `GET /api/extensions/install-records`：查看安装记录。
- `POST /api/extensions/records/{id}/upgrade`：升级安装记录。
- `POST /api/extensions/{id}/comments`：提交评分评论。
- `GET /api/categories`：获取插件分类。

完整接口可在 Swagger 查看：http://localhost:8000/docs

## 🧭 Development Trajectory & Key Features
1. 数据建模：围绕 `extensions`、`version_releases`、`install_records`、`review_logs`、`usage_stats` 建立真实关系。
2. 业务闭环：实现发布、审核、安装、评分、统计、版本通知与升级。
3. 前端权限：根据管理员、开发者、审核员、普通用户展示不同菜单和操作。
4. 交互打磨：登录页、模块卡片、统计卡片、版本列表和安装记录表格均接入真实 API。
5. 容器交付：前端和后端统一由单 Dockerfile 一键启动。

## 📁 Project Structure
```text
environment/
├── Dockerfile
└── repo/
    ├── README.md                 # 项目交付文档
    ├── backend/
    │   ├── requirements.txt      # Python 依赖
    │   ├── data/                 # SQLite 数据目录
    │   └── app/
    │       ├── api/              # REST 路由
    │       ├── core/             # 配置、鉴权、日志、统一响应
    │       ├── db/               # SQLAlchemy 会话
    │       ├── models/           # ORM 实体
    │       ├── schemas/          # Pydantic DTO
    │       └── services/         # 种子数据与业务服务
    └── frontend/
        ├── nginx.conf            # 保留的前端静态服务配置
        └── src/
            ├── api/              # API 封装
            ├── components/       # 统计卡、模块卡
            ├── router/           # 路由守卫与权限
            ├── stores/           # 登录状态
            ├── styles/           # 全局主题
            └── views/            # 页面视图
```

## 🔧 Professional Engineering Practices
| 维度 | 已实现 |
| --- | --- |
| 标准日志 | 后端使用 Python `logging` 输出到 stdout，支持 `docker logs` 查看 |
| 统一错误处理 | 后端统一 `{code, message, data}`；前端拦截器 2 秒消息去重 |
| 数据校验 | 后端 Pydantic DTO；前端 Element Plus 表单 + Zod 邮箱校验 |
| 角色权限 | 路由守卫 + 后端依赖校验，按角色显示菜单和操作 |
| 数据持久化 | SQLite 文件保存在容器内 `/app/data/app.db`，重启容器不丢数据 |
| 初始化数据 | 应用启动自动建表和写入演示数据 |
| 响应式界面 | 登录页、后台布局、卡片、表格和弹窗均适配移动端 |
| 中文编码 | 前后端文件与初始化数据均使用 UTF-8 |

## 🐳 Docker 镜像源配置
- 后端运行镜像：`python:3.11-slim`
- 前端构建镜像：`node:20-alpine`
- Dockerfile 使用官方镜像源和 `npm ci`，没有额外的公网私有镜像依赖。

容器内统一监听 `8000`，浏览器直接访问 `http://localhost:8000`。
