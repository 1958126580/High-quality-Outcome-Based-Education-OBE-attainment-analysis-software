# OBE Attainment Analysis System

<p align="center">
  <img src="docs/images/logo.png" alt="OBE Analysis System Logo" width="200"/>
</p>

<p align="center">
  <strong>Enterprise-Grade Outcome-Based Education Analysis Platform</strong>
</p>

<p align="center">
  <a href="https://python.org"><img src="https://img.shields.io/badge/Python-3.11+-blue.svg" alt="Python"></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.104+-green.svg" alt="FastAPI"></a>
  <a href="https://reactjs.org"><img src="https://img.shields.io/badge/React-18+-61DAFB.svg" alt="React"></a>
  <a href="https://typescriptlang.org"><img src="https://img.shields.io/badge/TypeScript-5.0+-3178C6.svg" alt="TypeScript"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License"></a>
  <a href="#"><img src="https://img.shields.io/badge/Coverage-85%25-brightgreen.svg" alt="Coverage"></a>
</p>

<p align="center">
  <a href="#key-features">Features</a> |
  <a href="#quick-start">Quick Start</a> |
  <a href="#documentation">Documentation</a> |
  <a href="#api-reference">API Reference</a> |
  <a href="#contributing">Contributing</a>
</p>

---

## Overview

The **OBE Attainment Analysis System** is a comprehensive, enterprise-grade software platform designed for higher education institutions to implement, track, and analyze Outcome-Based Education (OBE) frameworks. This system provides in-depth analysis of student learning outcomes, integrates with Large Language Models for intelligent insights, and delivers actionable recommendations for continuous curriculum improvement.

### Why OBE Analysis System?

- **Accreditation Compliance**: Designed to meet ABET, Washington Accord, and other international accreditation standards
- **Data-Driven Decisions**: Transform raw assessment data into actionable insights
- **AI-Powered Analysis**: Leverage LLM integration for intelligent recommendations
- **Scalable Architecture**: Handle thousands of students, courses, and assessments
- **Modern Technology Stack**: Built with cutting-edge technologies for performance and maintainability

---

## Educational Framework Support

This system implements comprehensive OBE assessment methodologies based on authoritative educational theories:

| Framework | Description | Implementation |
|-----------|-------------|----------------|
| **Bloom's Taxonomy** | Cognitive domain classification for learning objectives | CLO classification by cognitive level (Remember → Create) |
| **Constructive Alignment** | Alignment of learning outcomes, teaching activities, and assessments | Curriculum mapping and alignment verification |
| **Kirkpatrick's Model** | Four-level training evaluation framework | Multi-level outcome assessment and feedback |
| **ABET Criteria** | Engineering accreditation standards | Graduate attribute mapping and documentation |
| **Washington Accord** | International engineering education agreement | 12 Graduate Attributes (GA) support |

---

## Key Features

### Data Integration & Management

- **Talent Cultivation Programs**: Complete curriculum structure management
- **Course Syllabi**: Detailed course content and learning objectives
- **Examination Outlines**: Assessment design and rubric management
- **Daily Performance Tracking**: Attendance, participation, and formative assessments
- **Comprehensive Assessment**: Quizzes, assignments, projects, labs, and examinations
- **Enterprise Feedback**: Industry evaluations and internship performance

### OBE Calculation Engine

```
CLO Attainment = Σ(Assessment Score × Weight) / Σ(Maximum Score × Weight)

PLO Attainment = Σ(CLO Attainment × CLO-PLO Weight) / Σ(CLO-PLO Weights)

GA Attainment = Σ(PLO Attainment × PLO-GA Weight) / Σ(PLO-GA Weights)
```

**Supported Calculation Methods:**

| Method | Description | Best For |
|--------|-------------|----------|
| `direct` | Simple average of normalized scores | Formative assessment |
| `threshold` | Percentage of students meeting threshold | OBE compliance reporting |
| `weighted_direct` | Weighted average by assessment importance | Summative assessment |
| `weighted_threshold` | Weighted threshold with importance factors | Comprehensive analysis |

