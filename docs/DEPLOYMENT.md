# 部署指南

本文说明如何将学生宿舍管理系统部署到生产/演示环境。

---

## 1. 生产构建

### 1.1 后端

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env：更换 SECRET_KEY，按需修改 DATABASE_URL
```

启动（生产建议使用多 worker 或进程管理器）：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

> SQLite 仅适合单 worker；多进程请换 MySQL/PostgreSQL。

写入演示数据（可选）：

```bash
python -m scripts.seed_demo
```

### 1.2 前端

```bash
cd frontend
npm install
npm run build
```

构建产物位于 `frontend/dist/`，可部署到 Nginx、OSS 或任意静态服务器。

本地预览构建结果：

```bash
npm run preview
```

---

## 2. Nginx 反向代理

项目提供示例配置：[deploy/nginx.conf](../deploy/nginx.conf)

**要点：**

- 静态文件：`root` 指向 `frontend/dist`
- SPA 路由：`try_files $uri $uri/ /index.html`
- API 代理：`location /api/` → `http://127.0.0.1:8000`（或 upstream 名称）

**单机部署示例（非 Docker）：**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /var/www/dorm-frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

部署后访问 `http://your-domain.com` 即可使用系统。

---

## 3. Docker Compose 一键启动

**前置：** 已安装 Docker 与 Docker Compose，且已完成前端构建。

```bash
# 1. 构建前端
cd frontend && npm install && npm run build && cd ..

# 2. 准备后端环境变量
cp backend/.env.example backend/.env

# 3. 启动
docker compose up -d --build
```

访问：**http://localhost:8080**

- 静态页面与 API 均由 Nginx 统一入口（8080）
- 后端数据持久化在 Docker volume `dorm_data`

停止服务：

```bash
docker compose down
```

---

## 4. SQLite → MySQL 迁移（可选）

### 4.1 安装驱动

在 `requirements.txt` 增加：

```
pymysql>=1.1.0
```

### 4.2 修改连接串

`.env` 示例：

```
DATABASE_URL=mysql+pymysql://dorm_user:your_password@127.0.0.1:3306/dorm_manage?charset=utf8mb4
```

### 4.3 初始化表结构

**方式 A — 空库建表（推荐新项目）：**

```bash
# 设置 MySQL 连接后启动一次后端，init_db 会 create_all
uvicorn app.main:app --host 127.0.0.1 --port 8000
python -m scripts.seed_demo
```

**方式 B — 从 SQLite 导出数据：**

1. 使用 `sqlite3 backend/data/dorm.db .dump > dump.sql` 导出
2. 手工调整 SQL 语法差异（自增、枚举等）后导入 MySQL  
3. 或使用 Alembic 迁移脚本统一管理（后续迭代建议引入 Alembic）

### 4.4 注意事项

| 项目 | SQLite | MySQL |
|------|--------|-------|
| 并发写 | 弱 | 强 |
| 部署 worker 数 | 建议 1 | 可多 worker |
| 外键 | PRAGMA 开启 | 默认支持 |
| 枚举字段 | SQLAlchemy Enum | 需确认 charset=utf8mb4 |

生产环境务必更换 `SECRET_KEY`，并限制数据库账号权限。

---

## 5. 环境变量说明

| 变量 | 必填 | 说明 |
|------|------|------|
| `SECRET_KEY` | 是 | JWT 签名密钥 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 否 | Token 有效期，默认 1440 |
| `DATABASE_URL` | 否 | 默认 SQLite 文件库 |
| `TESTING` | 否 | 设为 `1` 时跳过 init_db（测试用） |

详见 [backend/.env.example](../backend/.env.example)。

---

## 6. 健康检查

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}
```

Docker / Nginx 部署时可通过 `/health` 配置探活。

---

## 7. 常见问题

**Q: 前端 API 请求 404**  
A: 确认 Nginx 将 `/api/` 代理到后端，且后端已启动。

**Q: 登录后立即 401**  
A: 检查前后端是否同源或 CORS 配置；生产建议同域部署避免跨域。

**Q: Docker 启动后页面空白**  
A: 确认已执行 `npm run build`，且 `frontend/dist` 目录非空。

**Q: 演示数据重复**  
A: 运行 `python -m scripts.seed_demo --force` 清除后重写。
