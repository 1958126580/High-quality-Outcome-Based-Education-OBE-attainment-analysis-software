# OBE Attainment Analysis System

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://reactjs.org)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg)](https://typescriptlang.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A comprehensive **Outcome-Based Education (OBE) Attainment Analysis Software** designed for higher education institutions. This system provides in-depth analysis of student learning outcomes, integrates with Large Language Models for intelligent insights, and delivers actionable recommendations for continuous improvement.

## 🎯 Overview

This software implements the complete OBE assessment cycle based on authoritative educational theories including:

- **Bloom's Taxonomy** for cognitive domain classification
- **Constructive Alignment** (Biggs & Tang) for curriculum design
- **Kirkpatrick's Evaluation Model** for outcome assessment
- **ABET Accreditation Criteria** for engineering education standards
- **Washington Accord** graduate attributes framework

## ✨ Key Features

### 📊 Comprehensive Data Integration
- Talent cultivation programs and curriculum mapping
- Course syllabi and examination outlines
- Daily performance and attendance records
- Assignments, quizzes, and practical reports
- Examination papers with detailed rubrics
- Enterprise/industry evaluations and internship feedback

### 🧮 Advanced Attainment Calculation
- Course Learning Outcome (CLO) attainment analysis
- Program Learning Outcome (PLO) mapping and calculation
- Graduate Attribute (GA) achievement tracking
- Multi-dimensional assessment with weighted contributions
- Statistical analysis with confidence intervals

### 🤖 AI-Powered Analysis
- LLM integration for qualitative feedback analysis
- Automated pattern recognition in student performance
- Personalized learning pathway recommendations
- Teaching reform suggestions based on data trends

### 📈 Visualization & Reporting
- Interactive dashboards with real-time updates
- Attainment charts (radar, bar, trend analysis)
- Cohort comparison and benchmarking
- Exportable reports (PDF, Excel, CSV)

### 🔄 Continuous Improvement
- Gap analysis for curriculum enhancement
- Action plan generation and tracking
- Historical trend analysis
- Predictive analytics for at-risk students

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React + TypeScript)             │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │Dashboard │ │Data Entry│ │ Reports  │ │ Analysis Tasks   │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │ REST API
┌─────────────────────────────────────────────────────────────────┐
│                     Backend (FastAPI + Python)                   │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐   │
│  │   API    │ │   OBE    │ │   LLM    │ │   Task Queue     │   │
│  │ Routes   │ │  Engine  │ │ Service  │ │   (Celery)       │   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────────┐
│                      Data Layer                                  │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │   PostgreSQL     │  │      Redis       │  │   MinIO      │  │
│  │   (Main DB)      │  │   (Cache/Queue)  │  │  (Files)     │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## 📁 Project Structure

```
obe-analysis/
├── backend/                    # FastAPI backend application
│   ├── app/
│   │   ├── api/               # API route handlers
│   │   ├── core/              # Core configurations
│   │   ├── models/            # SQLAlchemy models
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # Business logic services
│   │   ├── obe_engine/        # OBE calculation engine
│   │   └── llm/               # LLM integration
│   ├── tests/                 # Backend tests
│   └── alembic/               # Database migrations
├── frontend/                   # React frontend application
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Page components
│   │   ├── services/          # API services
│   │   ├── store/             # State management
│   │   └── types/             # TypeScript types
│   └── tests/                 # Frontend tests
├── docs/                       # Documentation
│   ├── api/                   # API documentation
│   ├── user-manual/           # User manual
│   └── architecture/          # Architecture docs
└── docker/                     # Docker configurations
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/your-org/obe-analysis.git
cd obe-analysis
```

2. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your configuration
alembic upgrade head
uvicorn app.main:app --reload
```

3. **Frontend Setup**
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

4. **Using Docker (Recommended)**
```bash
docker-compose up -d
```

## 📖 Documentation

- [API Documentation](docs/api/README.md)
- [User Manual](docs/user-manual/README.md)
- [Architecture Guide](docs/architecture/README.md)
- [Developer Guide](docs/developer-guide/README.md)
- [OBE Theory Reference](docs/obe-theory/README.md)

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest --cov=app tests/

# Frontend tests
cd frontend
npm run test
```

## 📊 OBE Methodology

### Attainment Calculation Formula

The system implements the standard OBE attainment calculation:

```
CLO Attainment = Σ(Assessment Score × Weight) / Σ(Maximum Score × Weight)

PLO Attainment = Σ(CLO Attainment × CLO-PLO Mapping Weight) / Σ(Mapping Weights)

GA Attainment = Σ(PLO Attainment × PLO-GA Mapping Weight) / Σ(Mapping Weights)
```

### Assessment Components

| Component | Typical Weight | Description |
|-----------|---------------|-------------|
| Final Exam | 40-50% | Summative assessment |
| Mid-term | 15-20% | Formative assessment |
| Assignments | 15-20% | Continuous assessment |
| Lab/Practical | 10-15% | Hands-on skills |
| Quizzes | 5-10% | Regular evaluation |
| Projects | 10-15% | Applied learning |

## 🔒 Security

- JWT-based authentication with refresh tokens
- Role-based access control (RBAC)
- Data encryption at rest and in transit
- OWASP security best practices
- Regular security audits

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

## 📞 Support

For support and questions, please open an issue on GitHub or contact the development team.

---

**Built with ❤️ for Higher Education Excellence**
