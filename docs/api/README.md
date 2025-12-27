# OBE 成果导向教育分析系统 - API 参考文档

## 概述

本文档提供 OBE 成果导向教育达成度分析系统的完整 REST API 参考。所有 API 端点遵循 RESTful 设计原则，支持 JSON 格式的请求和响应。

---

## 目录

1. [基础信息](#基础信息)
2. [认证](#认证)
3. [通用响应格式](#通用响应格式)
4. [认证接口](#认证接口)
5. [用户管理](#用户管理)
6. [学术管理](#学术管理)
7. [学习成果](#学习成果)
8. [评估管理](#评估管理)
9. [OBE 分析](#obe-分析)
10. [错误处理](#错误处理)

---

## 基础信息

### 基础 URL

```
生产环境: https://api.obe-system.edu/api/v1
开发环境: http://localhost:8000/api/v1
```

### 请求头

| 头部 | 值 | 必需 | 描述 |
|------|------|------|------|
| `Content-Type` | `application/json` | 是 | 请求体格式 |
| `Authorization` | `Bearer <token>` | 是* | JWT 访问令牌 |
| `Accept-Language` | `zh-CN`, `en-US` | 否 | 响应语言 |

*除公开端点外，所有请求都需要认证

### API 版本控制

API 使用 URL 路径版本控制：
- 当前版本：`v1`
- 版本格式：`/api/v{major}`

---

## 认证

系统使用 JWT (JSON Web Token) 进行身份验证。

### 获取访问令牌

```bash
curl -X POST https://api.obe-system.edu/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@university.edu",
    "password": "your_password"
  }'
```

**响应：**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 使用令牌

在所有需要认证的请求中添加 Authorization 头：

```bash
curl -X GET https://api.obe-system.edu/api/v1/users/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

---

## 通用响应格式

### 成功响应

```json
{
  "status": "success",
  "data": { ... },
  "message": "操作成功"
}
```

### 分页响应

```json
{
  "status": "success",
  "data": [...],
  "pagination": {
    "total": 100,
    "page": 1,
    "per_page": 20,
    "total_pages": 5
  }
}
```

### 错误响应

```json
{
  "status": "error",
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "请求参数验证失败",
    "details": [
      {
        "field": "email",
        "message": "无效的邮箱格式"
      }
    ]
  }
}
```

---

## 认证接口

### POST /auth/login

用户登录获取访问令牌。

**请求体：**

| 字段 | 类型 | 必需 | 描述 |
|------|------|------|------|
| `email` | string | 是 | 用户邮箱 |
| `password` | string | 是 | 用户密码 |

**示例：**

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@university.edu",
    "password": "admin123"
  }'
```

**响应 (200 OK)：**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "admin@university.edu",
    "name": "系统管理员",
    "role": "admin"
  }
}
```

---

### POST /auth/refresh

刷新访问令牌。

**请求体：**

```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**响应 (200 OK)：**

```json
{
  "access_token": "new_access_token...",
  "expires_in": 1800
}
```

---

### POST /auth/logout

用户登出，使当前令牌失效。

**请求头：**

```
Authorization: Bearer <access_token>
```

**响应 (200 OK)：**

```json
{
  "message": "登出成功"
}
```

---

## 用户管理

### GET /users

获取用户列表（需要管理员权限）。

**查询参数：**

| 参数 | 类型 | 默认值 | 描述 |
|------|------|--------|------|
| `page` | integer | 1 | 页码 |
| `per_page` | integer | 20 | 每页数量 |
| `role` | string | - | 按角色筛选 |
| `search` | string | - | 搜索关键词 |

**示例：**

```bash
curl -X GET "http://localhost:8000/api/v1/users?page=1&per_page=10&role=instructor" \
  -H "Authorization: Bearer $TOKEN"
```

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "email": "instructor@university.edu",
      "name": "张教授",
      "role": "instructor",
      "department": "计算机科学系",
      "created_at": "2024-01-15T08:30:00Z"
    }
  ],
  "pagination": {
    "total": 50,
    "page": 1,
    "per_page": 10,
    "total_pages": 5
  }
}
```

---

### GET /users/me

获取当前登录用户信息。

**响应 (200 OK)：**

```json
{
  "id": 1,
  "email": "user@university.edu",
  "name": "用户名称",
  "role": "instructor",
  "department": "计算机科学系",
  "permissions": [
    "course:read",
    "course:write",
    "assessment:read",
    "assessment:write"
  ]
}
```

---

### PUT /users/{user_id}

更新用户信息。

**路径参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `user_id` | integer | 用户ID |

**请求体：**

```json
{
  "name": "新用户名",
  "department": "软件工程系"
}
```

**响应 (200 OK)：**

```json
{
  "id": 1,
  "email": "user@university.edu",
  "name": "新用户名",
  "department": "软件工程系",
  "updated_at": "2024-01-20T10:30:00Z"
}
```

---

## 学术管理

### GET /academic/programs

获取专业列表。

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "code": "CS",
      "name": "计算机科学与技术",
      "degree": "本科",
      "duration": 4,
      "department": "计算机科学系",
      "total_credits": 160
    }
  ]
}
```

---

### POST /academic/programs

创建新专业（需要管理员权限）。

**请求体：**

```json
{
  "code": "SE",
  "name": "软件工程",
  "degree": "本科",
  "duration": 4,
  "department_id": 1,
  "total_credits": 160
}
```

---

### GET /academic/courses

获取课程列表。

**查询参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `program_id` | integer | 按专业筛选 |
| `semester_id` | integer | 按学期筛选 |
| `instructor_id` | integer | 按教师筛选 |

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "code": "CS101",
      "name": "程序设计基础",
      "credits": 4,
      "hours": 64,
      "program": {
        "id": 1,
        "name": "计算机科学与技术"
      },
      "clo_count": 5
    }
  ]
}
```

---

### GET /academic/semesters

获取学期列表。

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "name": "2024年秋季学期",
      "start_date": "2024-09-01",
      "end_date": "2025-01-15",
      "is_current": true
    }
  ]
}
```

---

## 学习成果

### GET /outcomes/clo

获取课程学习成果（CLO）列表。

**查询参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `course_id` | integer | 按课程筛选 |
| `offering_id` | integer | 按课程开设筛选 |

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "code": "CLO1",
      "description": "能够运用编程基础知识解决计算问题",
      "course_id": 1,
      "bloom_level": "apply",
      "target_attainment": 0.6,
      "plo_mappings": [
        {
          "plo_id": 1,
          "weight": 0.8
        }
      ]
    }
  ]
}
```

---

### POST /outcomes/clo

创建新的课程学习成果。

**请求体：**

```json
{
  "code": "CLO5",
  "description": "能够设计并实现软件测试用例",
  "course_id": 1,
  "bloom_level": "create",
  "target_attainment": 0.6,
  "plo_mappings": [
    {
      "plo_id": 2,
      "weight": 0.7
    },
    {
      "plo_id": 3,
      "weight": 0.5
    }
  ]
}
```

---

### GET /outcomes/plo

获取专业学习成果（PLO）列表。

**查询参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `program_id` | integer | 按专业筛选 |

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "code": "PLO1",
      "name": "问题分析",
      "description": "识别、规范并解决复杂工程问题",
      "program_id": 1,
      "target_attainment": 0.6,
      "ga_mappings": [
        {
          "ga_id": 1,
          "weight": 0.9
        }
      ]
    }
  ]
}
```

