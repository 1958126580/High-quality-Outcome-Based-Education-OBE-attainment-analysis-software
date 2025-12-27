# OBE 成果导向教育达成度分析系统

<p align="center">
  <img src="docs/images/logo.png" alt="OBE分析系统标志" width="200"/>
</p>

<p align="center">
  <strong>企业级成果导向教育分析平台</strong>
</p>

<p align="center">
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python"></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.104+-green.svg" alt="FastAPI"></a>
  <a href="https://reactjs.org"><img src="https://img.shields.io/badge/React-18+-61DAFB.svg" alt="React"></a>
  <a href="https://typescriptlang.org"><img src="https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg" alt="TypeScript"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/许可证-MIT-yellow.svg" alt="许可证"></a>
  <a href="#"><img src="https://img.shields.io/badge/覆盖率-85%25-brightgreen.svg" alt="覆盖率"></a>
</p>

<p align="center">
  <a href="#核心功能">功能特性</a> |
  <a href="#快速开始">快速开始</a> |
  <a href="#文档说明">文档说明</a> |
  <a href="#api参考">API参考</a> |
  <a href="#贡献指南">贡献指南</a>
</p>

---

## 概述

**OBE成果导向教育达成度分析系统**是一款全面的企业级软件平台，专为高等教育机构设计，用于实施、跟踪和分析成果导向教育（OBE）框架。该系统提供深度学生学习成果分析，集成大语言模型实现智能洞察，并提供可操作的持续课程改进建议。

### 为什么选择OBE分析系统？

- **认证合规性**：满足ABET、华盛顿协议及其他国际认证标准的设计
- **数据驱动决策**：将原始评估数据转化为可执行的洞察
- **AI智能分析**：利用大语言模型集成提供智能建议
- **可扩展架构**：支持处理数千名学生、课程和评估
- **现代技术栈**：采用前沿技术构建，确保性能和可维护性

---

## 教育理论框架支持

本系统基于权威教育理论实现全面的OBE评估方法：

| 框架 | 描述 | 实现方式 |
|------|------|----------|
| **布鲁姆分类法** | 学习目标的认知领域分类 | 按认知层次分类课程学习成果（记忆→创造） |
| **建构性对齐** | 学习成果、教学活动与评估的一致性 | 课程映射与对齐验证 |
| **柯克帕特里克模型** | 四级培训评估框架 | 多层次成果评估与反馈 |
| **ABET标准** | 工程教育认证标准 | 毕业要求属性映射与文档 |
| **华盛顿协议** | 国际工程教育协议 | 支持12项毕业生属性（GA） |

---

## 核心功能

### 数据集成与管理

- **人才培养方案**：完整的课程体系结构管理
- **课程大纲**：详细的课程内容和学习目标
- **考试大纲**：评估设计与评分标准管理
- **日常表现跟踪**：考勤、参与度和形成性评估
- **综合评估**：测验、作业、项目、实验和考试
- **企业反馈**：行业评价和实习表现

### OBE计算引擎

```
课程学习成果达成度 = Σ(评估分数 × 权重) / Σ(满分 × 权重)

毕业要求达成度 = Σ(CLO达成度 × CLO-PLO权重) / Σ(CLO-PLO权重)

毕业生属性达成度 = Σ(PLO达成度 × PLO-GA权重) / Σ(PLO-GA权重)
```

**支持的计算方法：**

| 方法 | 描述 | 适用场景 |
|------|------|----------|
| `direct`（直接法） | 归一化分数的简单平均 | 形成性评估 |
| `threshold`（阈值法） | 达到阈值的学生百分比 | OBE合规报告 |
| `weighted_direct`（加权直接法） | 按评估重要性加权平均 | 终结性评估 |
| `weighted_threshold`（加权阈值法） | 带重要性因子的加权阈值 | 综合分析 |

### AI智能分析

- **定性反馈分析**：学生反馈的自然语言处理
- **模式识别**：自动识别表现趋势
- **个性化建议**：个人学习路径建议
- **教学改革洞察**：数据驱动的课程改进建议
- **预测分析**：学业预警学生识别和干预建议

