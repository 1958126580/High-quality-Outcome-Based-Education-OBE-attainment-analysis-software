# OBE Attainment Analysis System - API Documentation

## Overview

This document provides comprehensive documentation for the OBE Attainment Analysis System REST API. The API follows RESTful conventions and uses JSON for request and response payloads.

**Base URL:** `http://localhost:8000/api/v1`

**API Version:** 1.0.0

## Authentication

The API uses JWT (JSON Web Token) based authentication. All endpoints except `/auth/register` and `/auth/login` require authentication.

### Obtaining Tokens

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=user@university.edu&password=your_password
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### Using Tokens

Include the access token in the Authorization header:

```http
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### Refreshing Tokens

```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

---

## Authentication Endpoints

### Register User

Creates a new user account.

```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@university.edu",
  "username": "johndoe",
  "password": "SecurePass123!",
  "full_name": "John Doe",
  "role": "instructor"
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@university.edu",
  "username": "johndoe",
  "full_name": "John Doe",
  "role": "instructor",
  "is_active": true,
  "created_at": "2024-12-23T10:00:00Z"
}
```

### Login

Authenticates user and returns tokens.

```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=user@university.edu&password=SecurePass123!
```

### Get Current User

Returns the authenticated user's profile.

```http
GET /auth/me
Authorization: Bearer <token>
```

### Change Password

```http
POST /auth/change-password
Authorization: Bearer <token>
Content-Type: application/json

{
  "current_password": "OldPassword123!",
  "new_password": "NewSecurePass456!"
}
```

---

## Programs API

### List Programs

```http
GET /academic/programs
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| department_id | integer | Filter by department |
| limit | integer | Number of results (default: 50, max: 200) |
| offset | integer | Pagination offset |

**Response:**
```json
[
  {
    "id": 1,
    "code": "BSCS",
    "name": "Bachelor of Science in Computer Science",
    "department_id": 1,
    "degree_level": "Bachelor",
    "total_credits": 130,
    "duration_years": 4,
    "is_active": true
  }
]
```

### Get Program

```http
GET /academic/programs/{program_id}
Authorization: Bearer <token>
```

### Create Program

```http
POST /academic/programs
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "BSCS",
  "name": "Bachelor of Science in Computer Science",
  "description": "Comprehensive CS program",
  "department_id": 1,
  "degree_level": "Bachelor",
  "total_credits": 130,
  "duration_years": 4
}
```

---

## Courses API

### List Courses

```http
GET /academic/courses
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| program_id | integer | Filter by program |
| semester | integer | Filter by semester offered |

### Get Course

```http
GET /academic/courses/{course_id}
Authorization: Bearer <token>
```

### Create Course

```http
POST /academic/courses
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "CS101",
  "name": "Introduction to Programming",
  "description": "Fundamentals of programming",
  "program_id": 1,
  "credits": 3,
  "lecture_hours": 2,
  "lab_hours": 2,
  "semester_offered": 1
}
```

---

## Learning Outcomes API

### List CLOs for Course

```http
GET /outcomes/courses/{course_id}/clos
Authorization: Bearer <token>
```

**Response:**
```json
[
  {
    "id": 1,
    "code": "CLO1",
    "name": "Programming Fundamentals",
    "description": "Understand basic programming concepts",
    "bloom_level": "understand",
    "attainment_target": 0.70,
    "weight": 1.0
  }
]
```

### Create CLO

```http
POST /outcomes/clos
Authorization: Bearer <token>
Content-Type: application/json

{
  "code": "CLO1",
  "name": "Programming Fundamentals",
  "description": "Understand basic programming concepts",
  "course_id": 1,
  "bloom_level": "understand",
  "attainment_target": 0.70,
  "weight": 1.0
}
```

### List PLOs for Program

```http
GET /outcomes/programs/{program_id}/plos
Authorization: Bearer <token>
```

### Create CLO-PLO Mapping

```http
POST /outcomes/mappings/clo-plo
Authorization: Bearer <token>
Content-Type: application/json

{
  "clo_id": 1,
  "plo_id": 1,
  "contribution_level": 3,
  "weight": 1.0
}
```

---

## Assessments API

### List Assessments for Offering

```http
GET /assessments/offerings/{offering_id}
Authorization: Bearer <token>
```

### Create Assessment

```http
POST /assessments
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Midterm Exam",
  "description": "Midterm examination covering chapters 1-5",
  "offering_id": 1,
  "assessment_type": "exam",
  "max_score": 100,
  "weight": 0.30,
  "due_date": "2024-10-15T10:00:00Z",
  "is_formative": false
}
```

### Submit Scores

```http
POST /assessments/{assessment_id}/scores
Authorization: Bearer <token>
Content-Type: application/json

{
  "scores": [
    {"enrollment_id": 1, "component_id": 1, "score": 85.0},
    {"enrollment_id": 2, "component_id": 1, "score": 72.0},
    {"enrollment_id": 3, "component_id": 1, "score": 91.0}
  ]
}
```

---

## Analysis API

### Get CLO Attainment

```http
GET /analysis/clo/{clo_id}
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| offering_id | integer | Course offering ID (required) |
| method | string | Calculation method: "direct", "threshold", "weighted" |

**Response:**
```json
{
  "clo_id": 1,
  "clo_code": "CLO1",
  "attainment": 0.78,
  "target": 0.70,
  "is_achieved": true,
  "level": "good",
  "sample_size": 45,
  "method": "direct",
  "statistics": {
    "mean": 78.5,
    "std_dev": 12.3,
    "min": 45.0,
    "max": 98.0,
    "median": 80.0
  }
}
```

### Get PLO Attainment

```http
GET /analysis/plo/{plo_id}
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| program_id | integer | Program ID (required) |
| semester_id | integer | Semester ID (required) |
| include_stats | boolean | Include statistical data |

