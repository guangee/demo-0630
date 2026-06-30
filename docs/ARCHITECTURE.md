# 技术架构说明

## 1. 架构总览

```
┌─────────────────────────────────────────────────────────────┐
│                        浏览器 (Browser)                      │
│              Vue 3 + Element Plus + Axios                    │
└──────────────────────────┬──────────────────────────────────┘
                           │ HTTP / JSON (REST API)
                           │ 开发环境: Vite Proxy → :8000
┌──────────────────────────▼──────────────────────────────────┐
│                    Python 后端 (FastAPI)                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │  API 层  │→│ Service  │→│  Model   │→│  SQLite DB   │  │
│  │ (路由)   │ │ (业务)   │ │ (ORM)    │ │  (单文件)    │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
│         JWT 认证 · 角色权限 · Pydantic 校验                   │
└─────────────────────────────────────────────────────────────┘
```

**架构模式：** 前后端分离 + RESTful API  
**通信方式：** JSON over HTTP  
**部署形态：** 开发期前后端分别启动；生产期前端构建为静态资源，由 Nginx 托管，API 反向代理至 FastAPI

---

## 2. 技术选型

### 2.1 前端

| 类别 | 选型 | 版本建议 | 说明 |
|------|------|----------|------|
| 框架 | **Vue 3** | 3.4+ | 组合式 API，生态活跃；Vue 2 已 EOL，新项目选 Vue 3 |
| 构建工具 | **Vite** | 5.x | 启动快、HMR 体验好 |
| UI 组件库 | **Element Plus** | 2.x | 管理后台表格/表单/布局成熟，中文文档完善 |
| 路由 | Vue Router | 4.x | 按角色划分 admin / student 路由 |
| 状态管理 | **Pinia** | 2.x | 轻量，存登录态、用户信息 |
| HTTP 客户端 | Axios | 1.x | 统一封装请求、Token、错误处理 |
| 语言 | JavaScript 或 TypeScript | 可选 TS | 快速开发用 JS；团队规范强可上 TS |

> **Vue 2 说明：** 若你更熟悉 Vue 2，可改用 Vue 2.7 + Vue CLI + Element UI，但本仓库默认按 **Vue 3** 规划目录与依赖。

### 2.2 后端

| 类别 | 选型 | 版本建议 | 说明 |
|------|------|----------|------|
| Web 框架 | **FastAPI** | 0.110+ | 异步、类型提示、自动生成 OpenAPI 文档 |
| ASGI 服务器 | **Uvicorn** | 0.27+ | 开发/生产运行 FastAPI |
| ORM | **SQLAlchemy** | 2.x | 成熟稳定，与 SQLite/MySQL 切换成本低 |
| 数据校验 | **Pydantic** | 2.x | 请求/响应模型，FastAPI 内置 |
| 数据库迁移 | **Alembic** | 1.13+ | 表结构变更可版本化管理 |
| 认证 | **JWT** (python-jose) | - | 无状态 Token，适合前后端分离 |
| 密码哈希 | **passlib + bcrypt** | - | 不明文存密码 |
| 依赖管理 | **pip + requirements.txt** | - | 简单直接；后续可换 Poetry/uv |

> **为何选 FastAPI 而非 Django/Flask：**  
> - 比 Flask 结构更清晰（路由、Schema、依赖注入）  
> - 比 Django 更轻，不做服务端渲染，专注 API  
> - 自动生成 `/docs` 接口文档，联调方便  

### 2.3 数据库

| 类别 | 选型 | 说明 |
|------|------|------|
| 开发库 | **SQLite 3** | 单文件 `backend/data/dorm.db`，零配置、便于备份与演示 |
| 连接 | SQLAlchemy + `sqlite:///./data/dorm.db` | 通过换连接串可平滑迁移到 MySQL/PostgreSQL |
| 迁移 | Alembic | 初始化与后续改表走 migration |

**SQLite 使用注意：**
- 开发/单机演示足够；并发写多时后续换 MySQL
- 生产若多进程部署，需换 PostgreSQL/MySQL 或保证单 worker
- 外键建议在 SQLAlchemy 中显式开启 `PRAGMA foreign_keys=ON`

---

## 3. 项目目录结构