---

### GET /outcomes/ga

获取毕业要求属性（GA）列表。

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "code": "GA1",
      "name": "工程知识",
      "description": "能够将数学、自然科学、工程基础和专业知识用于解决复杂工程问题",
      "category": "知识与能力",
      "accreditation_standard": "ABET"
    }
  ]
}
```

---

## 评估管理

### GET /assessments

获取评估列表。

**查询参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `offering_id` | integer | 按课程开设筛选 |
| `type` | string | 评估类型（exam, assignment, project, quiz） |

**响应 (200 OK)：**

```json
{
  "data": [
    {
      "id": 1,
      "name": "期中考试",
      "type": "exam",
      "max_score": 100,
      "weight": 0.3,
      "offering_id": 1,
      "clo_mappings": [
        {
          "clo_id": 1,
          "weight": 0.4
        },
        {
          "clo_id": 2,
          "weight": 0.6
        }
      ]
    }
  ]
}
```

---

### POST /assessments

创建新评估。

**请求体：**

```json
{
  "name": "课程项目",
  "type": "project",
  "max_score": 100,
  "weight": 0.2,
  "offering_id": 1,
  "due_date": "2024-12-15",
  "clo_mappings": [
    {
      "clo_id": 3,
      "weight": 0.5
    },
    {
      "clo_id": 4,
      "weight": 0.5
    }
  ]
}
```

---

### POST /assessments/{assessment_id}/scores

批量录入成绩。

**路径参数：**

| 参数 | 类型 | 描述 |
|------|------|------|
| `assessment_id` | integer | 评估ID |

**请求体：**

```json
{
  "scores": [
    {
      "student_id": 1,
      "score": 85,
      "feedback": "优秀的算法设计"
    },
    {
      "student_id": 2,
      "score": 72,
      "feedback": "需要加强代码规范"
    }
  ]
}
```

**响应 (200 OK)：**

```json
{
  "message": "成绩录入成功",
  "processed": 2,
  "failed": 0
}
```

---

### GET /assessments/{assessment_id}/scores

获取评估成绩列表。

**响应 (200 OK)：**

```json
{
  "assessment": {
    "id": 1,
    "name": "期中考试",
    "max_score": 100
  },
  "statistics": {
    "count": 50,
    "mean": 72.5,
    "std": 12.3,
    "min": 45,
    "max": 98,
    "median": 73
  },
  "scores": [
    {
      "student_id": 1,
      "student_name": "张三",
      "score": 85,
      "percentage": 85.0
    }
  ]
}
```

---

## OBE 分析

### POST /analysis/clo

计算课程学习成果（CLO）达成度。

**请求体：**

```json
{
  "offering_id": 1,
  "calculation_method": "weighted_direct",
  "threshold": 60.0,
  "include_statistics": true,
  "generate_insights": false
}
```

**计算方法说明：**

| 方法 | 描述 | 公式 |
|------|------|------|
| `direct` | 直接平均法 | `Σ(分数/满分) / 学生数` |
| `threshold` | 阈值法 | `达标学生数 / 总学生数` |
| `weighted_direct` | 加权直接法 | `Σ(分数×权重) / Σ(满分×权重)` |
| `weighted_threshold` | 加权阈值法 | `Σ(达标×权重) / Σ权重` |

**响应 (200 OK)：**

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
      "gap": 0.0,
      "statistics": {
        "mean": 78.0,
        "std": 12.5,
        "median": 79.0,
        "q1": 68.0,
        "q3": 88.0
      }
    }
  ],
  "action_items": [
    {
      "priority": 1,
      "outcome_code": "CLO4",
      "gap": "8.5%",
      "recommendation": "审查评估策略"
    }
  ],
  "created_at": "2024-01-20T10:30:00Z"
}
```