### 可视化与报告

- **交互式仪表板**：实时KPI可视化
- **达成度图表**：雷达图、柱状图和趋势分析
- **队列比较**：跨届学生表现基准对比
- **导出格式**：PDF、Excel、CSV和JSON报告
- **认证报告**：预格式化的认证访问文档

### 持续改进

- **差距分析**：自动识别成果差距
- **行动计划管理**：跟踪改进举措
- **历史趋势**：多年表现跟踪
- **标杆管理**：与院校和国家标准对比

---

## 系统架构

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    前端 (React + TypeScript + Vite)                       │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────┐    │
│  │   仪表板    │  │  数据录入   │  │   报告     │  │   分析视图     │    │
│  │   页面     │  │   表单     │  │   构建器    │  │    界面       │    │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────┘    │
│                                                                          │
│   状态管理: Zustand + React Query | 样式: Tailwind CSS | 图表: Recharts │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ REST API (HTTPS)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      后端 (FastAPI + Python 3.11+)                       │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │                       API 层 (v1)                               │    │
│  │  /auth  /users  /academic  /outcomes  /assessments  /analysis  │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                   │                                      │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────┐    │
│  │   OBE引擎      │  │   LLM服务      │  │     任务队列           │    │
│  │  - 计算器      │  │  - OpenAI      │  │    (Celery)           │    │
│  │  - 聚合器      │  │  - Anthropic   │  │  - 后台任务            │    │
│  │  - 统计器      │  │  - 提示词      │  │  - 定时任务            │    │
│  └────────────────┘  └────────────────┘  └────────────────────────┘    │
│                                                                          │
│         安全: JWT + RBAC | 验证: Pydantic | ORM: SQLAlchemy 2.0         │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────┐
│                              数据层                                       │
│                                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐     │
│  │   PostgreSQL    │  │      Redis      │  │       MinIO         │     │
│  │   (主数据库)    │  │  (缓存/队列)    │  │    (文件存储)        │     │
│  │                 │  │                 │  │                     │     │
│  │  - 用户         │  │  - 会话         │  │  - 报告             │     │
│  │  - 学术         │  │  - 缓存         │  │  - 导出             │     │
│  │  - 成果         │  │  - 任务队列     │  │  - 上传             │     │
│  │  - 评估         │  │                 │  │                     │     │
│  │  - 分析         │  │                 │  │                     │     │
│  └─────────────────┘  └─────────────────┘  └─────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 快速开始

### 环境要求

| 要求 | 最低版本 | 推荐版本 |
|------|----------|----------|
| Python | 3.11+ | 3.12 |
| Node.js | 18+ | 20 LTS |
| PostgreSQL | 15+ | 16 |
| Redis | 7+ | 7.2 |
| Docker | 24+ | 最新版 |

### 方式一：Docker Compose（推荐）

```bash
# 克隆仓库
git clone https://github.com/your-org/obe-attainment-analysis.git
cd obe-attainment-analysis

# 复制环境配置
cp .env.example .env

# 编辑配置（设置数据库密码、API密钥等）
nano .env

# 启动所有服务
docker-compose up -d

# 检查服务状态
docker-compose ps

# 查看日志
docker-compose logs -f backend
```

访问应用：
- **前端界面**：http://localhost:3000
- **API文档**：http://localhost:8000/docs
- **数据库管理**：http://localhost:8080

### 方式二：手动安装

#### 后端设置

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 配置环境
cp .env.example .env
# 编辑 .env 填写数据库凭据和设置

# 运行数据库迁移
alembic upgrade head

# 填充示例数据（可选）
python -m app.scripts.seed_data

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端设置

```bash
cd frontend

# 安装依赖
npm install

# 配置环境
cp .env.example .env
# 编辑 .env 填写API地址

# 启动开发服务器
npm run dev
```

### 默认账户

| 角色 | 邮箱 | 密码 |
|------|------|------|
| 管理员 | admin@university.edu | admin123 |
| 协调员 | coord@university.edu | coord123 |
| 教师 | instructor@university.edu | inst123 |

