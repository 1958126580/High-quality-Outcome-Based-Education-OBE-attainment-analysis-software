"""Initial database schema for OBE Attainment Analysis System.

This migration creates all the core tables required for the OBE
attainment analysis system, including:
- User authentication and authorization
- Academic structure (departments, programs, courses)
- Learning outcomes (GAs, PLOs, CLOs) with mappings
- Assessments and student scores
- Analysis results and improvement plans

Revision ID: 0001
Revises: None
Create Date: 2024-12-23

Author: OBE Analysis Team
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# Revision identifiers
revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create all database tables."""

    # ==========================================================================
    # ENUM Types
    # ==========================================================================

    # Create UserRole enum
    op.execute("""
        CREATE TYPE userrole AS ENUM (
            'admin', 'coordinator', 'instructor', 'student', 'viewer'
        )
    """)

    # Create BloomLevel enum
    op.execute("""
        CREATE TYPE bloomlevel AS ENUM (
            'remember', 'understand', 'apply', 'analyze', 'evaluate', 'create'
        )
    """)

    # Create AssessmentType enum
    op.execute("""
        CREATE TYPE assessmenttype AS ENUM (
            'exam', 'quiz', 'assignment', 'project', 'lab', 'presentation',
            'participation', 'practical', 'report', 'thesis', 'other'
        )
    """)

    # Create AnalysisType enum
    op.execute("""
        CREATE TYPE analysistype AS ENUM (
            'clo_attainment', 'plo_attainment', 'ga_attainment',
            'trend_analysis', 'comparative_analysis', 'gap_analysis',
            'improvement_planning', 'comprehensive'
        )
    """)

    # Create TaskStatus enum
    op.execute("""
        CREATE TYPE taskstatus AS ENUM (
            'pending', 'processing', 'completed', 'failed', 'cancelled'
        )
    """)

    # ==========================================================================
    # Users Table
    # ==========================================================================

    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('email', sa.String(255), nullable=False,
                  comment='Unique email address for login'),
        sa.Column('username', sa.String(100), nullable=False,
                  comment='Unique username for display'),
        sa.Column('hashed_password', sa.String(255), nullable=False,
                  comment='Bcrypt-hashed password'),
        sa.Column('full_name', sa.String(255), nullable=False,
                  comment="User's full display name"),
        sa.Column('avatar_url', sa.String(500), nullable=True,
                  comment="URL to user's profile picture"),
        sa.Column('bio', sa.Text(), nullable=True,
                  comment='User biography or description'),
        sa.Column('phone', sa.String(20), nullable=True,
                  comment='Contact phone number'),
        sa.Column('role', postgresql.ENUM('admin', 'coordinator', 'instructor',
                  'student', 'viewer', name='userrole', create_type=False),
                  nullable=False, server_default='viewer',
                  comment='User role for authorization'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether the account is active'),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default='false',
                  comment='Whether email has been verified'),
        sa.Column('is_superuser', sa.Boolean(), nullable=False, server_default='false',
                  comment='Whether user has superuser privileges'),
        sa.Column('department_id', sa.Integer(), nullable=True,
                  comment='Associated department ID'),
        sa.Column('last_login', sa.DateTime(timezone=True), nullable=True,
                  comment='Timestamp of last successful login'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Account creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        comment='System users for authentication and authorization'
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_username', 'users', ['username'], unique=True)
    op.create_index('ix_users_role', 'users', ['role'])

    # ==========================================================================
    # Departments Table
    # ==========================================================================

    op.create_table(
        'departments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique department code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='Department full name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='Department description'),
        sa.Column('head_id', sa.Integer(), nullable=True,
                  comment='Department head user ID'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether department is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['head_id'], ['users.id'], ondelete='SET NULL'),
        comment='Academic departments'
    )
    op.create_index('ix_departments_code', 'departments', ['code'], unique=True)

    # ==========================================================================
    # Programs Table
    # ==========================================================================

    op.create_table(
        'programs',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique program code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='Program full name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='Program description'),
        sa.Column('department_id', sa.Integer(), nullable=False,
                  comment='Parent department ID'),
        sa.Column('degree_level', sa.String(50), nullable=False,
                  comment='Degree level (Bachelor, Master, PhD)'),
        sa.Column('total_credits', sa.Integer(), nullable=False,
                  comment='Total required credits'),
        sa.Column('duration_years', sa.Integer(), nullable=False,
                  comment='Program duration in years'),
        sa.Column('coordinator_id', sa.Integer(), nullable=True,
                  comment='Program coordinator user ID'),
        sa.Column('accreditation_status', sa.String(50), nullable=True,
                  comment='Current accreditation status'),
        sa.Column('accreditation_body', sa.String(100), nullable=True,
                  comment='Accreditation body name'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether program is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['department_id'], ['departments.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['coordinator_id'], ['users.id'], ondelete='SET NULL'),
        comment='Academic degree programs'
    )
    op.create_index('ix_programs_code', 'programs', ['code'], unique=True)
    op.create_index('ix_programs_department', 'programs', ['department_id'])

    # ==========================================================================
    # Courses Table
    # ==========================================================================

    op.create_table(
        'courses',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique course code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='Course full name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='Course description'),
        sa.Column('program_id', sa.Integer(), nullable=False,
                  comment='Parent program ID'),
        sa.Column('credits', sa.Integer(), nullable=False,
                  comment='Course credit hours'),
        sa.Column('lecture_hours', sa.Integer(), nullable=True,
                  comment='Weekly lecture hours'),
        sa.Column('lab_hours', sa.Integer(), nullable=True,
                  comment='Weekly lab hours'),
        sa.Column('semester_offered', sa.Integer(), nullable=True,
                  comment='Typical semester offered'),
        sa.Column('prerequisites', postgresql.ARRAY(sa.Integer()), nullable=True,
                  comment='Prerequisite course IDs'),
        sa.Column('syllabus_url', sa.String(500), nullable=True,
                  comment='URL to course syllabus'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether course is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
        comment='Academic courses'
    )
    op.create_index('ix_courses_code', 'courses', ['code'], unique=True)
    op.create_index('ix_courses_program', 'courses', ['program_id'])

    # ==========================================================================
    # Semesters Table
    # ==========================================================================

    op.create_table(
        'semesters',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('name', sa.String(50), nullable=False,
                  comment='Semester name (e.g., Fall 2024)'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Semester code (e.g., F2024)'),
        sa.Column('academic_year', sa.String(20), nullable=False,
                  comment='Academic year (e.g., 2024-2025)'),
        sa.Column('start_date', sa.Date(), nullable=False,
                  comment='Semester start date'),
        sa.Column('end_date', sa.Date(), nullable=False,
                  comment='Semester end date'),
        sa.Column('is_current', sa.Boolean(), nullable=False, server_default='false',
                  comment='Whether this is the current semester'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether semester is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        comment='Academic semesters'
    )
    op.create_index('ix_semesters_code', 'semesters', ['code'], unique=True)

    # ==========================================================================
    # Course Offerings Table
    # ==========================================================================

    op.create_table(
        'course_offerings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('course_id', sa.Integer(), nullable=False,
                  comment='Course ID'),
        sa.Column('semester_id', sa.Integer(), nullable=False,
                  comment='Semester ID'),
        sa.Column('section', sa.String(10), nullable=True,
                  comment='Section number'),
        sa.Column('instructor_id', sa.Integer(), nullable=True,
                  comment='Instructor user ID'),
        sa.Column('max_enrollment', sa.Integer(), nullable=True,
                  comment='Maximum enrollment capacity'),
        sa.Column('schedule', sa.Text(), nullable=True,
                  comment='Class schedule information'),
        sa.Column('room', sa.String(50), nullable=True,
                  comment='Classroom location'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether offering is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['course_id'], ['courses.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['semester_id'], ['semesters.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['instructor_id'], ['users.id'], ondelete='SET NULL'),
        sa.UniqueConstraint('course_id', 'semester_id', 'section',
                           name='uq_offering_course_semester_section'),
        comment='Course offerings per semester'
    )
    op.create_index('ix_offerings_course', 'course_offerings', ['course_id'])
    op.create_index('ix_offerings_semester', 'course_offerings', ['semester_id'])
    op.create_index('ix_offerings_instructor', 'course_offerings', ['instructor_id'])

    # ==========================================================================
    # Graduate Attributes Table
    # ==========================================================================

    op.create_table(
        'graduate_attributes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique GA code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='GA name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='GA description'),
        sa.Column('program_id', sa.Integer(), nullable=False,
                  comment='Associated program ID'),
        sa.Column('category', sa.String(50), nullable=True,
                  comment='GA category'),
        sa.Column('attainment_target', sa.Float(), nullable=False, server_default='0.7',
                  comment='Target attainment level (0-1)'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='GA weight for overall calculation'),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0',
                  comment='Display order'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether GA is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('code', 'program_id', name='uq_ga_code_program'),
        comment='Graduate attributes (top-level outcomes)'
    )
    op.create_index('ix_gas_program', 'graduate_attributes', ['program_id'])

    # ==========================================================================
    # Program Learning Outcomes Table
    # ==========================================================================

    op.create_table(
        'program_learning_outcomes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique PLO code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='PLO name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='PLO description'),
        sa.Column('program_id', sa.Integer(), nullable=False,
                  comment='Associated program ID'),
        sa.Column('bloom_level', postgresql.ENUM('remember', 'understand', 'apply',
                  'analyze', 'evaluate', 'create', name='bloomlevel', create_type=False),
                  nullable=False,
                  comment='Bloom taxonomy level'),
        sa.Column('attainment_target', sa.Float(), nullable=False, server_default='0.7',
                  comment='Target attainment level (0-1)'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='PLO weight'),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0',
                  comment='Display order'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether PLO is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('code', 'program_id', name='uq_plo_code_program'),
        comment='Program learning outcomes'
    )
    op.create_index('ix_plos_program', 'program_learning_outcomes', ['program_id'])

    # ==========================================================================
    # Course Learning Outcomes Table
    # ==========================================================================

    op.create_table(
        'course_learning_outcomes',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('code', sa.String(20), nullable=False,
                  comment='Unique CLO code'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='CLO name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='CLO description'),
        sa.Column('course_id', sa.Integer(), nullable=False,
                  comment='Associated course ID'),
        sa.Column('bloom_level', postgresql.ENUM('remember', 'understand', 'apply',
                  'analyze', 'evaluate', 'create', name='bloomlevel', create_type=False),
                  nullable=False,
                  comment='Bloom taxonomy level'),
        sa.Column('attainment_target', sa.Float(), nullable=False, server_default='0.7',
                  comment='Target attainment level (0-1)'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='CLO weight'),
        sa.Column('order_index', sa.Integer(), nullable=False, server_default='0',
                  comment='Display order'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether CLO is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['course_id'], ['courses.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('code', 'course_id', name='uq_clo_code_course'),
        comment='Course learning outcomes'
    )
    op.create_index('ix_clos_course', 'course_learning_outcomes', ['course_id'])

    # ==========================================================================
    # CLO-PLO Mapping Table
    # ==========================================================================

    op.create_table(
        'clo_plo_mappings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('clo_id', sa.Integer(), nullable=False,
                  comment='Course learning outcome ID'),
        sa.Column('plo_id', sa.Integer(), nullable=False,
                  comment='Program learning outcome ID'),
        sa.Column('contribution_level', sa.Integer(), nullable=False,
                  comment='Contribution level (1-3)'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='Mapping weight'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['clo_id'], ['course_learning_outcomes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['plo_id'], ['program_learning_outcomes.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('clo_id', 'plo_id', name='uq_clo_plo_mapping'),
        comment='CLO to PLO mapping relationships'
    )
    op.create_index('ix_clo_plo_clo', 'clo_plo_mappings', ['clo_id'])
    op.create_index('ix_clo_plo_plo', 'clo_plo_mappings', ['plo_id'])

    # ==========================================================================
    # PLO-GA Mapping Table
    # ==========================================================================

    op.create_table(
        'plo_ga_mappings',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('plo_id', sa.Integer(), nullable=False,
                  comment='Program learning outcome ID'),
        sa.Column('ga_id', sa.Integer(), nullable=False,
                  comment='Graduate attribute ID'),
        sa.Column('contribution_level', sa.Integer(), nullable=False,
                  comment='Contribution level (1-3)'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='Mapping weight'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['plo_id'], ['program_learning_outcomes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['ga_id'], ['graduate_attributes.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('plo_id', 'ga_id', name='uq_plo_ga_mapping'),
        comment='PLO to GA mapping relationships'
    )
    op.create_index('ix_plo_ga_plo', 'plo_ga_mappings', ['plo_id'])
    op.create_index('ix_plo_ga_ga', 'plo_ga_mappings', ['ga_id'])

    # ==========================================================================
    # Students Table
    # ==========================================================================

    op.create_table(
        'students',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('student_id', sa.String(50), nullable=False,
                  comment='Unique student ID number'),
        sa.Column('user_id', sa.Integer(), nullable=True,
                  comment='Associated user account ID'),
        sa.Column('first_name', sa.String(100), nullable=False,
                  comment='Student first name'),
        sa.Column('last_name', sa.String(100), nullable=False,
                  comment='Student last name'),
        sa.Column('email', sa.String(255), nullable=False,
                  comment='Student email address'),
        sa.Column('program_id', sa.Integer(), nullable=True,
                  comment='Enrolled program ID'),
        sa.Column('admission_year', sa.Integer(), nullable=True,
                  comment='Year of admission'),
        sa.Column('current_semester', sa.Integer(), nullable=False, server_default='1',
                  comment='Current semester number'),
        sa.Column('status', sa.String(20), nullable=False, server_default="'active'",
                  comment='Student status'),
        sa.Column('gpa', sa.Float(), nullable=True,
                  comment='Current GPA'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['program_id'], ['programs.id'], ondelete='SET NULL'),
        comment='Student records'
    )
    op.create_index('ix_students_student_id', 'students', ['student_id'], unique=True)
    op.create_index('ix_students_email', 'students', ['email'])
    op.create_index('ix_students_program', 'students', ['program_id'])

    # ==========================================================================
    # Enrollments Table
    # ==========================================================================

    op.create_table(
        'enrollments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('student_id', sa.Integer(), nullable=False,
                  comment='Student ID'),
        sa.Column('offering_id', sa.Integer(), nullable=False,
                  comment='Course offering ID'),
        sa.Column('status', sa.String(20), nullable=False, server_default="'enrolled'",
                  comment='Enrollment status'),
        sa.Column('final_grade', sa.Float(), nullable=True,
                  comment='Final grade (0-100)'),
        sa.Column('final_grade_letter', sa.String(5), nullable=True,
                  comment='Final letter grade'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['offering_id'], ['course_offerings.id'], ondelete='CASCADE'),
        sa.UniqueConstraint('student_id', 'offering_id', name='uq_enrollment'),
        comment='Student course enrollments'
    )
    op.create_index('ix_enrollments_student', 'enrollments', ['student_id'])
    op.create_index('ix_enrollments_offering', 'enrollments', ['offering_id'])

    # ==========================================================================
    # Assessments Table
    # ==========================================================================

    op.create_table(
        'assessments',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('name', sa.String(200), nullable=False,
                  comment='Assessment name'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='Assessment description'),
        sa.Column('offering_id', sa.Integer(), nullable=False,
                  comment='Course offering ID'),
        sa.Column('assessment_type', postgresql.ENUM('exam', 'quiz', 'assignment',
                  'project', 'lab', 'presentation', 'participation', 'practical',
                  'report', 'thesis', 'other', name='assessmenttype', create_type=False),
                  nullable=False,
                  comment='Type of assessment'),
        sa.Column('max_score', sa.Float(), nullable=False,
                  comment='Maximum possible score'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='Assessment weight'),
        sa.Column('due_date', sa.DateTime(timezone=True), nullable=True,
                  comment='Due date'),
        sa.Column('is_formative', sa.Boolean(), nullable=False, server_default='false',
                  comment='Whether assessment is formative'),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true',
                  comment='Whether assessment is active'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['offering_id'], ['course_offerings.id'], ondelete='CASCADE'),
        comment='Course assessments'
    )
    op.create_index('ix_assessments_offering', 'assessments', ['offering_id'])

    # ==========================================================================
    # Assessment Components Table
    # ==========================================================================

    op.create_table(
        'assessment_components',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('assessment_id', sa.Integer(), nullable=False,
                  comment='Parent assessment ID'),
        sa.Column('clo_id', sa.Integer(), nullable=False,
                  comment='Mapped CLO ID'),
        sa.Column('name', sa.String(100), nullable=True,
                  comment='Component name'),
        sa.Column('max_score', sa.Float(), nullable=False,
                  comment='Maximum score for component'),
        sa.Column('weight', sa.Float(), nullable=False, server_default='1.0',
                  comment='Component weight'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['assessment_id'], ['assessments.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['clo_id'], ['course_learning_outcomes.id'], ondelete='CASCADE'),
        comment='Assessment components mapped to CLOs'
    )
    op.create_index('ix_components_assessment', 'assessment_components', ['assessment_id'])
    op.create_index('ix_components_clo', 'assessment_components', ['clo_id'])

    # ==========================================================================
    # Student Scores Table
    # ==========================================================================

    op.create_table(
        'student_scores',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('enrollment_id', sa.Integer(), nullable=False,
                  comment='Enrollment ID'),
        sa.Column('component_id', sa.Integer(), nullable=False,
                  comment='Assessment component ID'),
        sa.Column('score', sa.Float(), nullable=True,
                  comment='Student score'),
        sa.Column('feedback', sa.Text(), nullable=True,
                  comment='Instructor feedback'),
        sa.Column('submitted_at', sa.DateTime(timezone=True), nullable=True,
                  comment='Submission timestamp'),
        sa.Column('graded_at', sa.DateTime(timezone=True), nullable=True,
                  comment='Grading timestamp'),
        sa.Column('graded_by_id', sa.Integer(), nullable=True,
                  comment='Grader user ID'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['enrollment_id'], ['enrollments.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['component_id'], ['assessment_components.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['graded_by_id'], ['users.id'], ondelete='SET NULL'),
        sa.UniqueConstraint('enrollment_id', 'component_id', name='uq_student_score'),
        comment='Individual student scores'
    )
    op.create_index('ix_scores_enrollment', 'student_scores', ['enrollment_id'])
    op.create_index('ix_scores_component', 'student_scores', ['component_id'])

    # ==========================================================================
    # Analysis Tasks Table
    # ==========================================================================

    op.create_table(
        'analysis_tasks',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('task_id', sa.String(100), nullable=False,
                  comment='Unique task identifier'),
        sa.Column('analysis_type', postgresql.ENUM('clo_attainment', 'plo_attainment',
                  'ga_attainment', 'trend_analysis', 'comparative_analysis',
                  'gap_analysis', 'improvement_planning', 'comprehensive',
                  name='analysistype', create_type=False),
                  nullable=False,
                  comment='Type of analysis'),
        sa.Column('status', postgresql.ENUM('pending', 'processing', 'completed',
                  'failed', 'cancelled', name='taskstatus', create_type=False),
                  nullable=False, server_default='pending',
                  comment='Task status'),
        sa.Column('parameters', postgresql.JSONB(), nullable=True,
                  comment='Analysis parameters'),
        sa.Column('result_summary', postgresql.JSONB(), nullable=True,
                  comment='Summary of results'),
        sa.Column('error_message', sa.Text(), nullable=True,
                  comment='Error message if failed'),
        sa.Column('requested_by_id', sa.Integer(), nullable=True,
                  comment='User who requested the analysis'),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True,
                  comment='Processing start time'),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True,
                  comment='Completion time'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['requested_by_id'], ['users.id'], ondelete='SET NULL'),
        comment='Analysis task tracking'
    )
    op.create_index('ix_tasks_task_id', 'analysis_tasks', ['task_id'], unique=True)
    op.create_index('ix_tasks_status', 'analysis_tasks', ['status'])
    op.create_index('ix_tasks_type', 'analysis_tasks', ['analysis_type'])

    # ==========================================================================
    # Attainment Records Table
    # ==========================================================================

    op.create_table(
        'attainment_records',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('record_type', sa.String(20), nullable=False,
                  comment='Record type (clo, plo, ga)'),
        sa.Column('outcome_id', sa.Integer(), nullable=False,
                  comment='Outcome ID'),
        sa.Column('offering_id', sa.Integer(), nullable=True,
                  comment='Course offering ID'),
        sa.Column('semester_id', sa.Integer(), nullable=True,
                  comment='Semester ID'),
        sa.Column('student_id', sa.Integer(), nullable=True,
                  comment='Student ID (null for aggregate)'),
        sa.Column('attainment_value', sa.Float(), nullable=False,
                  comment='Calculated attainment (0-1)'),
        sa.Column('target_value', sa.Float(), nullable=False,
                  comment='Target attainment'),
        sa.Column('is_achieved', sa.Boolean(), nullable=False,
                  comment='Whether target was achieved'),
        sa.Column('sample_size', sa.Integer(), nullable=True,
                  comment='Number of students'),
        sa.Column('calculation_method', sa.String(50), nullable=True,
                  comment='Method used for calculation'),
        sa.Column('metadata', postgresql.JSONB(), nullable=True,
                  comment='Additional metadata'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['offering_id'], ['course_offerings.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['semester_id'], ['semesters.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['student_id'], ['students.id'], ondelete='CASCADE'),
        comment='Attainment calculation records'
    )
    op.create_index('ix_attainment_type', 'attainment_records', ['record_type'])
    op.create_index('ix_attainment_outcome', 'attainment_records', ['outcome_id'])
    op.create_index('ix_attainment_offering', 'attainment_records', ['offering_id'])
    op.create_index('ix_attainment_semester', 'attainment_records', ['semester_id'])

    # ==========================================================================
    # Improvement Plans Table
    # ==========================================================================

    op.create_table(
        'improvement_plans',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False,
                  comment='Primary key identifier'),
        sa.Column('title', sa.String(200), nullable=False,
                  comment='Plan title'),
        sa.Column('description', sa.Text(), nullable=True,
                  comment='Plan description'),
        sa.Column('target_type', sa.String(20), nullable=False,
                  comment='Target type (clo, plo, ga, course, program)'),
        sa.Column('target_id', sa.Integer(), nullable=False,
                  comment='Target entity ID'),
        sa.Column('current_attainment', sa.Float(), nullable=True,
                  comment='Current attainment level'),
        sa.Column('target_attainment', sa.Float(), nullable=True,
                  comment='Target attainment level'),
        sa.Column('actions', postgresql.JSONB(), nullable=True,
                  comment='Improvement actions'),
        sa.Column('recommendations', postgresql.JSONB(), nullable=True,
                  comment='AI-generated recommendations'),
        sa.Column('status', sa.String(20), nullable=False, server_default="'draft'",
                  comment='Plan status'),
        sa.Column('priority', sa.String(20), nullable=True,
                  comment='Priority level'),
        sa.Column('assigned_to_id', sa.Integer(), nullable=True,
                  comment='Assigned user ID'),
        sa.Column('due_date', sa.Date(), nullable=True,
                  comment='Target completion date'),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True,
                  comment='Completion timestamp'),
        sa.Column('created_by_id', sa.Integer(), nullable=True,
                  comment='Creator user ID'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Creation timestamp'),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False,
                  server_default=sa.text('NOW()'),
                  comment='Last update timestamp'),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['assigned_to_id'], ['users.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['created_by_id'], ['users.id'], ondelete='SET NULL'),
        comment='Improvement plans for outcomes'
    )
    op.create_index('ix_plans_target', 'improvement_plans', ['target_type', 'target_id'])
    op.create_index('ix_plans_status', 'improvement_plans', ['status'])
    op.create_index('ix_plans_assigned', 'improvement_plans', ['assigned_to_id'])


def downgrade() -> None:
    """Drop all database tables."""

    # Drop tables in reverse order of creation
    op.drop_table('improvement_plans')
    op.drop_table('attainment_records')
    op.drop_table('analysis_tasks')
    op.drop_table('student_scores')
    op.drop_table('assessment_components')
    op.drop_table('assessments')
    op.drop_table('enrollments')
    op.drop_table('students')
    op.drop_table('plo_ga_mappings')
    op.drop_table('clo_plo_mappings')
    op.drop_table('course_learning_outcomes')
    op.drop_table('program_learning_outcomes')
    op.drop_table('graduate_attributes')
    op.drop_table('course_offerings')
    op.drop_table('semesters')
    op.drop_table('courses')
    op.drop_table('programs')
    op.drop_table('departments')
    op.drop_table('users')

    # Drop ENUM types
    op.execute('DROP TYPE IF EXISTS taskstatus')
    op.execute('DROP TYPE IF EXISTS analysistype')
    op.execute('DROP TYPE IF EXISTS assessmenttype')
    op.execute('DROP TYPE IF EXISTS bloomlevel')
    op.execute('DROP TYPE IF EXISTS userrole')