### AI-Powered Analysis

- **Qualitative Feedback Analysis**: Natural language processing of student feedback
- **Pattern Recognition**: Automated identification of performance trends
- **Personalized Recommendations**: Individual learning pathway suggestions
- **Teaching Reform Insights**: Data-driven curriculum improvement suggestions
- **Predictive Analytics**: At-risk student identification and intervention recommendations

### Visualization & Reporting

- **Interactive Dashboards**: Real-time KPI visualization
- **Attainment Charts**: Radar plots, bar charts, and trend analysis
- **Cohort Comparison**: Cross-cohort performance benchmarking
- **Export Formats**: PDF, Excel, CSV, and JSON reports
- **Accreditation Reports**: Pre-formatted documentation for accreditation visits

### Continuous Improvement

- **Gap Analysis**: Automatic identification of outcome gaps
- **Action Plan Management**: Track improvement initiatives
- **Historical Trends**: Multi-year performance tracking
- **Benchmarking**: Compare against institutional and national standards

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                     FRONTEND (React + TypeScript + Vite)                 │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────────┐    │
│  │ Dashboard  │  │ Data Entry │  │  Reports   │  │ Analysis View  │    │
│  │   Page     │  │   Forms    │  │  Builder   │  │   Interface    │    │
│  └────────────┘  └────────────┘  └────────────┘  └────────────────┘    │
│                                                                          │
│  State: Zustand + React Query | Styling: Tailwind CSS | Charts: Recharts│
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │ REST API (HTTPS)
                                   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI + Python 3.11+)                    │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │                        API Layer (v1)                           │    │
│  │  /auth  /users  /academic  /outcomes  /assessments  /analysis  │    │
│  └────────────────────────────────────────────────────────────────┘    │
│                                   │                                      │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────────────┐    │
│  │   OBE Engine   │  │  LLM Service   │  │    Task Queue          │    │
│  │  - Calculator  │  │  - OpenAI      │  │    (Celery)            │    │
│  │  - Aggregator  │  │  - Anthropic   │  │  - Background Jobs     │    │
│  │  - Statistics  │  │  - Prompts     │  │  - Scheduled Tasks     │    │
│  └────────────────┘  └────────────────┘  └────────────────────────┘    │
│                                                                          │
│  Security: JWT + RBAC | Validation: Pydantic | ORM: SQLAlchemy 2.0     │
└──────────────────────────────────┬──────────────────────────────────────┘
                                   │
┌──────────────────────────────────┴──────────────────────────────────────┐
│                           DATA LAYER                                     │
│                                                                          │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────────┐     │
│  │   PostgreSQL    │  │      Redis      │  │       MinIO         │     │
│  │  (Primary DB)   │  │  (Cache/Queue)  │  │   (File Storage)    │     │
│  │                 │  │                 │  │                     │     │
│  │  - Users        │  │  - Sessions     │  │  - Reports          │     │
│  │  - Academic     │  │  - Cache        │  │  - Exports          │     │
│  │  - Outcomes     │  │  - Task Queue   │  │  - Uploads          │     │
│  │  - Assessments  │  │                 │  │                     │     │
│  │  - Analysis     │  │                 │  │                     │     │
│  └─────────────────┘  └─────────────────┘  └─────────────────────┘     │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Quick Start

### Prerequisites

| Requirement | Minimum Version | Recommended |
|-------------|-----------------|-------------|
| Python | 3.11+ | 3.12 |
| Node.js | 18+ | 20 LTS |
| PostgreSQL | 15+ | 16 |
| Redis | 7+ | 7.2 |
| Docker | 24+ | Latest |

### Option 1: Docker Compose (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-org/obe-attainment-analysis.git
cd obe-attainment-analysis

# Copy environment configuration
cp .env.example .env

# Edit configuration (set database passwords, API keys, etc.)
nano .env

