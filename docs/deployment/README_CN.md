# OBE成果导向教育达成度分析系统 - 部署指南

## 概述

本指南提供了在各种环境（从开发到生产）中部署OBE成果导向教育达成度分析系统的全面说明。

---

## 目录

1. [环境要求](#环境要求)
2. [Docker快速启动](#docker快速启动)
3. [生产环境部署](#生产环境部署)
4. [手动安装](#手动安装)
5. [配置说明](#配置说明)
6. [数据库设置](#数据库设置)
7. [安全加固](#安全加固)
8. [监控与日志](#监控与日志)
9. [备份与恢复](#备份与恢复)
10. [故障排查](#故障排查)

---

## 环境要求

### 系统要求

| 组件 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 2核 | 4核以上 |
| 内存 | 4 GB | 8 GB以上 |
| 存储 | 20 GB | 50 GB以上 SSD |
| 操作系统 | Ubuntu 20.04 / CentOS 8 | Ubuntu 22.04 LTS |

### 软件要求

| 软件 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 后端运行时 |
| Node.js | 18+ | 前端构建 |
| PostgreSQL | 15+ | 主数据库 |
| Redis | 7+ | 缓存与队列 |
| Docker | 24+ | 容器化 |
| Nginx | 1.24+ | 反向代理 |

---

## Docker快速启动

### 1. 克隆仓库

```bash
git clone https://github.com/your-org/obe-attainment-analysis.git
cd obe-attainment-analysis
```

### 2. 配置环境

```bash
# 复制示例配置
cp .env.example .env

# 编辑配置
nano .env
```

**必要配置项：**

```bash
# 数据库
POSTGRES_PASSWORD=您的安全密码
DATABASE_URL=postgresql+asyncpg://obe_user:您的安全密码@db:5432/obe_db

# 安全 - 生产环境必须修改
SECRET_KEY=生成一个32位随机字符串
JWT_SECRET_KEY=生成另一个32位随机字符串

# Redis
REDIS_URL=redis://redis:6379/0

# LLM（可选）
OPENAI_API_KEY=sk-您的openai密钥
ANTHROPIC_API_KEY=sk-ant-您的anthropic密钥
```

### 3. 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 检查状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 4. 初始化数据库

```bash
# 运行迁移
docker-compose exec backend alembic upgrade head

# 填充示例数据（可选）
docker-compose exec backend python -m app.scripts.seed_data
```

### 5. 访问应用

- **前端**：http://localhost:3000
- **API**：http://localhost:8000
- **API文档**：http://localhost:8000/docs
- **数据库管理**：http://localhost:8080

---

## 生产环境部署

### 架构概览

```
                    ┌─────────────────────┐
                    │     负载均衡器       │
                    │   (AWS ALB/Nginx)   │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │   Nginx     │  │   Nginx     │  │   Nginx     │
       │  (静态文件)  │  │  (静态文件)  │  │  (静态文件)  │
       └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │  FastAPI    │  │  FastAPI    │  │  FastAPI    │
       │   后端      │  │   后端      │  │   后端      │
       └──────┬──────┘  └──────┬──────┘  └──────┬──────┘
              │                │                │
              └────────────────┼────────────────┘
                               │
              ┌────────────────┼────────────────┐
              │                │                │
       ┌──────▼──────┐  ┌──────▼──────┐  ┌──────▼──────┐
       │ PostgreSQL  │  │    Redis    │  │   MinIO     │
       │   主库      │  │    集群     │  │  对象存储    │
       └─────────────┘  └─────────────┘  └─────────────┘
```

### SSL/TLS 配置

```nginx
# /etc/nginx/sites-available/obe-analysis
server {
    listen 80;
    server_name obe.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name obe.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/obe.yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/obe.yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;

    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # 前端
    location / {
        root /var/www/obe-frontend;
        try_files $uri $uri/ /index.html;
        expires 1d;
        add_header Cache-Control "public, immutable";
    }

    # API
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## 手动安装

### 后端安装

```bash
# 创建系统用户
sudo useradd -m -s /bin/bash obe

# 克隆仓库
sudo -u obe git clone https://github.com/your-org/obe-attainment-analysis.git /opt/obe
cd /opt/obe/backend

# 创建虚拟环境
sudo -u obe python3.11 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境
cp .env.example .env
nano .env

# 运行迁移
alembic upgrade head
```

### Systemd 服务

```ini
# /etc/systemd/system/obe-backend.service
[Unit]
Description=OBE分析后端服务
After=network.target postgresql.service redis.service

[Service]
User=obe
Group=obe
WorkingDirectory=/opt/obe/backend
Environment="PATH=/opt/obe/backend/venv/bin"
ExecStart=/opt/obe/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# 启用并启动服务
sudo systemctl daemon-reload
sudo systemctl enable obe-backend
sudo systemctl start obe-backend
```

---

## 配置说明

### 环境变量

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `DATABASE_URL` | PostgreSQL连接字符串 | 必填 |
| `REDIS_URL` | Redis连接字符串 | `redis://localhost:6379` |
| `SECRET_KEY` | 应用密钥 | 必填 |
| `JWT_SECRET_KEY` | JWT签名密钥 | 必填 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | 令牌过期时间 | 30 |
| `CORS_ORIGINS` | 允许的CORS来源 | `["http://localhost:3000"]` |
| `LOG_LEVEL` | 日志级别 | `INFO` |

### OBE特定配置

| 变量 | 描述 | 默认值 |
|------|------|--------|
| `OBE_DEFAULT_THRESHOLD` | 默认及格阈值 | 60.0 |
| `OBE_EXCELLENT_THRESHOLD` | 优秀级别阈值 | 80.0 |
| `OBE_GOOD_THRESHOLD` | 良好级别阈值 | 70.0 |
| `OBE_SATISFACTORY_THRESHOLD` | 合格级别阈值 | 60.0 |

---

## 数据库设置

### PostgreSQL 配置

```sql
-- 创建数据库和用户
CREATE USER obe_user WITH PASSWORD '安全密码';
CREATE DATABASE obe_db OWNER obe_user;
GRANT ALL PRIVILEGES ON DATABASE obe_db TO obe_user;

-- 启用扩展
\c obe_db
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
```

---

## 安全加固

### 检查清单

- [ ] 修改所有默认密码
- [ ] 生成强SECRET_KEY和JWT_SECRET_KEY
- [ ] 启用HTTPS并配置有效SSL证书
- [ ] 配置防火墙（ufw/iptables）
- [ ] 为SSH设置fail2ban
- [ ] 启用数据库SSL连接
- [ ] 配置速率限制
- [ ] 设置WAF（Web应用防火墙）
- [ ] 定期安全更新

### 防火墙配置

```bash
# 只允许必要端口
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP（重定向到HTTPS）
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

---

## 监控与日志

### Prometheus 指标

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'obe-backend'
    static_configs:
      - targets: ['localhost:8000']
    metrics_path: /metrics
```

---

## 备份与恢复

### 数据库备份

```bash
#!/bin/bash
# /opt/obe/scripts/backup.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR=/var/backups/obe
mkdir -p $BACKUP_DIR

# 数据库备份
pg_dump -h localhost -U obe_user -Fc obe_db > $BACKUP_DIR/db_$DATE.dump

# 压缩并加密
gpg --symmetric --cipher-algo AES256 $BACKUP_DIR/db_$DATE.dump

# 上传到云存储
aws s3 cp $BACKUP_DIR/db_$DATE.dump.gpg s3://your-backup-bucket/obe/

# 清理旧备份（保留30天）
find $BACKUP_DIR -type f -mtime +30 -delete
```

### 恢复流程

```bash
# 从备份恢复
gpg --decrypt backup.dump.gpg > backup.dump
pg_restore -h localhost -U obe_user -d obe_db -c backup.dump
```

---

## 故障排查

### 常见问题

#### 数据库连接失败

```bash
# 检查PostgreSQL状态
sudo systemctl status postgresql

# 测试连接
psql -h localhost -U obe_user -d obe_db

# 查看日志
sudo tail -f /var/log/postgresql/postgresql-15-main.log
```

#### 后端无法启动

```bash
# 检查服务状态
sudo systemctl status obe-backend

# 查看日志
sudo journalctl -u obe-backend -f

# 检查端口占用
sudo netstat -tlpn | grep 8000
```

### 健康检查

```bash
# 后端健康检查
curl http://localhost:8000/health

# 数据库连接检查
curl http://localhost:8000/api/v1/health/db

# Redis连接检查
curl http://localhost:8000/api/v1/health/redis
```

---

## 技术支持

如需部署协助：
- **邮箱**：support@your-org.edu
- **文档**：https://docs.obe-analysis.com
- **问题反馈**：https://github.com/your-org/obe-attainment-analysis/issues
