"""Seed initial development data.

This migration inserts sample data for development and testing purposes:
- Default admin user
- Sample departments and programs
- Example courses with CLOs
- PLO and GA configurations
- Sample semester

Revision ID: 0002
Revises: 0001
Create Date: 2024-12-23

Author: OBE Analysis Team
"""
from typing import Sequence, Union
from datetime import date

from alembic import op
import sqlalchemy as sa

# Revision identifiers
revision: str = '0002'
down_revision: Union[str, None] = '0001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Insert seed data for development."""

    # ==========================================================================
    # Insert Default Admin User
    # ==========================================================================
    # Password: admin123 (bcrypt hash)
    op.execute("""
        INSERT INTO users (email, username, hashed_password, full_name, role, is_active, is_verified, is_superuser)
        VALUES (
            'admin@university.edu',
            'admin',
            '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4aVQWMt7wYmjNy7.',
            'System Administrator',
            'admin',
            true,
            true,
            true
        )
    """)

    # Insert sample instructor
    op.execute("""
        INSERT INTO users (email, username, hashed_password, full_name, role, is_active, is_verified)
        VALUES (
            'instructor@university.edu',
            'instructor',
            '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4aVQWMt7wYmjNy7.',
            'Dr. John Smith',
            'instructor',
            true,
            true
        )
    """)

    # Insert program coordinator
    op.execute("""
        INSERT INTO users (email, username, hashed_password, full_name, role, is_active, is_verified)
        VALUES (
            'coordinator@university.edu',
            'coordinator',
            '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4aVQWMt7wYmjNy7.',
            'Dr. Jane Doe',
            'coordinator',
            true,
            true
        )
    """)

    # ==========================================================================
    # Insert Departments
    # ==========================================================================
    op.execute("""
        INSERT INTO departments (code, name, description, head_id)
        VALUES
            ('CS', 'Department of Computer Science', 'Computer Science and Information Technology', 1),
            ('EE', 'Department of Electrical Engineering', 'Electrical and Electronic Engineering', 1),
            ('ME', 'Department of Mechanical Engineering', 'Mechanical and Manufacturing Engineering', 1)
    """)

    # ==========================================================================
    # Insert Programs
    # ==========================================================================
    op.execute("""
        INSERT INTO programs (code, name, description, department_id, degree_level, total_credits, duration_years, coordinator_id, accreditation_status, accreditation_body)
        VALUES
            ('BSCS', 'Bachelor of Science in Computer Science', 'Comprehensive computer science program covering software development, algorithms, and systems', 1, 'Bachelor', 130, 4, 3, 'Accredited', 'ABET'),
            ('BSEE', 'Bachelor of Science in Electrical Engineering', 'Electrical engineering program with focus on electronics and power systems', 2, 'Bachelor', 135, 4, 3, 'Accredited', 'ABET'),
            ('BSME', 'Bachelor of Science in Mechanical Engineering', 'Mechanical engineering covering thermodynamics, mechanics, and design', 3, 'Bachelor', 132, 4, 3, 'Accredited', 'ABET')
    """)

    # ==========================================================================
    # Insert Graduate Attributes (ABET-aligned)
    # ==========================================================================
    op.execute("""
        INSERT INTO graduate_attributes (code, name, description, program_id, category, attainment_target, weight, order_index)
        VALUES
            ('GA1', 'Problem Solving', 'An ability to identify, formulate, and solve complex engineering problems', 1, 'Technical', 0.70, 1.0, 1),
            ('GA2', 'Design', 'An ability to apply engineering design to produce solutions that meet specified needs', 1, 'Technical', 0.70, 1.0, 2),
            ('GA3', 'Communication', 'An ability to communicate effectively with a range of audiences', 1, 'Professional', 0.70, 1.0, 3),
            ('GA4', 'Ethics', 'An ability to recognize ethical and professional responsibilities', 1, 'Professional', 0.70, 1.0, 4),
            ('GA5', 'Teamwork', 'An ability to function effectively on a team', 1, 'Professional', 0.70, 1.0, 5),
            ('GA6', 'Experimentation', 'An ability to develop and conduct appropriate experimentation and data analysis', 1, 'Technical', 0.70, 1.0, 6),
            ('GA7', 'Lifelong Learning', 'An ability to acquire and apply new knowledge as needed', 1, 'Professional', 0.70, 1.0, 7)
    """)

    # ==========================================================================
    # Insert Program Learning Outcomes
    # ==========================================================================
    op.execute("""
        INSERT INTO program_learning_outcomes (code, name, description, program_id, bloom_level, attainment_target, weight, order_index)
        VALUES
            ('PLO1', 'Computing Fundamentals', 'Apply knowledge of computing fundamentals, algorithms, and mathematics', 1, 'apply', 0.70, 1.0, 1),
            ('PLO2', 'Problem Analysis', 'Analyze complex computing problems and identify solutions using computing principles', 1, 'analyze', 0.70, 1.0, 2),
            ('PLO3', 'Solution Design', 'Design and implement computing-based solutions meeting requirements', 1, 'create', 0.70, 1.0, 3),
            ('PLO4', 'Communication Skills', 'Communicate effectively in professional computing contexts', 1, 'apply', 0.70, 1.0, 4),
            ('PLO5', 'Professional Ethics', 'Apply ethical principles and professional responsibilities in computing practice', 1, 'apply', 0.70, 1.0, 5),
            ('PLO6', 'Teamwork', 'Function effectively as a member or leader of a software development team', 1, 'apply', 0.70, 1.0, 6)
    """)

    # ==========================================================================
    # Insert Courses
    # ==========================================================================
    op.execute("""
        INSERT INTO courses (code, name, description, program_id, credits, lecture_hours, lab_hours, semester_offered)
        VALUES
            ('CS101', 'Introduction to Programming', 'Fundamentals of programming using Python', 1, 3, 2, 2, 1),
            ('CS201', 'Data Structures', 'Fundamental data structures and algorithms', 1, 4, 3, 2, 3),
            ('CS301', 'Database Systems', 'Relational database design and SQL', 1, 3, 2, 2, 5),
            ('CS302', 'Software Engineering', 'Software development methodologies and practices', 1, 3, 3, 0, 5),
            ('CS401', 'Operating Systems', 'Operating system concepts and implementation', 1, 3, 3, 2, 6),
            ('CS402', 'Computer Networks', 'Network protocols and architecture', 1, 3, 2, 2, 6)
    """)

    # ==========================================================================
    # Insert Course Learning Outcomes
    # ==========================================================================
    # CS101 CLOs
    op.execute("""
        INSERT INTO course_learning_outcomes (code, name, description, course_id, bloom_level, attainment_target, weight, order_index)
        VALUES
            ('CS101-CLO1', 'Basic Syntax', 'Understand and apply basic programming syntax and constructs', 1, 'apply', 0.70, 1.0, 1),
            ('CS101-CLO2', 'Problem Decomposition', 'Decompose problems into smaller, manageable components', 1, 'analyze', 0.70, 1.0, 2),
            ('CS101-CLO3', 'Simple Programs', 'Design and implement simple programs using functions and control structures', 1, 'create', 0.70, 1.0, 3),
            ('CS101-CLO4', 'Debugging', 'Debug and test programs systematically', 1, 'evaluate', 0.70, 1.0, 4)
    """)

    # CS201 CLOs
    op.execute("""
        INSERT INTO course_learning_outcomes (code, name, description, course_id, bloom_level, attainment_target, weight, order_index)
        VALUES
            ('CS201-CLO1', 'Data Structure Concepts', 'Understand fundamental data structure concepts', 2, 'understand', 0.70, 1.0, 1),
            ('CS201-CLO2', 'Algorithm Analysis', 'Analyze time and space complexity of algorithms', 2, 'analyze', 0.70, 1.0, 2),
            ('CS201-CLO3', 'DS Implementation', 'Implement common data structures (lists, trees, graphs)', 2, 'apply', 0.70, 1.0, 3),
            ('CS201-CLO4', 'Algorithm Design', 'Design efficient algorithms for computational problems', 2, 'create', 0.70, 1.0, 4),
            ('CS201-CLO5', 'Algorithm Selection', 'Select appropriate data structures for given problems', 2, 'evaluate', 0.70, 1.0, 5)
    """)

    # CS301 CLOs
    op.execute("""
        INSERT INTO course_learning_outcomes (code, name, description, course_id, bloom_level, attainment_target, weight, order_index)
        VALUES
            ('CS301-CLO1', 'Relational Model', 'Understand the relational data model and normalization', 3, 'understand', 0.70, 1.0, 1),
            ('CS301-CLO2', 'SQL Queries', 'Write complex SQL queries for data manipulation', 3, 'apply', 0.70, 1.0, 2),
            ('CS301-CLO3', 'DB Design', 'Design normalized database schemas', 3, 'create', 0.70, 1.0, 3),
            ('CS301-CLO4', 'Query Optimization', 'Analyze and optimize database performance', 3, 'analyze', 0.70, 1.0, 4)
    """)

    # ==========================================================================
    # Insert CLO-PLO Mappings
    # ==========================================================================
    op.execute("""
        INSERT INTO clo_plo_mappings (clo_id, plo_id, contribution_level, weight)
        VALUES
            -- CS101 mappings
            (1, 1, 3, 1.0),  -- CLO1 -> PLO1 (high)
            (2, 2, 2, 1.0),  -- CLO2 -> PLO2 (medium)
            (3, 3, 3, 1.0),  -- CLO3 -> PLO3 (high)
            (4, 2, 2, 1.0),  -- CLO4 -> PLO2 (medium)

            -- CS201 mappings
            (5, 1, 3, 1.0),  -- DS concepts -> PLO1
            (6, 2, 3, 1.0),  -- Algorithm analysis -> PLO2
            (7, 1, 2, 1.0),  -- DS implementation -> PLO1
            (8, 3, 3, 1.0),  -- Algorithm design -> PLO3
            (9, 2, 2, 1.0),  -- Algorithm selection -> PLO2

            -- CS301 mappings
            (10, 1, 2, 1.0), -- Relational model -> PLO1
            (11, 1, 3, 1.0), -- SQL -> PLO1
            (12, 3, 3, 1.0), -- DB design -> PLO3
            (13, 2, 3, 1.0)  -- Query optimization -> PLO2
    """)

    # ==========================================================================
    # Insert PLO-GA Mappings
    # ==========================================================================
    op.execute("""
        INSERT INTO plo_ga_mappings (plo_id, ga_id, contribution_level, weight)
        VALUES
            (1, 1, 3, 1.0),  -- PLO1 -> GA1 (Problem Solving)
            (2, 1, 3, 1.0),  -- PLO2 -> GA1 (Problem Solving)
            (3, 2, 3, 1.0),  -- PLO3 -> GA2 (Design)
            (4, 3, 3, 1.0),  -- PLO4 -> GA3 (Communication)
            (5, 4, 3, 1.0),  -- PLO5 -> GA4 (Ethics)
            (6, 5, 3, 1.0)   -- PLO6 -> GA5 (Teamwork)
    """)

    # ==========================================================================
    # Insert Semesters
    # ==========================================================================
    op.execute(f"""
        INSERT INTO semesters (name, code, academic_year, start_date, end_date, is_current)
        VALUES
            ('Fall 2024', 'F2024', '2024-2025', '2024-09-01', '2024-12-20', true),
            ('Spring 2024', 'S2024', '2023-2024', '2024-01-15', '2024-05-15', false),
            ('Fall 2023', 'F2023', '2023-2024', '2023-09-01', '2023-12-20', false)
    """)

    # ==========================================================================
    # Insert Course Offerings
    # ==========================================================================
    op.execute("""
        INSERT INTO course_offerings (course_id, semester_id, section, instructor_id, max_enrollment)
        VALUES
            (1, 1, 'A', 2, 45),  -- CS101 Fall 2024
            (2, 1, 'A', 2, 40),  -- CS201 Fall 2024
            (3, 1, 'A', 2, 35),  -- CS301 Fall 2024
            (4, 1, 'A', 2, 30)   -- CS302 Fall 2024
    """)


def downgrade() -> None:
    """Remove seed data."""

    # Delete in reverse order due to foreign key constraints
    op.execute("DELETE FROM course_offerings WHERE id <= 4")
    op.execute("DELETE FROM semesters WHERE id <= 3")
    op.execute("DELETE FROM plo_ga_mappings WHERE id <= 6")
    op.execute("DELETE FROM clo_plo_mappings WHERE id <= 13")
    op.execute("DELETE FROM course_learning_outcomes WHERE id <= 13")
    op.execute("DELETE FROM courses WHERE id <= 6")
    op.execute("DELETE FROM program_learning_outcomes WHERE id <= 6")
    op.execute("DELETE FROM graduate_attributes WHERE id <= 7")
    op.execute("DELETE FROM programs WHERE id <= 3")
    op.execute("DELETE FROM departments WHERE id <= 3")
    op.execute("DELETE FROM users WHERE id <= 3")