```
0630-stu-manage/
├── README.md                 # 需求 + 技术栈摘要
├── docs/
│   └── ARCHITECTURE.md       # 本文件：详细架构
├── backend/                  # Python 后端
│   ├── requirements.txt
│   ├── .env.example          # 环境变量示例（SECRET_KEY、DB 路径等）
│   ├── alembic.ini
│   ├── alembic/              # 数据库迁移脚本
│   ├── data/                 # SQLite 文件目录（gitignore）
│   │   └── dorm.db
│   └── app/
│       ├── main.py           # FastAPI 入口
│       ├── config.py         # 配置加载
│       ├── database.py       # 引擎、Session、Base
│       ├── deps.py           # 依赖：当前用户、DB Session
│       ├── core/
│       │   ├── security.py   # JWT、密码哈希
│       │   └── exceptions.py # 统一异常
│       ├── models/           # SQLAlchemy 模型
│       │   ├── user.py
│       │   ├── clazz.py
│       │   ├── student.py
│       │   ├── dorm.py
│       │   ├── swap.py
│       │   ├── repair.py
│       │   └── lost_found.py
│       ├── schemas/          # Pydantic 请求/响应模型
│       │   └── ...
│       ├── api/
│       │   ├── router.py     # 总路由挂载
│       │   └── v1/
│       │       ├── auth.py
│       │       ├── classes.py
│       │       ├── students.py
│       │       ├── dorms.py
│       │       ├── swaps.py
│       │       ├── repairs.py
│       │       └── lost_found.py
│       └── services/         # 业务逻辑（可选，复杂逻辑从 api 下沉）
│           └── ...
├── frontend/                 # Vue 3 前端
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.js
│       ├── App.vue
│       ├── api/              # 按模块封装 Axios
│       │   ├── request.js    # 实例、拦截器
│       │   ├── auth.js
│       │   └── ...
│       ├── router/
│       │   └── index.js      # 路由 + 守卫（角色）
│       ├── stores/
│       │   └── user.js       # Pinia：token、角色、用户信息
│       ├── views/
│       │   ├── login/
│       │   ├── admin/        # 管理员页面
│       │   └── student/      # 学生页面
│       ├── components/       # 公共组件
│       ├── layouts/          # AdminLayout / StudentLayout
│       └── utils/            # 工具函数
└── .gitignore
```

---

## 4. API 设计约定

| 约定 | 说明 |
|------|------|
| 前缀 | `/api/v1` |
| 认证 | Header: `Authorization: Bearer <token>` |
| 成功响应 | `{ "code": 0, "message": "ok", "data": ... }` 或直接返回 Pydantic 模型（二选一，项目内统一） |
| 错误响应 | HTTP 4xx/5xx + `{ "detail": "..." }`（FastAPI 默认）或统一 `{ "code": xxx, "message": "..." }` |
| 分页 | `?page=1&page_size=20`，响应含 `total` |
| 文档 | 开发访问 `http://localhost:8000/docs` |

**角色与接口权限：**

| 模块 | 管理员 | 学生 |
|------|--------|------|
| 登录/登出 | ✓ | ✓ |
| 班级/学生 CRUD | ✓ | 只读本人 |
| 宿舍/分配/楼层视图 | ✓ | 只读本人宿舍 |
| 调换申请 | 审批 | 提交/查看自己的 |
| 报修工单 | 全部管理 | 提交/查看自己的 |
| 失物招领 | 发布/管理 | 浏览 |

---

## 5. 认证与权限

```
登录 POST /api/v1/auth/login
  → 校验用户名密码
  → 签发 JWT（payload: sub=user_id, role=admin|student, exp=...）
  → 前端存 localStorage / sessionStorage

后续请求
  → Axios 拦截器附加 Authorization
  → FastAPI Depends(get_current_user)
  → 路由级 Depends(require_admin) / require_student
```

- 密码：`bcrypt` 哈希，禁止明文
- Token 有效期：建议 24h（可配置 refresh，首版可不做）
- 前端路由守卫：无 Token 跳登录；角色不匹配跳 403 或首页

---

## 6. 开发环境

| 工具 | 版本建议 |
|------|----------|
| Python | 3.10+ |
| Node.js | 18+ 或 20 LTS |
| 包管理 | pip / npm 或 pnpm |

### 6.1 后端启动（规划）

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head          # 初始化表
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6.2 前端启动（规划）

```bash
cd frontend
npm install
npm run dev    # 默认 http://localhost:5173
```

### 6.3 Vite 代理（开发跨域）

```javascript
// vite.config.js
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true,
    },
  },
},
```

---

## 7. 后端依赖清单（requirements.txt 预览）

```text
fastapi>=0.110.0
uvicorn[standard]>=0.27.0
sqlalchemy>=2.0.0
alembic>=1.13.0
pydantic>=2.0.0
pydantic-settings>=2.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.9
```

---

## 8. 数据库迁移路径（SQLite → MySQL）

后期只需修改配置，业务代码基本不动：

```python
# 开发
DATABASE_URL = "sqlite:///./data/dorm.db"

# 生产示例
DATABASE_URL = "mysql+pymysql://user:pass@localhost/dorm?charset=utf8mb4"
```

安装 `pymysql` 或 `psycopg2-binary`，执行 Alembic 迁移即可。

---

## 9. 版本与决策记录

| 日期 | 决策 |
|------|------|
| 2026-06-30 | 前后端分离；后端 FastAPI + SQLAlchemy + SQLite；前端 Vue 3 + Vite + Element Plus + Pinia |