# Start all services
docker-compose up -d

# Check service status
docker-compose ps

# View logs
docker-compose logs -f backend
```

Access the application:
- **Frontend**: http://localhost:3000
- **API Documentation**: http://localhost:8000/docs
- **Database Admin**: http://localhost:8080

### Option 2: Manual Installation

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials and settings

# Run database migrations
alembic upgrade head

# Seed sample data (optional)
python -m app.scripts.seed_data

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment
cp .env.example .env
# Edit .env with API URL

# Start development server
npm run dev
```

### Default Credentials

| Role | Email | Password |
|------|-------|----------|
| Administrator | admin@university.edu | admin123 |
| Coordinator | coord@university.edu | coord123 |
| Instructor | instructor@university.edu | inst123 |

> **Security Note**: Change default passwords immediately in production!

---

## Project Structure

```
obe-attainment-analysis/
├── backend/                      # FastAPI Backend Application
│   ├── app/
│   │   ├── api/                 # REST API Endpoints
│   │   │   └── v1/              # API Version 1
│   │   │       ├── auth.py      # Authentication endpoints
│   │   │       ├── users.py     # User management
│   │   │       ├── academic.py  # Programs, courses, semesters
│   │   │       ├── outcomes.py  # CLO, PLO, GA management
│   │   │       ├── assessments.py # Assessment & scoring
│   │   │       ├── students.py  # Student data
│   │   │       └── analysis.py  # OBE analysis endpoints
│   │   ├── core/                # Core Configuration
│   │   │   ├── config.py        # Application settings
│   │   │   ├── database.py      # Database connection
│   │   │   └── security.py      # Authentication & authorization
│   │   ├── models/              # SQLAlchemy ORM Models
│   │   │   ├── user.py          # User & roles
│   │   │   ├── academic.py      # Academic structure
│   │   │   ├── outcome.py       # Learning outcomes
│   │   │   ├── assessment.py    # Assessments & scores
│   │   │   └── analysis.py      # Analysis results
│   │   ├── obe_engine/          # OBE Calculation Engine
│   │   │   ├── calculator.py    # Core calculations
│   │   │   ├── aggregator.py    # Multi-level aggregation
│   │   │   └── statistics.py    # Statistical analysis
│   │   └── llm/                 # LLM Integration
│   │       ├── service.py       # LLM service wrapper
│   │       ├── analyzer.py      # AI analysis functions
│   │       └── prompts.py       # Prompt templates
│   ├── tests/                   # Test Suite
│   │   ├── unit/                # Unit tests
│   │   └── api/                 # API integration tests
│   ├── alembic/                 # Database Migrations
│   ├── requirements.txt         # Python dependencies
│   └── Dockerfile              # Backend container
│
├── frontend/                    # React Frontend Application
│   ├── src/
│   │   ├── components/         # Reusable components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API services
│   │   ├── store/              # State management
│   │   └── types/              # TypeScript types
│   ├── package.json            # Node dependencies
│   └── Dockerfile             # Frontend container
│
├── docs/                       # Documentation
│   ├── api/                   # API documentation
│   ├── user-manual/           # User guides
│   ├── deployment/            # Deployment guides
│   └── obe-theory/            # OBE methodology docs
│
├── docker-compose.yml          # Container orchestration
└── README.md                   # This file
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [API Reference](docs/api/README.md) | Complete REST API documentation |
| [User Manual](docs/user-manual/README.md) | End-user guide with screenshots |
| [Deployment Guide](docs/deployment/README.md) | Production deployment instructions |
| [OBE Theory](docs/obe-theory/README.md) | Educational framework background |
| [Developer Guide](docs/developer-guide/README.md) | Development setup and contribution guidelines |
| [Security Guide](docs/security/README.md) | Security best practices and configuration |

---

## API Reference

### Authentication

```bash
# Login and get access token
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@university.edu", "password": "admin123"}'
```

### CLO Analysis Example

```bash
# Calculate CLO attainment for a course offering
curl -X POST http://localhost:8000/api/v1/analysis/clo \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "offering_id": 1,
    "calculation_method": "weighted_direct",
    "threshold": 60.0
  }'