### Get All CLO Attainments for Offering

```http
GET /analysis/offering/{offering_id}/clos
Authorization: Bearer <token>
```

### Get All PLO Attainments for Program

```http
GET /analysis/program/{program_id}/plos
Authorization: Bearer <token>
```

### Get Trend Analysis

```http
GET /analysis/trend/plo/{plo_id}
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| program_id | integer | Program ID (required) |
| start_semester_id | integer | Start semester for trend |
| end_semester_id | integer | End semester for trend |

**Response:**
```json
{
  "plo_id": 1,
  "plo_code": "PLO1",
  "trends": [
    {"semester": "Fall 2022", "attainment": 0.68, "sample_size": 120},
    {"semester": "Spring 2023", "attainment": 0.71, "sample_size": 115},
    {"semester": "Fall 2023", "attainment": 0.74, "sample_size": 125},
    {"semester": "Spring 2024", "attainment": 0.76, "sample_size": 118},
    {"semester": "Fall 2024", "attainment": 0.78, "sample_size": 130}
  ],
  "trend_direction": "improving",
  "growth_rate": 0.036
}
```

### Get AI-Powered Insights

```http
GET /analysis/insights/clo/{clo_id}
Authorization: Bearer <token>
```

**Response:**
```json
{
  "clo_id": 1,
  "insights": [
    {
      "type": "strength",
      "message": "Students demonstrate strong understanding of core concepts",
      "confidence": 0.85
    },
    {
      "type": "concern",
      "message": "Lab component scores are below average",
      "confidence": 0.78
    }
  ],
  "recommendations": [
    {
      "priority": "high",
      "area": "Practical Skills",
      "action": "Increase hands-on lab exercises",
      "expected_impact": "10-15% improvement in lab scores"
    }
  ]
}
```

### Generate Improvement Suggestions

```http
POST /analysis/improvements
Authorization: Bearer <token>
Content-Type: application/json

{
  "target_type": "plo",
  "target_id": 1,
  "current_attainment": 0.65,
  "target_attainment": 0.70
}
```

---

## Students API

### List Students

```http
GET /students
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| program_id | integer | Filter by program |
| status | string | Filter by status ("active", "graduated", etc.) |

### Get Student Attainment

```http
GET /students/{student_id}/attainment
Authorization: Bearer <token>
```

**Response:**
```json
{
  "student_id": 1,
  "student_name": "John Doe",
  "clo_attainments": [
    {"clo_id": 1, "clo_code": "CLO1", "attainment": 0.85},
    {"clo_id": 2, "clo_code": "CLO2", "attainment": 0.72}
  ],
  "plo_attainments": [
    {"plo_id": 1, "plo_code": "PLO1", "attainment": 0.78}
  ],
  "overall_attainment": 0.77,
  "attainment_level": "good"
}
```

### Get At-Risk Students

```http
GET /students/at-risk
Authorization: Bearer <token>
```

**Query Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| program_id | integer | Filter by program |
| threshold | float | Attainment threshold (default: 0.6) |

---

## Reports API

### Generate Report

```http
POST /reports/generate
Authorization: Bearer <token>
Content-Type: application/json

{
  "report_type": "program_attainment",
  "parameters": {
    "program_id": 1,
    "semester_id": 1
  },
  "format": "pdf"
}
```

**Response:**
```json
{
  "task_id": "abc123-def456",
  "status": "processing",
  "estimated_completion": "2024-12-23T10:05:00Z"
}
```

### Get Report Status

```http
GET /reports/tasks/{task_id}
Authorization: Bearer <token>
```

### Download Report

```http
GET /reports/download/{report_id}
Authorization: Bearer <token>
```

---

## Error Responses

All endpoints return standard error responses:

### 400 Bad Request

```json
{
  "detail": "Invalid request parameters",
  "errors": [
    {"field": "email", "message": "Invalid email format"}
  ]
}
```

### 401 Unauthorized

```json
{
  "detail": "Not authenticated"
}
```

### 403 Forbidden

```json
{
  "detail": "Not enough permissions"
}
```

### 404 Not Found

```json
{
  "detail": "Resource not found"
}
```

### 422 Unprocessable Entity

```json
{
  "detail": [
    {
      "loc": ["body", "email"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```

### 500 Internal Server Error

```json
{
  "detail": "Internal server error"
}
```

---

## Rate Limiting

The API implements rate limiting to ensure fair usage:

- **Standard users:** 100 requests per minute
- **Premium users:** 500 requests per minute
- **Analysis endpoints:** 20 requests per minute (computationally intensive)

Rate limit headers are included in responses:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1703325000
```

---

## Webhooks

The system supports webhooks for async notifications:

```http
POST /webhooks
Authorization: Bearer <token>
Content-Type: application/json

{
  "url": "https://your-server.com/webhook",
  "events": ["analysis.completed", "report.ready"],
  "secret": "your-webhook-secret"
}
```

---

## SDK Support

Official SDKs are available for:
- Python: `pip install obe-analysis-sdk`
- JavaScript/TypeScript: `npm install obe-analysis-sdk`

---

## Support

For API support, contact: api-support@university.edu