---

### POST /analysis/plo

计算专业学习成果（PLO）达成度。

**请求体：**

```json
{
  "program_id": 1,
  "semester_id": 5,
  "calculation_method": "weighted_direct",
  "target_attainment": 0.6
}
```

**响应 (200 OK)：**

```json
{
  "id": 1,
  "analysis_type": "PLO_ATTAINMENT",
  "summary": "PLO达成度分析完成，共4个成果。总体达成度：70.2%（良好）。",
  "overall_attainment": 0.702,
  "attainment_level": "good",
  "student_count": 150,
  "results": [
    {
      "outcome_id": 1,
      "outcome_code": "PLO1",
      "outcome_name": "问题分析",
      "attainment_value": 0.72,
      "target_value": 0.6,
      "level": "good",
      "is_target_met": true,
      "contributing_courses": [
        {
          "course_code": "CS101",
          "contribution": 0.35
        }
      ]
    }
  ]
}
```

---

### POST /analysis/ga

计算毕业要求属性（GA）达成度。

**请求体：**

```json
{
  "program_id": 1,
  "cohort_year": 2024,
  "include_all_semesters": true
}
```

---

### POST /analysis/trend

分析历史趋势。

**请求体：**

```json
{
  "scope_type": "course",
  "scope_id": 1,
  "outcome_type": "CLO",
  "outcome_id": 1,
  "periods": 6
}
```

**响应 (200 OK)：**

```json
{
  "scope_type": "course",
  "scope_id": 1,
  "outcome_type": "CLO",
  "outcome_id": 1,
  "trend_data": [
    {
      "period": "2021年秋季",
      "attainment": 0.65,
      "formatted": "65.0%"
    },
    {
      "period": "2022年春季",
      "attainment": 0.68,
      "formatted": "68.0%"
    }
  ],
  "analysis": {
    "direction": "improving",
    "slope": 0.015,
    "r_squared": 0.82,
    "interpretation": "达成度呈现正向趋势，平均每期增长1.5%。"
  },
  "forecast": {
    "next_period": "2024年秋季",
    "predicted_attainment": 0.74,
    "confidence_interval": {
      "lower": 0.69,
      "upper": 0.79
    }
  }
}
```

---

### GET /analysis/statistics/{offering_id}

获取详细统计信息。

**响应 (200 OK)：**