> **安全提示**：生产环境请立即修改默认密码！

---

## 项目结构

```
obe-attainment-analysis/
├── backend/                      # FastAPI 后端应用
│   ├── app/
│   │   ├── api/                 # REST API 接口
│   │   │   └── v1/              # API 版本1
│   │   │       ├── auth.py      # 认证接口
│   │   │       ├── users.py     # 用户管理
│   │   │       ├── academic.py  # 专业、课程、学期
│   │   │       ├── outcomes.py  # CLO、PLO、GA管理
│   │   │       ├── assessments.py # 评估与成绩
│   │   │       ├── students.py  # 学生数据
│   │   │       └── analysis.py  # OBE分析接口
│   │   ├── core/                # 核心配置
│   │   │   ├── config.py        # 应用设置
│   │   │   ├── database.py      # 数据库连接
│   │   │   └── security.py      # 认证与授权
│   │   ├── models/              # SQLAlchemy ORM 模型
│   │   │   ├── user.py          # 用户与角色
│   │   │   ├── academic.py      # 学术结构
│   │   │   ├── outcome.py       # 学习成果
│   │   │   ├── assessment.py    # 评估与成绩
│   │   │   └── analysis.py      # 分析结果
│   │   ├── obe_engine/          # OBE 计算引擎
│   │   │   ├── calculator.py    # 核心计算
│   │   │   ├── aggregator.py    # 多级聚合
│   │   │   └── statistics.py    # 统计分析
│   │   └── llm/                 # LLM 集成
│   │       ├── service.py       # LLM 服务封装
│   │       ├── analyzer.py      # AI 分析功能
│   │       └── prompts.py       # 提示词模板
│   ├── tests/                   # 测试套件
│   │   ├── unit/                # 单元测试
│   │   └── api/                 # API 集成测试
│   ├── alembic/                 # 数据库迁移
│   ├── requirements.txt         # Python 依赖
│   └── Dockerfile              # 后端容器
│
├── frontend/                    # React 前端应用
│   ├── src/
│   │   ├── components/         # 可复用组件
│   │   ├── pages/              # 页面组件
│   │   ├── services/           # API 服务
│   │   ├── store/              # 状态管理
│   │   └── types/              # TypeScript 类型
│   ├── package.json            # Node 依赖
│   └── Dockerfile             # 前端容器
│
├── docs/                       # 文档
│   ├── api/                   # API 文档
│   ├── user-manual/           # 用户手册
│   ├── deployment/            # 部署指南
│   └── obe-theory/            # OBE 理论文档
│
├── docker-compose.yml          # 容器编排
└── README.md                   # 本文件
```

---

## 文档说明

| 文档 | 描述 |
|------|------|
| [API参考](docs/api/README.md) | 完整的REST API文档 |
| [用户手册](docs/user-manual/README.md) | 终端用户指南（含截图） |
| [部署指南](docs/deployment/README.md) | 生产环境部署说明 |
| [OBE理论](docs/obe-theory/README.md) | 教育框架背景 |
| [开发指南](docs/developer-guide/README.md) | 开发设置与贡献指南 |
| [安全指南](docs/security/README.md) | 安全最佳实践与配置 |

---

## API参考

### 认证

```bash
# 登录获取访问令牌
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@university.edu", "password": "admin123"}'
```

### CLO分析示例

```bash
# 计算课程开设的CLO达成度
curl -X POST http://localhost:8000/api/v1/analysis/clo \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "offering_id": 1,
    "calculation_method": "weighted_direct",
    "threshold": 60.0
  }'
```

### 响应示例

```json
{
  "id": 1,
  "analysis_type": "CLO_ATTAINMENT",
  "summary": "CLO达成度分析完成，共4个成果。总体达成度：72.5%（良好）。3/4个成果达标。",
  "overall_attainment": 0.725,
  "attainment_level": "good",
  "student_count": 50,
  "results": [
    {
      "outcome_id": 1,
      "outcome_code": "CLO1",
      "outcome_name": "应用编程基础",
      "attainment_value": 0.78,
      "target_value": 0.6,
      "level": "good",
      "is_target_met": true,
      "gap": 0.0
    }
  ],
  "action_items": [
    {
      "priority": 1,
      "outcome_code": "CLO4",
      "gap": "8.5%",
      "recommendation": "审查评估策略"
    }
  ]
}
```

