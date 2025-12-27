# OBE 成果导向教育分析系统 - 安全指南

## 概述

本文档提供 OBE 成果导向教育分析系统的安全配置指南、最佳实践和安全策略。系统处理敏感的教育数据，安全性是首要考虑因素。

---

## 目录

1. [安全架构](#安全架构)
2. [认证与授权](#认证与授权)
3. [数据保护](#数据保护)
4. [网络安全](#网络安全)
5. [应用安全](#应用安全)
6. [审计与监控](#审计与监控)
7. [安全配置清单](#安全配置清单)
8. [安全响应流程](#安全响应流程)
9. [合规性](#合规性)

---

## 安全架构

### 多层安全防护

```
┌─────────────────────────────────────────────────────────────┐
│                       网络边界层                             │
│                   WAF / DDoS 防护 / SSL                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┼─────────────────────────────────┐
│                       应用层                                 │
│              认证 / 授权 / 输入验证 / 输出编码                │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────┼─────────────────────────────────┐
│                       数据层                                 │
│              加密存储 / 访问控制 / 备份加密                   │
└─────────────────────────────────────────────────────────────┘
```

### 安全组件

| 组件 | 功能 | 技术 |
|------|------|------|
| 认证服务 | 用户身份验证 | JWT + OAuth2 |
| 授权服务 | 访问控制 | RBAC |
| 加密服务 | 数据加密 | AES-256 |
| 审计服务 | 操作日志 | 结构化日志 |
| 监控服务 | 安全监控 | Prometheus |

---

## 认证与授权

### JWT 认证

#### 配置

```python
# app/core/config.py
from pydantic_settings import BaseSettings

class SecuritySettings(BaseSettings):
    # JWT 配置
    SECRET_KEY: str  # 至少 32 字符的随机字符串
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # 密码策略
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_REQUIRE_UPPERCASE: bool = True
    PASSWORD_REQUIRE_LOWERCASE: bool = True
    PASSWORD_REQUIRE_DIGIT: bool = True
    PASSWORD_REQUIRE_SPECIAL: bool = True
```

#### 令牌生成

```python
# app/core/security.py
from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_access_token(data: dict, expires_delta: timedelta = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=30))
    to_encode.update({"exp": expire, "type": "access"})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
```

#### 密码策略

```python
import re

def validate_password(password: str) -> tuple[bool, list[str]]:
    """验证密码强度"""
    errors = []

    if len(password) < 8:
        errors.append("密码长度至少为8位")

    if not re.search(r"[A-Z]", password):
        errors.append("密码需包含大写字母")

    if not re.search(r"[a-z]", password):
        errors.append("密码需包含小写字母")

    if not re.search(r"\d", password):
        errors.append("密码需包含数字")

    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        errors.append("密码需包含特殊字符")

    return len(errors) == 0, errors
```

### RBAC 授权

#### 角色定义

| 角色 | 代码 | 权限级别 |
|------|------|----------|
| 管理员 | admin | 完全访问 |
| 协调员 | coordinator | 专业级管理 |
| 教师 | instructor | 课程级访问 |
| 学生 | student | 只读个人数据 |
| 访客 | viewer | 只读报告 |

#### 权限矩阵

```python
# app/core/permissions.py
from enum import Enum
from typing import Set

class Permission(str, Enum):
    # 用户管理
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"

    # 课程管理
    COURSE_READ = "course:read"
    COURSE_CREATE = "course:create"
    COURSE_UPDATE = "course:update"
    COURSE_DELETE = "course:delete"

    # 成绩管理
    SCORE_READ = "score:read"
    SCORE_CREATE = "score:create"
    SCORE_UPDATE = "score:update"

    # 分析
    ANALYSIS_READ = "analysis:read"
    ANALYSIS_EXECUTE = "analysis:execute"

ROLE_PERMISSIONS: dict[str, Set[Permission]] = {
    "admin": set(Permission),  # 所有权限
    "coordinator": {
        Permission.USER_READ,
        Permission.COURSE_READ, Permission.COURSE_CREATE, Permission.COURSE_UPDATE,
        Permission.SCORE_READ,
        Permission.ANALYSIS_READ, Permission.ANALYSIS_EXECUTE,
    },
    "instructor": {
        Permission.COURSE_READ,
        Permission.SCORE_READ, Permission.SCORE_CREATE, Permission.SCORE_UPDATE,
        Permission.ANALYSIS_READ,
    },
    "student": {
        Permission.SCORE_READ,  # 仅个人
        Permission.ANALYSIS_READ,  # 仅个人
    },
    "viewer": {
        Permission.ANALYSIS_READ,
    }
}
```

#### 权限检查

```python
# app/api/deps.py
from fastapi import Depends, HTTPException, status
from app.core.permissions import Permission, ROLE_PERMISSIONS

def require_permission(permission: Permission):
    """权限检查装饰器"""
    async def permission_checker(
        current_user: User = Depends(get_current_user)
    ):
        user_permissions = ROLE_PERMISSIONS.get(current_user.role, set())
        if permission not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
        return current_user
    return permission_checker

# 使用示例
@router.post("/courses")
async def create_course(
    course: CourseCreate,
    current_user: User = Depends(require_permission(Permission.COURSE_CREATE))
):
    ...
```

### 会话管理

```python
# 会话配置
SESSION_CONFIG = {
    "max_sessions_per_user": 5,  # 每用户最大会话数
    "idle_timeout_minutes": 30,  # 空闲超时
    "absolute_timeout_hours": 8,  # 绝对超时
    "secure_cookie": True,  # 仅 HTTPS
    "httponly_cookie": True,  # 防止 XSS
    "samesite_cookie": "Lax",  # CSRF 防护
}
```

---

## 数据保护

### 敏感数据分类

| 类别 | 数据类型 | 保护措施 |
|------|----------|----------|
| 高度敏感 | 密码、密钥 | 加密存储，禁止日志 |
| 敏感 | 学生成绩、身份证号 | 加密存储，访问控制 |
| 内部 | 课程数据、分析结果 | 访问控制，审计 |
| 公开 | 课程目录、公告 | 无特殊保护 |

### 数据加密

#### 静态数据加密

```python
# 数据库连接使用 SSL
DATABASE_URL = "postgresql+asyncpg://user:pass@host:5432/db?ssl=require"

# 敏感字段加密
from cryptography.fernet import Fernet

class EncryptedField:
    def __init__(self, key: bytes):
        self.cipher = Fernet(key)

    def encrypt(self, value: str) -> str:
        return self.cipher.encrypt(value.encode()).decode()

    def decrypt(self, value: str) -> str:
        return self.cipher.decrypt(value.encode()).decode()
```

#### 传输加密

```nginx
# Nginx SSL 配置
server {
    listen 443 ssl http2;

    ssl_certificate /etc/ssl/certs/obe.crt;
    ssl_certificate_key /etc/ssl/private/obe.key;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256;
    ssl_prefer_server_ciphers on;
    ssl_session_timeout 1d;
    ssl_session_cache shared:SSL:50m;

    # HSTS
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
}
```

### 数据脱敏

```python
def mask_student_id(student_id: str) -> str:
    """脱敏学号"""
    if len(student_id) <= 4:
        return "****"
    return student_id[:2] + "****" + student_id[-2:]

def mask_email(email: str) -> str:
    """脱敏邮箱"""
    parts = email.split("@")
    if len(parts) != 2:
        return "****@****"
    name = parts[0]
    domain = parts[1]
    if len(name) <= 2:
        masked_name = "**"
    else:
        masked_name = name[0] + "***" + name[-1]
    return f"{masked_name}@{domain}"
```

### 备份加密

```bash
#!/bin/bash
# 加密备份脚本

# 生成备份
pg_dump -Fc obe_db > backup.dump

# 加密备份
gpg --symmetric --cipher-algo AES256 \
    --passphrase-file /etc/obe/backup.key \
    --output backup.dump.gpg \
    backup.dump

# 删除未加密文件
rm backup.dump

# 上传到安全存储
aws s3 cp backup.dump.gpg s3://secure-backup-bucket/
```

---

## 网络安全

### 防火墙配置

```bash
#!/bin/bash
# UFW 防火墙配置

# 默认策略
ufw default deny incoming
ufw default allow outgoing

# 允许 SSH（限制 IP）
ufw allow from 192.168.1.0/24 to any port 22

# 允许 HTTPS
ufw allow 443/tcp

# 允许 HTTP（重定向用）
ufw allow 80/tcp

# 启用防火墙
ufw enable
```

### 速率限制

```python
# app/core/ratelimit.py
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# 应用配置
app.state.limiter = limiter

# 使用装饰器
@router.post("/auth/login")
@limiter.limit("5/minute")  # 每分钟最多 5 次
async def login(request: Request, credentials: LoginCredentials):
    ...

@router.post("/analysis/clo")
@limiter.limit("10/minute")  # 每分钟最多 10 次
async def analyze_clo(request: Request, data: CLOAnalysisRequest):
    ...
```

### IP 黑名单

```python
# app/middleware/security.py
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware

BLOCKED_IPS = set()  # 从数据库或 Redis 加载

class IPBlockMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host
        if client_ip in BLOCKED_IPS:
            raise HTTPException(status_code=403, detail="Access denied")
        return await call_next(request)
```

### DDoS 防护

```nginx
# Nginx 配置

# 限制请求速率
limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;

server {
    # API 速率限制
    location /api/ {
        limit_req zone=api burst=20 nodelay;
        proxy_pass http://backend;
    }

    # 登录接口更严格限制
    location /api/v1/auth/login {
        limit_req zone=login burst=5 nodelay;
        proxy_pass http://backend;
    }

    # 限制连接数
    limit_conn_zone $binary_remote_addr zone=addr:10m;
    limit_conn addr 10;
}
```

---

## 应用安全

### 输入验证

```python
# app/schemas/validation.py
from pydantic import BaseModel, Field, field_validator
import re

class UserCreate(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)

    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, v):
            raise ValueError('无效的邮箱格式')
        return v.lower()

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        # 防止 XSS
        if '<' in v or '>' in v:
            raise ValueError('名称包含非法字符')
        return v.strip()
```

### SQL 注入防护

```python
# 使用 SQLAlchemy ORM（自动参数化）
from sqlalchemy import select

# 安全：使用参数化查询
async def get_user_by_email(db: AsyncSession, email: str):
    query = select(User).where(User.email == email)  # 自动参数化
    result = await db.execute(query)
    return result.scalar_one_or_none()

# 危险：永远不要这样做
# query = f"SELECT * FROM users WHERE email = '{email}'"  # SQL 注入风险
```

### XSS 防护

```python
# 输出编码
import html

def sanitize_output(text: str) -> str:
    """HTML 转义输出"""
    return html.escape(text)

# 前端响应头
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data:; "
        "font-src 'self'"
    )
    return response
```

### CSRF 防护

```python
# 使用 CSRF 令牌
from fastapi_csrf_protect import CsrfProtect

csrf = CsrfProtect()

@app.post("/api/v1/data")
async def create_data(
    request: Request,
    csrf_protect: CsrfProtect = Depends()
):
    await csrf_protect.validate_csrf(request)
    ...
```

### 文件上传安全

```python
# app/utils/upload.py
import magic
from pathlib import Path

ALLOWED_EXTENSIONS = {'.xlsx', '.csv', '.pdf'}
ALLOWED_MIMETYPES = {
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/csv',
    'application/pdf'
}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

async def validate_upload(file: UploadFile) -> bool:
    """验证上传文件"""
    # 检查扩展名
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"不允许的文件类型: {ext}")

    # 检查文件大小
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise ValueError("文件大小超过限制")

    # 检查 MIME 类型
    mime_type = magic.from_buffer(content, mime=True)
    if mime_type not in ALLOWED_MIMETYPES:
        raise ValueError(f"不允许的文件类型: {mime_type}")

    # 重置文件指针
    await file.seek(0)
    return True
```

---

## 审计与监控

### 审计日志

```python
# app/core/audit.py
import logging
from datetime import datetime
from typing import Any, Dict

audit_logger = logging.getLogger("audit")

def log_action(
    user_id: int,
    action: str,
    resource: str,
    resource_id: Any,
    details: Dict = None,
    ip_address: str = None
):
    """记录审计日志"""
    audit_logger.info(
        "AUDIT",
        extra={
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "action": action,
            "resource": resource,
            "resource_id": resource_id,
            "details": details or {},
            "ip_address": ip_address,
        }
    )

# 使用示例
log_action(
    user_id=1,
    action="UPDATE",
    resource="score",
    resource_id=123,
    details={"old_value": 75, "new_value": 80},
    ip_address="192.168.1.100"
)
```

### 安全事件监控

```yaml
# prometheus/alerts.yml
groups:
  - name: security
    rules:
      - alert: HighLoginFailureRate
        expr: rate(login_failures_total[5m]) > 10
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "登录失败率过高"
          description: "过去5分钟登录失败率超过阈值"

      - alert: UnauthorizedAccessAttempt
        expr: rate(unauthorized_access_total[5m]) > 5
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "检测到未授权访问尝试"

      - alert: SuspiciousAPIUsage
        expr: rate(api_requests_total[1m]) > 100
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "检测到异常API使用模式"
```

### 日志配置

```python
# app/core/logging.py
import logging.config

LOGGING_CONFIG = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "standard": {
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        },
        "json": {
            "class": "pythonjsonlogger.jsonlogger.JsonFormatter",
            "format": "%(asctime)s %(levelname)s %(name)s %(message)s"
        }
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "standard",
            "level": "INFO"
        },
        "file": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "/var/log/obe/app.log",
            "maxBytes": 10485760,  # 10MB
            "backupCount": 10,
            "formatter": "json"
        },
        "security": {
            "class": "logging.handlers.RotatingFileHandler",
            "filename": "/var/log/obe/security.log",
            "maxBytes": 10485760,
            "backupCount": 30,
            "formatter": "json"
        }
    },
    "loggers": {
        "app": {
            "handlers": ["console", "file"],
            "level": "INFO"
        },
        "audit": {
            "handlers": ["security"],
            "level": "INFO"
        },
        "security": {
            "handlers": ["security"],
            "level": "WARNING"
        }
    }
}

logging.config.dictConfig(LOGGING_CONFIG)
```

---

## 安全配置清单

### 部署前检查

- [ ] **密钥管理**
  - [ ] SECRET_KEY 已更改为强随机值（32+字符）
  - [ ] JWT_SECRET_KEY 已设置
  - [ ] 数据库密码已更改
  - [ ] 所有默认密码已更改

- [ ] **网络安全**
  - [ ] 启用 HTTPS
  - [ ] 配置 SSL 证书
  - [ ] 启用 HSTS
  - [ ] 配置防火墙规则
  - [ ] 配置速率限制

- [ ] **应用安全**
  - [ ] 启用 CORS 限制
  - [ ] 启用 CSRF 保护
  - [ ] 配置安全响应头
  - [ ] 禁用调试模式

- [ ] **数据安全**
  - [ ] 启用数据库 SSL
  - [ ] 配置数据库访问控制
  - [ ] 设置自动备份
  - [ ] 备份加密

- [ ] **监控审计**
  - [ ] 配置审计日志
  - [ ] 设置安全告警
  - [ ] 配置日志轮转

### 环境变量示例

```bash
# .env.production

# 安全密钥（使用 openssl rand -hex 32 生成）
SECRET_KEY=your_32_character_random_string_here
JWT_SECRET_KEY=another_32_character_random_string

# 数据库（使用强密码）
DATABASE_URL=postgresql+asyncpg://obe_user:strong_password@db:5432/obe_db?ssl=require

# Redis
REDIS_URL=redis://:redis_password@redis:6379/0

# 安全配置
DEBUG=false
CORS_ORIGINS=["https://obe.yourdomain.edu"]
ALLOWED_HOSTS=["obe.yourdomain.edu"]

# 令牌配置
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# 日志级别
LOG_LEVEL=WARNING
```

---

## 安全响应流程

### 安全事件分级

| 级别 | 描述 | 响应时间 | 示例 |
|------|------|----------|------|
| P1 - 严重 | 数据泄露/系统入侵 | 1小时内 | 数据库被访问 |
| P2 - 高 | 认证绕过/提权 | 4小时内 | 权限绕过 |
| P3 - 中 | 异常访问/攻击尝试 | 24小时内 | 暴力破解 |
| P4 - 低 | 配置问题/信息泄露 | 72小时内 | 版本信息暴露 |

### 响应步骤

1. **检测与报告**
   - 监控系统告警
   - 用户报告
   - 安全扫描发现

2. **初步评估**
   - 确认事件真实性
   - 评估影响范围
   - 确定事件级别

3. **遏制措施**
   - 隔离受影响系统
   - 阻断攻击来源
   - 保护证据

4. **根因分析**
   - 分析日志
   - 确定攻击路径
   - 识别漏洞

5. **修复与恢复**
   - 修补漏洞
   - 恢复服务
   - 验证修复

6. **事后总结**
   - 编写事件报告
   - 更新安全策略
   - 分享经验教训

### 联系方式

- **安全团队邮箱**：security@obe-system.edu
- **紧急电话**：+86-xxx-xxxx-xxxx
- **安全漏洞报告**：[responsible-disclosure@obe-system.edu](mailto:responsible-disclosure@obe-system.edu)

---

## 合规性

### 数据保护法规

| 法规 | 适用范围 | 关键要求 |
|------|----------|----------|
| 《个人信息保护法》 | 中国 | 个人信息处理规范 |
| 《网络安全法》 | 中国 | 网络安全等级保护 |
| GDPR | 欧盟 | 数据主体权利 |
| FERPA | 美国 | 教育记录保护 |

### 等级保护要求

根据《网络安全等级保护基本要求》，教育系统通常需要达到二级或三级保护：

- **身份鉴别**：多因素认证
- **访问控制**：最小权限原则
- **安全审计**：完整审计记录
- **数据完整性**：校验机制
- **数据保密性**：加密存储/传输

### 合规检查清单

- [ ] 个人信息收集前获得用户同意
- [ ] 提供个人信息查询和删除功能
- [ ] 敏感数据加密存储
- [ ] 访问日志保留至少 6 个月
- [ ] 定期进行安全评估
- [ ] 制定数据泄露应急预案

---

## 安全更新

### 依赖更新

```bash
# 检查 Python 依赖安全漏洞
pip-audit

# 检查 npm 依赖安全漏洞
npm audit

# 自动修复
npm audit fix
```

### 安全公告

关注以下安全公告：

- [Python Security](https://python.org/news/security/)
- [FastAPI Security](https://fastapi.tiangolo.com/security/)
- [PostgreSQL Security](https://www.postgresql.org/support/security/)
- [Node.js Security](https://nodejs.org/en/security/)

---

## 附录

### 安全工具推荐

| 工具 | 用途 |
|------|------|
| OWASP ZAP | Web 应用安全扫描 |
| Bandit | Python 代码安全分析 |
| SQLMap | SQL 注入测试 |
| Nmap | 网络扫描 |
| Trivy | 容器安全扫描 |

### 参考资源

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE Top 25](https://cwe.mitre.org/top25/)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)

---

<p align="center">
  <sub>版权所有 © 2024 OBE分析团队</sub>
</p>