```

### Response Example

```json
{
  "id": 1,
  "analysis_type": "CLO_ATTAINMENT",
  "summary": "CLO attainment analysis completed for 4 outcomes. Overall attainment: 72.5% (Good). 3/4 outcomes meeting target.",
  "overall_attainment": 0.725,
  "attainment_level": "good",
  "student_count": 50,
  "results": [
    {
      "outcome_id": 1,
      "outcome_code": "CLO1",
      "outcome_name": "Apply programming fundamentals",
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
      "recommendation": "Review assessment strategies"
    }
  ]
}
```

For complete API documentation, see [API Reference](docs/api/README.md).

---

## Testing

### Backend Tests

```bash
cd backend

# Run all tests
pytest

# Run with coverage report
pytest --cov=app --cov-report=html

# Run specific test category
pytest tests/unit/
pytest tests/api/
```

### Frontend Tests

```bash
cd frontend

# Run all tests
npm run test

# Run with coverage
npm run test:coverage

# Run in watch mode
npm run test:watch
```

---

## Configuration

### Environment Variables

Key configuration options (see `.env.example` for complete list):

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/obe_db

# Security
SECRET_KEY=your-secret-key-here
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Redis
REDIS_URL=redis://localhost:6379/0

# LLM Configuration (optional)
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...

# OBE Settings
OBE_DEFAULT_THRESHOLD=60.0
OBE_EXCELLENT_THRESHOLD=80.0
OBE_GOOD_THRESHOLD=70.0
OBE_SATISFACTORY_THRESHOLD=60.0
```

---

## Security

### Authentication & Authorization

- **JWT-based Authentication**: Secure token-based authentication
- **Role-Based Access Control (RBAC)**: Five user roles with granular permissions
- **Password Security**: Bcrypt hashing with salt

### User Roles

| Role | Permissions |
|------|-------------|
| **Admin** | Full system access, user management |
| **Coordinator** | Program-level management, reports |
| **Instructor** | Course management, score entry |
| **Student** | View own results only |
| **Viewer** | Read-only access to reports |

### Security Best Practices

1. Always use HTTPS in production
2. Change default passwords immediately
3. Set strong SECRET_KEY values
4. Enable rate limiting
5. Regular security audits

For detailed security configuration, see [Security Guide](docs/security/README.md).

---

## Performance

### Optimization Features

- **Async/Await**: Non-blocking I/O throughout the backend
- **Connection Pooling**: Efficient database connection management
- **Redis Caching**: Response caching for frequently accessed data
- **Lazy Loading**: Frontend components loaded on demand
- **Database Indexing**: Optimized queries for common access patterns

### Benchmarks

| Operation | Average Response Time |
|-----------|----------------------|
| CLO Analysis (50 students) | < 200ms |
| PLO Aggregation (10 courses) | < 500ms |
| Dashboard Load | < 1s |
| Report Generation | < 3s |

---

## Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Development Workflow

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`pytest && npm test`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

### Code Style

- **Python**: Follow PEP 8, use Black formatter, type hints required
- **TypeScript**: ESLint configuration, Prettier formatting
- **Commits**: Conventional Commits specification

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- Educational theory based on research by Benjamin Bloom, John Biggs, and others
- Accreditation framework guidance from ABET and the Washington Accord
- Open-source community for the excellent tools and libraries

---

## Support

- **Documentation**: [Full Documentation](docs/)
- **Issues**: [GitHub Issues](https://github.com/your-org/obe-attainment-analysis/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/obe-attainment-analysis/discussions)
- **Email**: support@your-org.edu

---

<p align="center">
  <strong>Built with care for Higher Education Excellence</strong>
</p>

<p align="center">
  <sub>Copyright 2024 OBE Analysis Team. All rights reserved.</sub>
</p>