完整API文档请参阅 [API参考](docs/api/README.md)。

---

## 测试

### 后端测试

```bash
cd backend

# 运行所有测试
pytest

# 生成覆盖率报告
pytest --cov=app --cov-report=html

# 运行特定测试类别
pytest tests/unit/
pytest tests/api/
```

### 前端测试

```bash
cd frontend

# 运行所有测试
npm run test

# 生成覆盖率报告
npm run test:coverage

# 监视模式运行
npm run test:watch
```

---

## 配置说明

### 环境变量

主要配置选项（完整列表参见 `.env.example`）：

```bash
# 数据库
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/obe_db

# 安全
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM配置（可选）
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# OBE设置
OBE_DEFAULT_THRESHOLD=60.0
OBE_EXCELLENT_THRESHOLD=80.0
OBE_GOOD_THRESHOLD=70.0
OBE_SATISFACTORY_THRESHOLD=60.0
```

---

## 安全说明

### 认证与授权

- **基于JWT的认证**：安全的令牌认证
- **基于角色的访问控制（RBAC）**：五种用户角色，细粒度权限
- **密码安全**：使用盐的Bcrypt哈希

### 用户角色

| 角色 | 权限 |
|------|------|
| **管理员** | 完全系统访问，用户管理 |
| **协调员** | 专业级管理，报告 |
| **教师** | 课程管理，成绩录入 |
| **学生** | 仅查看自己的结果 |
| **访客** | 只读访问报告 |

### 安全最佳实践

1. 生产环境始终使用HTTPS
2. 立即修改默认密码
3. 设置强SECRET_KEY值
4. 启用速率限制
5. 定期安全审计

详细安全配置请参阅 [安全指南](docs/security/README.md)。

---

## 性能说明

### 优化特性

- **异步/等待**：后端全程非阻塞I/O
- **连接池**：高效的数据库连接管理
- **Redis缓存**：频繁访问数据的响应缓存
- **懒加载**：按需加载前端组件
- **数据库索引**：常见访问模式的优化查询

### 性能基准

| 操作 | 平均响应时间 |
|------|-------------|
| CLO分析（50名学生） | < 200ms |
| PLO聚合（10门课程） | < 500ms |
| 仪表板加载 | < 1s |
| 报告生成 | < 3s |

---

## 贡献指南

我们欢迎贡献！请参阅 [贡献指南](CONTRIBUTING.md) 了解详情。

### 开发流程

1. Fork 仓库
2. 创建功能分支（`git checkout -b feature/amazing-feature`）
3. 进行更改
4. 运行测试（`pytest && npm test`）
5. 提交更改（`git commit -m 'Add amazing feature'`）
6. 推送到分支（`git push origin feature/amazing-feature`）
7. 创建 Pull Request

### 代码规范

- **Python**：遵循PEP 8，使用Black格式化，必须类型提示
- **TypeScript**：ESLint配置，Prettier格式化
- **提交**：遵循约定式提交规范

---

## 许可证

本项目采用MIT许可证 - 详情请参阅 [LICENSE](LICENSE) 文件。

---

## 致谢

- 教育理论基于Benjamin Bloom、John Biggs等人的研究
- 认证框架指导来自ABET和华盛顿协议
- 感谢开源社区提供的优秀工具和库

---

## 支持

- **文档**：[完整文档](docs/)
- **问题**：[GitHub Issues](https://github.com/your-org/obe-attainment-analysis/issues)
- **讨论**：[GitHub Discussions](https://github.com/your-org/obe-attainment-analysis/discussions)
- **邮箱**：support@your-org.edu

---

<p align="center">
  <strong>用心构建，服务高等教育卓越发展</strong>
</p>

<p align="center">
  <sub>版权所有 © 2024 OBE分析团队。保留所有权利。</sub>
</p>