```json
{
  "offering_id": 1,
  "course_name": "程序设计基础",
  "semester": "2024年秋季",
  "score_statistics": {
    "count": 50,
    "mean": 72.5,
    "std": 12.3,
    "min": 45,
    "max": 98,
    "median": 73,
    "q1": 64,
    "q3": 82,
    "iqr": 18
  },
  "score_distribution": {
    "bins": [0, 60, 70, 80, 90, 100],
    "counts": [5, 12, 18, 10, 5]
  },
  "attainment_distribution": {
    "excellent": 0.10,
    "good": 0.36,
    "satisfactory": 0.44,
    "needs_improvement": 0.10
  }
}
```

---

### POST /analysis/export

导出分析结果。

**请求体：**

```json
{
  "analysis_id": 1,
  "format": "pdf",
  "include_charts": true,
  "include_recommendations": true
}
```

**支持的格式：**

| 格式 | 描述 |
|------|------|
| `pdf` | PDF 报告（含图表） |
| `excel` | Excel 工作簿 |
| `csv` | CSV 数据文件 |
| `json` | JSON 格式数据 |

**响应 (200 OK)：**

```json
{
  "status": "success",
  "analysis_id": 1,
  "format": "pdf",
  "download_url": "/api/v1/analysis/download/1.pdf",
  "expires_at": "2024-01-20T11:30:00Z"
}
```

---

## 错误处理

### HTTP 状态码

| 状态码 | 描述 |
|--------|------|
| 200 | 请求成功 |
| 201 | 资源创建成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 权限不足 |
| 404 | 资源不存在 |
| 422 | 请求参数验证失败 |
| 429 | 请求过于频繁 |
| 500 | 服务器内部错误 |

### 错误码

| 错误码 | 描述 |
|--------|------|
| `AUTH_INVALID_CREDENTIALS` | 无效的登录凭据 |
| `AUTH_TOKEN_EXPIRED` | 访问令牌已过期 |
| `AUTH_PERMISSION_DENIED` | 权限不足 |
| `VALIDATION_ERROR` | 请求参数验证失败 |
| `RESOURCE_NOT_FOUND` | 请求的资源不存在 |
| `CALCULATION_ERROR` | OBE 计算错误 |
| `RATE_LIMIT_EXCEEDED` | 请求频率超限 |

### 错误响应示例

```json
{
  "status": "error",
  "error": {
    "code": "AUTH_TOKEN_EXPIRED",
    "message": "访问令牌已过期，请刷新令牌",
    "details": {
      "expired_at": "2024-01-20T10:00:00Z"
    }
  }
}
```

---

## 速率限制

API 实施速率限制以保护系统稳定性：

| 端点类型 | 限制 |
|----------|------|
| 认证接口 | 10 次/分钟 |
| 读取操作 | 100 次/分钟 |
| 写入操作 | 30 次/分钟 |
| 分析计算 | 10 次/分钟 |

超出限制时返回 `429 Too Many Requests`：

```json
{
  "status": "error",
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "message": "请求过于频繁",
    "retry_after": 60
  }
}
```

---

## SDK 和客户端库

### Python SDK

```python
from obe_client import OBEClient

client = OBEClient(
    base_url="https://api.obe-system.edu",
    api_key="your_api_key"
)

# 获取 CLO 分析
result = client.analysis.calculate_clo(
    offering_id=1,
    method="weighted_direct",
    threshold=60.0
)

print(f"总体达成度: {result.overall_attainment:.1%}")
```

### JavaScript/TypeScript SDK

```typescript
import { OBEClient } from '@obe-system/client';

const client = new OBEClient({
  baseUrl: 'https://api.obe-system.edu',
  apiKey: 'your_api_key'
});

// 获取 CLO 分析
const result = await client.analysis.calculateCLO({
  offeringId: 1,
  method: 'weighted_direct',
  threshold: 60.0
});

console.log(`总体达成度: ${(result.overallAttainment * 100).toFixed(1)}%`);
```

---

## 更新日志

### v1.2.0 (2024-01)
- 新增趋势分析接口
- 支持 LLM 智能洞察
- 优化分页性能

### v1.1.0 (2023-09)
- 新增批量成绩录入
- 支持多种导出格式
- 增强错误处理

### v1.0.0 (2023-06)
- 初始版本发布
- 核心 OBE 计算功能
- 基础 CRUD 接口

---

## 支持

如有 API 相关问题，请联系：

- **技术支持**：support@obe-system.edu
- **API 问题**：[GitHub Issues](https://github.com/your-org/obe-attainment-analysis/issues)
- **开发者论坛**：[GitHub Discussions](https://github.com/your-org/obe-attainment-analysis/discussions)
