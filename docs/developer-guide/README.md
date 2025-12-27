# OBE 成果导向教育分析系统 - 开发指南

## 概述

本指南面向希望参与 OBE 成果导向教育分析系统开发的开发者，提供完整的开发环境搭建、代码规范、架构说明和贡献流程。

---

## 目录

1. [开发环境设置](#开发环境设置)
2. [项目架构](#项目架构)
3. [后端开发](#后端开发)
4. [前端开发](#前端开发)
5. [数据库设计](#数据库设计)
6. [OBE 计算引擎](#obe-计算引擎)
7. [测试指南](#测试指南)
8. [代码规范](#代码规范)
9. [贡献流程](#贡献流程)
10. [发布流程](#发布流程)

---

## 开发环境设置

### 系统要求

| 软件 | 版本 | 说明 |
|------|------|------|
| Python | 3.11+ | 后端运行环境 |
| Node.js | 18+ | 前端构建工具 |
| PostgreSQL | 15+ | 主数据库 |
| Redis | 7+ | 缓存和队列 |
| Git | 2.30+ | 版本控制 |
| Docker | 24+ | 容器化（可选） |

### 方式一：本地开发环境

#### 1. 克隆仓库

```bash
git clone https://github.com/your-org/obe-attainment-analysis.git
cd obe-attainment-analysis
```

#### 2. 后端设置

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 复制环境配置
cp .env.example .env

# 编辑配置（设置数据库连接等）
nano .env

# 运行数据库迁移
alembic upgrade head

# 填充测试数据
python -m app.scripts.seed_data

# 启动开发服务器
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 3. 前端设置

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 复制环境配置
cp .env.example .env

# 启动开发服务器
npm run dev
```

#### 4. 启动辅助服务

```bash
# PostgreSQL（如果未安装）
docker run -d --name postgres \
  -e POSTGRES_USER=obe_user \
  -e POSTGRES_PASSWORD=dev_password \
  -e POSTGRES_DB=obe_db \
  -p 5432:5432 \
  postgres:15

# Redis
docker run -d --name redis \
  -p 6379:6379 \
  redis:7
```

### 方式二：Docker 开发环境

```bash
# 使用 docker-compose 启动所有服务
docker-compose -f docker-compose.dev.yml up -d

# 查看日志
docker-compose -f docker-compose.dev.yml logs -f

# 进入后端容器
docker-compose -f docker-compose.dev.yml exec backend bash

# 运行测试
docker-compose -f docker-compose.dev.yml exec backend pytest
```

### IDE 配置

#### VS Code 推荐扩展

```json
{
  "recommendations": [
    "ms-python.python",
    "ms-python.vscode-pylance",
    "dbaeumer.vscode-eslint",
    "esbenp.prettier-vscode",
    "bradlc.vscode-tailwindcss",
    "ms-azuretools.vscode-docker"
  ]
}
```

#### VS Code 设置

```json
{
  "python.defaultInterpreterPath": "./backend/venv/bin/python",
  "python.formatting.provider": "black",
  "python.linting.enabled": true,
  "python.linting.pylintEnabled": false,
  "python.linting.flake8Enabled": true,
  "editor.formatOnSave": true,
  "[python]": {
    "editor.codeActionsOnSave": {
      "source.organizeImports": true
    }
  }
}
```

---

## 项目架构

### 整体架构

```
obe-attainment-analysis/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/            # REST API 路由
│   │   │   └── v1/         # API v1 版本
│   │   ├── core/           # 核心配置
│   │   ├── models/         # SQLAlchemy 模型
│   │   ├── schemas/        # Pydantic 模式
│   │   ├── services/       # 业务逻辑
│   │   ├── obe_engine/     # OBE 计算引擎
│   │   ├── llm/            # LLM 集成
│   │   └── utils/          # 工具函数
│   ├── tests/              # 测试代码
│   ├── alembic/            # 数据库迁移
│   └── requirements.txt
│
├── frontend/               # React 前端
│   ├── src/
│   │   ├── components/     # React 组件
│   │   ├── pages/          # 页面组件
│   │   ├── hooks/          # 自定义 Hooks
│   │   ├── services/       # API 服务
│   │   ├── store/          # 状态管理
│   │   ├── types/          # TypeScript 类型
│   │   └── utils/          # 工具函数
│   └── package.json
│
├── docs/                   # 文档
├── scripts/                # 脚本工具
├── docker-compose.yml
└── README.md
```

### 后端架构

```
app/
├── main.py                 # 应用入口
├── api/
│   ├── __init__.py
│   ├── deps.py            # 依赖注入
│   └── v1/
│       ├── __init__.py
│       ├── router.py      # 路由注册
│       ├── auth.py        # 认证接口
│       ├── users.py       # 用户接口
│       ├── academic.py    # 学术接口
│       ├── outcomes.py    # 成果接口
│       ├── assessments.py # 评估接口
│       └── analysis.py    # 分析接口
├── core/
│   ├── config.py          # 配置管理
│   ├── database.py        # 数据库连接
│   ├── security.py        # 安全工具
│   └── exceptions.py      # 异常定义
├── models/
│   ├── base.py            # 基础模型
│   ├── user.py            # 用户模型
│   ├── academic.py        # 学术模型
│   ├── outcome.py         # 成果模型
│   └── assessment.py      # 评估模型
├── schemas/
│   ├── user.py            # 用户模式
│   ├── academic.py        # 学术模式
│   └── analysis.py        # 分析模式
├── services/
│   ├── user_service.py
│   ├── academic_service.py
│   └── analysis_service.py
└── obe_engine/
    ├── calculator.py      # 核心计算
    ├── aggregator.py      # 聚合计算
    └── statistics.py      # 统计分析
```

### 前端架构

```
src/
├── App.tsx                # 应用入口
├── main.tsx              # 渲染入口
├── components/
│   ├── common/           # 通用组件
│   │   ├── Button/
│   │   ├── Table/
│   │   ├── Modal/
│   │   └── Chart/
│   ├── layout/           # 布局组件
│   │   ├── Header/
│   │   ├── Sidebar/
│   │   └── Footer/
│   └── features/         # 功能组件
│       ├── Dashboard/
│       ├── Analysis/
│       └── Reports/
├── pages/
│   ├── Dashboard/
│   ├── Courses/
│   ├── Analysis/
│   └── Settings/
├── hooks/
│   ├── useAuth.ts
│   ├── useAnalysis.ts
│   └── usePagination.ts
├── services/
│   ├── api.ts            # API 客户端
│   ├── auth.ts           # 认证服务
│   └── analysis.ts       # 分析服务
├── store/
│   ├── index.ts          # Store 配置
│   ├── authSlice.ts
│   └── analysisSlice.ts
├── types/
│   ├── api.ts
│   ├── user.ts
│   └── analysis.ts
└── utils/
    ├── format.ts
    ├── validation.ts
    └── constants.ts
```

---

## 后端开发

### 技术栈

| 技术 | 用途 |
|------|------|
| FastAPI | Web 框架 |
| SQLAlchemy 2.0 | ORM |
| Pydantic v2 | 数据验证 |
| Alembic | 数据库迁移 |
| Celery | 异步任务 |
| Redis | 缓存 |

### 创建新的 API 端点

#### 1. 定义 Pydantic 模式

```python
# app/schemas/course.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class CourseCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=20)
    name: str = Field(..., min_length=1, max_length=200)
    credits: int = Field(..., ge=1, le=10)
    program_id: int

class CourseResponse(BaseModel):
    id: int
    code: str
    name: str
    credits: int
    created_at: datetime

    class Config:
        from_attributes = True
```

#### 2. 创建 API 路由

```python
# app/api/v1/courses.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.core.database import get_db
from app.schemas.course import CourseCreate, CourseResponse
from app.services.course_service import CourseService

router = APIRouter()

@router.post("/", response_model=CourseResponse, status_code=status.HTTP_201_CREATED)
async def create_course(
    course_data: CourseCreate,
    db: AsyncSession = Depends(get_db)
) -> CourseResponse:
    """创建新课程"""
    service = CourseService(db)
    return await service.create(course_data)

@router.get("/", response_model=List[CourseResponse])
async def list_courses(
    program_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
) -> List[CourseResponse]:
    """获取课程列表"""
    service = CourseService(db)
    return await service.list(program_id=program_id, skip=skip, limit=limit)
```

#### 3. 实现服务层

```python
# app/services/course_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional

from app.models.academic import Course
from app.schemas.course import CourseCreate

class CourseService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: CourseCreate) -> Course:
        course = Course(**data.model_dump())
        self.db.add(course)
        await self.db.commit()
        await self.db.refresh(course)
        return course

    async def list(
        self,
        program_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 20
    ) -> List[Course]:
        query = select(Course)
        if program_id:
            query = query.where(Course.program_id == program_id)
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()
```

#### 4. 注册路由

```python
# app/api/v1/router.py
from fastapi import APIRouter
from app.api.v1 import auth, users, courses, analysis

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(courses.router, prefix="/courses", tags=["课程"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["分析"])
```

### 数据库迁移

```bash
# 创建新迁移
alembic revision --autogenerate -m "add course table"

# 执行迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1

# 查看迁移历史
alembic history
```

---

## 前端开发

### 技术栈

| 技术 | 用途 |
|------|------|
| React 18 | UI 框架 |
| TypeScript 5 | 类型系统 |
| Vite | 构建工具 |
| Tailwind CSS | 样式框架 |
| Zustand | 状态管理 |
| React Query | 数据获取 |
| Recharts | 图表库 |

### 创建新组件

#### 1. 组件结构

```
src/components/features/AttainmentChart/
├── index.ts              # 导出
├── AttainmentChart.tsx   # 主组件
├── AttainmentChart.test.tsx  # 测试
└── types.ts              # 类型定义
```

#### 2. 组件实现

```typescript
// src/components/features/AttainmentChart/AttainmentChart.tsx
import React from 'react';
import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer } from 'recharts';
import { AttainmentData } from './types';

interface AttainmentChartProps {
  data: AttainmentData[];
  targetValue?: number;
  className?: string;
}

export const AttainmentChart: React.FC<AttainmentChartProps> = ({
  data,
  targetValue = 0.6,
  className = ''
}) => {
  const chartData = data.map(item => ({
    subject: item.code,
    attainment: item.value * 100,
    target: targetValue * 100,
    fullMark: 100
  }));

  return (
    <div className={`w-full h-80 ${className}`}>
      <ResponsiveContainer>
        <RadarChart data={chartData}>
          <PolarGrid />
          <PolarAngleAxis dataKey="subject" />
          <Radar
            name="达成度"
            dataKey="attainment"
            stroke="#8884d8"
            fill="#8884d8"
            fillOpacity={0.6}
          />
          <Radar
            name="目标"
            dataKey="target"
            stroke="#82ca9d"
            fill="#82ca9d"
            fillOpacity={0.3}
          />
        </RadarChart>
      </ResponsiveContainer>
    </div>
  );
};
```

#### 3. 类型定义

```typescript
// src/components/features/AttainmentChart/types.ts
export interface AttainmentData {
  id: number;
  code: string;
  name: string;
  value: number;
  target: number;
  level: 'excellent' | 'good' | 'satisfactory' | 'needs_improvement';
}
```

### API 服务

```typescript
// src/services/analysis.ts
import { api } from './api';
import { CLOAnalysisRequest, AnalysisResult } from '../types/analysis';

export const analysisService = {
  calculateCLO: async (request: CLOAnalysisRequest): Promise<AnalysisResult> => {
    const response = await api.post('/analysis/clo', request);
    return response.data;
  },

  calculatePLO: async (programId: number): Promise<AnalysisResult> => {
    const response = await api.post('/analysis/plo', { program_id: programId });
    return response.data;
  },

  getTrend: async (params: TrendRequest): Promise<TrendResult> => {
    const response = await api.post('/analysis/trend', params);
    return response.data;
  }
};
```

### 自定义 Hook

```typescript
// src/hooks/useAnalysis.ts
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { analysisService } from '../services/analysis';
import { CLOAnalysisRequest } from '../types/analysis';

export const useAnalysis = (offeringId: number) => {
  const queryClient = useQueryClient();

  const cloQuery = useQuery({
    queryKey: ['clo-analysis', offeringId],
    queryFn: () => analysisService.getCLOAnalysis(offeringId),
    enabled: !!offeringId
  });

  const calculateMutation = useMutation({
    mutationFn: (request: CLOAnalysisRequest) =>
      analysisService.calculateCLO(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clo-analysis', offeringId] });
    }
  });

  return {
    data: cloQuery.data,
    isLoading: cloQuery.isLoading,
    error: cloQuery.error,
    calculate: calculateMutation.mutate,
    isCalculating: calculateMutation.isPending
  };
};
```

---

## 数据库设计

### ER 图

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Program   │     │   Course    │     │   CLO       │
├─────────────┤     ├─────────────┤     ├─────────────┤
│ id          │     │ id          │     │ id          │
│ code        │────<│ program_id  │────<│ course_id   │
│ name        │     │ code        │     │ code        │
│ degree      │     │ name        │     │ description │
│ duration    │     │ credits     │     │ bloom_level │
└─────────────┘     └─────────────┘     │ target      │
                                        └─────────────┘
       │                   │                   │
       │                   │                   │
       ▼                   ▼                   ▼
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   PLO       │     │  Offering   │     │ CLO_PLO     │
├─────────────┤     ├─────────────┤     ├─────────────┤
│ id          │     │ id          │     │ clo_id      │
│ program_id  │     │ course_id   │     │ plo_id      │
│ code        │     │ semester_id │     │ weight      │
│ name        │     │ instructor  │     └─────────────┘
│ description │     └─────────────┘
└─────────────┘            │
       │                   │
       ▼                   ▼
┌─────────────┐     ┌─────────────┐
│   GA        │     │ Assessment  │
├─────────────┤     ├─────────────┤
│ id          │     │ id          │
│ code        │     │ offering_id │
│ name        │     │ name        │
│ description │     │ type        │
│ standard    │     │ weight      │
└─────────────┘     │ max_score   │
                    └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │   Score     │
                    ├─────────────┤
                    │ id          │
                    │ assessment  │
                    │ student_id  │
                    │ score       │
                    │ feedback    │
                    └─────────────┘
```

### 主要模型

```python
# app/models/academic.py
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.models.base import Base

class Program(Base):
    __tablename__ = "programs"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True)
    name = Column(String(200), nullable=False)
    degree = Column(String(50))
    duration = Column(Integer)
    total_credits = Column(Integer)

    courses = relationship("Course", back_populates="program")
    plos = relationship("PLO", back_populates="program")

class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True)
    name = Column(String(200), nullable=False)
    credits = Column(Integer)
    hours = Column(Integer)
    program_id = Column(Integer, ForeignKey("programs.id"))

    program = relationship("Program", back_populates="courses")
    clos = relationship("CLO", back_populates="course")
    offerings = relationship("Offering", back_populates="course")
```

---

## OBE 计算引擎

### 核心计算器

```python
# app/obe_engine/calculator.py
from dataclasses import dataclass
from enum import Enum
from typing import List, Dict, Optional

class CalculationMethod(Enum):
    DIRECT = "direct"
    THRESHOLD = "threshold"
    WEIGHTED_DIRECT = "weighted_direct"
    WEIGHTED_THRESHOLD = "weighted_threshold"

@dataclass
class CLOData:
    clo_id: int
    code: str
    name: str
    target_attainment: float
    plo_mappings: Dict[int, float]

@dataclass
class AttainmentResult:
    outcome_id: int
    outcome_code: str
    outcome_type: str
    attainment_value: float
    target_value: float
    level: str
    is_target_met: bool
    gap: float
    student_count: int
    passing_count: int
    statistics: Dict

class OBECalculator:
    """OBE 达成度计算引擎"""

    def __init__(
        self,
        method: CalculationMethod = CalculationMethod.WEIGHTED_DIRECT,
        threshold: float = 60.0,
        excellent_threshold: float = 80.0,
        good_threshold: float = 70.0,
        satisfactory_threshold: float = 60.0
    ):
        self.method = method
        self.threshold = threshold
        self.excellent_threshold = excellent_threshold
        self.good_threshold = good_threshold
        self.satisfactory_threshold = satisfactory_threshold

    def calculate_clo_attainment(
        self,
        clo: CLOData,
        assessments: List['AssessmentData']
    ) -> AttainmentResult:
        """计算单个 CLO 的达成度"""
        # 实现计算逻辑
        ...

    def _classify_level(self, value: float) -> str:
        """对达成度进行等级分类"""
        if value >= self.excellent_threshold / 100:
            return "excellent"
        elif value >= self.good_threshold / 100:
            return "good"
        elif value >= self.satisfactory_threshold / 100:
            return "satisfactory"
        else:
            return "needs_improvement"
```

### 聚合器

```python
# app/obe_engine/aggregator.py
from typing import List, Dict
from app.obe_engine.calculator import AttainmentResult

def aggregate_clo_to_plo(
    clo_results: List[AttainmentResult],
    plo_id: int,
    plo_code: str,
    plo_name: str,
    clo_plo_mappings: Dict[int, float],
    target_attainment: float = 0.6
) -> 'AggregatedResult':
    """将 CLO 达成度聚合为 PLO 达成度"""
    weighted_sum = 0.0
    weight_sum = 0.0

    for result in clo_results:
        if result.outcome_id in clo_plo_mappings:
            weight = clo_plo_mappings[result.outcome_id]
            weighted_sum += result.attainment_value * weight
            weight_sum += weight

    plo_attainment = weighted_sum / weight_sum if weight_sum > 0 else 0.0

    return AggregatedResult(
        aggregation_id=plo_id,
        aggregation_name=f"{plo_code}: {plo_name}",
        overall_attainment=plo_attainment,
        target_attainment=target_attainment,
        component_results=clo_results,
        # ...
    )
```

---

## 测试指南

### 后端测试

#### 测试结构

```
tests/
├── conftest.py           # 测试配置
├── unit/                 # 单元测试
│   ├── test_calculator.py
│   └── test_aggregator.py
├── api/                  # API 测试
│   ├── test_auth.py
│   └── test_analysis.py
└── integration/          # 集成测试
    └── test_workflow.py
```

#### 单元测试示例

```python
# tests/unit/test_calculator.py
import pytest
from app.obe_engine.calculator import OBECalculator, CalculationMethod, CLOData

class TestOBECalculator:
    @pytest.fixture
    def calculator(self):
        return OBECalculator(
            method=CalculationMethod.WEIGHTED_DIRECT,
            threshold=60.0
        )

    def test_direct_calculation(self, calculator):
        """测试直接平均法计算"""
        clo = CLOData(
            clo_id=1,
            code="CLO1",
            name="Test CLO",
            target_attainment=0.6,
            plo_mappings={1: 0.8}
        )
        # 准备测试数据
        assessments = [...]

        result = calculator.calculate_clo_attainment(clo, assessments)

        assert 0 <= result.attainment_value <= 1
        assert result.outcome_code == "CLO1"

    def test_threshold_classification(self, calculator):
        """测试达成度等级分类"""
        assert calculator._classify_level(0.85) == "excellent"
        assert calculator._classify_level(0.75) == "good"
        assert calculator._classify_level(0.65) == "satisfactory"
        assert calculator._classify_level(0.55) == "needs_improvement"
```

#### API 测试示例

```python
# tests/api/test_analysis.py
import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
class TestAnalysisAPI:
    async def test_clo_analysis(self, client: AsyncClient, auth_token: str):
        """测试 CLO 分析端点"""
        response = await client.post(
            "/api/v1/analysis/clo",
            json={
                "offering_id": 1,
                "calculation_method": "weighted_direct",
                "threshold": 60.0
            },
            headers={"Authorization": f"Bearer {auth_token}"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "overall_attainment" in data
        assert "results" in data
```

#### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/unit/test_calculator.py

# 运行带覆盖率
pytest --cov=app --cov-report=html

# 运行标记的测试
pytest -m "not slow"
```

### 前端测试

```typescript
// src/components/AttainmentChart.test.tsx
import { render, screen } from '@testing-library/react';
import { AttainmentChart } from './AttainmentChart';

describe('AttainmentChart', () => {
  const mockData = [
    { id: 1, code: 'CLO1', name: 'Test', value: 0.75, target: 0.6, level: 'good' }
  ];

  it('renders chart with data', () => {
    render(<AttainmentChart data={mockData} />);
    expect(screen.getByText('CLO1')).toBeInTheDocument();
  });

  it('applies custom className', () => {
    const { container } = render(
      <AttainmentChart data={mockData} className="custom-class" />
    );
    expect(container.firstChild).toHaveClass('custom-class');
  });
});
```

---

## 代码规范

### Python 代码规范

- 遵循 PEP 8
- 使用 Black 格式化
- 使用 isort 排序导入
- 类型注解必需

```python
# 好的示例
from typing import List, Optional

def calculate_attainment(
    scores: List[float],
    threshold: float = 60.0,
    method: str = "direct"
) -> Optional[float]:
    """
    计算达成度。

    Args:
        scores: 学生成绩列表
        threshold: 达标阈值
        method: 计算方法

    Returns:
        达成度值，如果无有效数据则返回 None
    """
    if not scores:
        return None

    if method == "direct":
        return sum(scores) / len(scores) / 100
    elif method == "threshold":
        passing = sum(1 for s in scores if s >= threshold)
        return passing / len(scores)

    return None
```

### TypeScript 代码规范

- 使用 ESLint + Prettier
- 启用 strict 模式
- 优先使用函数组件和 Hooks

```typescript
// 好的示例
interface AttainmentProps {
  value: number;
  target: number;
  label: string;
}

const AttainmentBadge: React.FC<AttainmentProps> = ({
  value,
  target,
  label
}) => {
  const isMet = value >= target;

  return (
    <div className={`badge ${isMet ? 'badge-success' : 'badge-warning'}`}>
      <span className="label">{label}</span>
      <span className="value">{(value * 100).toFixed(1)}%</span>
    </div>
  );
};
```

### Git 提交规范

遵循 Conventional Commits：

```
<type>(<scope>): <subject>

<body>

<footer>
```

**类型：**

| 类型 | 描述 |
|------|------|
| feat | 新功能 |
| fix | 修复 Bug |
| docs | 文档更新 |
| style | 代码格式 |
| refactor | 重构 |
| test | 测试 |
| chore | 构建/工具 |

**示例：**

```
feat(analysis): add trend analysis endpoint

- Implement trend calculation with linear regression
- Add forecast prediction
- Include confidence intervals

Closes #123
```

---

## 贡献流程

### 1. Fork 仓库

在 GitHub 上 Fork 项目到你的账户。

### 2. 创建分支

```bash
git checkout -b feature/your-feature-name
```

### 3. 开发

- 编写代码
- 添加测试
- 更新文档

### 4. 提交

```bash
git add .
git commit -m "feat(module): add feature description"
```

### 5. 推送

```bash
git push origin feature/your-feature-name
```

### 6. 创建 Pull Request

在 GitHub 上创建 PR，填写：
- 描述变更内容
- 关联相关 Issue
- 请求审核

### 7. 代码审核

- 回应审核意见
- 根据反馈修改
- 等待合并

---

## 发布流程

### 版本号规范

遵循语义化版本：`MAJOR.MINOR.PATCH`

- MAJOR：不兼容的 API 变更
- MINOR：向后兼容的功能新增
- PATCH：向后兼容的问题修复

### 发布步骤

1. 更新版本号
2. 更新 CHANGELOG
3. 创建 Release Tag
4. 构建 Docker 镜像
5. 发布到生产环境

```bash
# 创建发布标签
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0

# 构建镜像
docker build -t obe-analysis:1.2.0 .
docker push registry.example.com/obe-analysis:1.2.0
```

---

## 支持

如有开发相关问题：

- **开发者论坛**：[GitHub Discussions](https://github.com/your-org/obe-attainment-analysis/discussions)
- **Issue 追踪**：[GitHub Issues](https://github.com/your-org/obe-attainment-analysis/issues)
- **邮件列表**：dev@obe-system.edu

---

<p align="center">
  <sub>版权所有 © 2024 OBE分析团队</sub>
</p>
