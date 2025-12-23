# OBE Attainment Analysis System - User Manual

## Table of Contents

1. [Introduction](#introduction)
2. [Getting Started](#getting-started)
3. [Dashboard Overview](#dashboard-overview)
4. [Managing Programs](#managing-programs)
5. [Managing Courses](#managing-courses)
6. [Learning Outcomes](#learning-outcomes)
7. [Assessments and Scores](#assessments-and-scores)
8. [Attainment Analysis](#attainment-analysis)
9. [Reports](#reports)
10. [Student Management](#student-management)
11. [Settings](#settings)
12. [Troubleshooting](#troubleshooting)

---

## 1. Introduction

The OBE Attainment Analysis System is a comprehensive software solution designed to help educational institutions implement and monitor Outcome-Based Education (OBE) effectively. This system enables you to:

- Define and manage learning outcomes at multiple levels (CLO, PLO, GA)
- Track student performance and calculate attainment
- Generate insights and recommendations using AI
- Create reports for accreditation and continuous improvement

### Who Should Use This System?

- **Program Coordinators:** Manage program-level outcomes and oversee attainment
- **Instructors:** Enter assessment data and track course-level outcomes
- **Department Heads:** Monitor program performance across courses
- **Quality Assurance Staff:** Generate accreditation reports
- **Administrators:** Manage users and system settings

---

## 2. Getting Started

### Logging In

1. Open your web browser and navigate to the system URL
2. Enter your email address and password
3. Click **Sign In**

If you don't have an account, contact your system administrator.

### First-Time Setup

Upon first login, you should:

1. Update your profile information
2. Change your default password
3. Familiarize yourself with the dashboard

### Navigation

The main navigation sidebar includes:

- **Dashboard:** Overview of key metrics
- **Programs:** Manage academic programs
- **Courses:** Manage courses and offerings
- **Outcomes:** Define CLOs, PLOs, and GAs
- **Analysis:** View attainment analysis
- **Reports:** Generate and download reports
- **Students:** Manage student data
- **Settings:** Configure system preferences

---

## 3. Dashboard Overview

The dashboard provides a quick overview of your institution's OBE status.

### Key Performance Indicators (KPIs)

- **Overall Attainment:** Aggregate attainment across all programs
- **Active Courses:** Number of courses currently running
- **Total Students:** Number of enrolled students
- **CLOs Achieved:** Percentage of CLOs meeting targets

### Charts and Visualizations

1. **PLO Attainment Chart:** Bar chart showing attainment for each PLO
2. **CLO Distribution:** Radar chart showing CLO performance
3. **Trend Analysis:** Line chart showing attainment trends over time

### Recent Activities

The dashboard shows recent course analyses and system activities.

---

## 4. Managing Programs

### Viewing Programs

1. Click **Programs** in the sidebar
2. View the list of all programs with key metrics
3. Click on a program card to see details

### Creating a New Program

1. Click the **Add Program** button
2. Fill in the required fields:
   - Program Code (e.g., "BSCS")
   - Program Name
   - Department
   - Degree Level
   - Total Credits
   - Duration (years)
3. Click **Save**

### Editing a Program

1. Navigate to the program
2. Click the **Edit** button
3. Modify the necessary fields
4. Click **Save Changes**

### Program Dashboard

Each program has its own dashboard showing:

- Overall PLO attainment
- Course-level attainment summary
- Student enrollment statistics
- Trend analysis

---

## 5. Managing Courses

### Viewing Courses

1. Click **Courses** in the sidebar
2. Use filters to narrow down the list:
   - By Program
   - By Semester
   - By Instructor
3. Click on a course to view details

### Creating a New Course

1. Click **Add Course**
2. Enter course information:
   - Course Code
   - Course Name
   - Description
   - Credits
   - Lecture/Lab Hours
   - Prerequisite courses
3. Assign to a program
4. Click **Save**

### Course Offerings

A course can have multiple offerings (one per semester):

1. Open the course details
2. Click **Add Offering**
3. Select the semester
4. Assign an instructor
5. Set maximum enrollment
6. Click **Save**

---

## 6. Learning Outcomes

### Understanding the Outcome Hierarchy

```
Graduate Attributes (GA)
    └── Program Learning Outcomes (PLO)
            └── Course Learning Outcomes (CLO)
```

### Managing Course Learning Outcomes (CLOs)

1. Navigate to a course
2. Click the **CLOs** tab
3. Click **Add CLO**
4. Enter:
   - CLO Code (e.g., "CLO1")
   - Name
   - Description
   - Bloom's Taxonomy Level
   - Attainment Target (default: 70%)
   - Weight
5. Click **Save**

### Bloom's Taxonomy Levels

Select the appropriate cognitive level:

| Level | Description | Example Verbs |
|-------|-------------|---------------|
| Remember | Recall facts | Define, List, Name |
| Understand | Explain concepts | Describe, Explain, Summarize |
| Apply | Use knowledge | Apply, Demonstrate, Solve |
| Analyze | Break down information | Analyze, Compare, Contrast |
| Evaluate | Make judgments | Assess, Critique, Evaluate |
| Create | Produce new work | Design, Develop, Create |

### Mapping CLOs to PLOs

1. Open the course's CLO list
2. Click **Mapping** on a CLO
3. Select related PLOs
4. Set contribution level (1-3):
   - 1: Low contribution
   - 2: Medium contribution
   - 3: High contribution
5. Click **Save Mapping**

### Managing Program Learning Outcomes (PLOs)

1. Navigate to a program
2. Click the **PLOs** tab
3. Click **Add PLO**
4. Define the PLO with similar fields as CLOs
5. Map PLOs to Graduate Attributes

---

## 7. Assessments and Scores

### Creating Assessments

1. Navigate to a course offering
2. Click the **Assessments** tab
3. Click **Add Assessment**
4. Enter:
   - Assessment Name
   - Type (Exam, Quiz, Assignment, Project, Lab, etc.)
   - Maximum Score
   - Weight (percentage of total grade)
   - Due Date
   - Formative/Summative flag
5. Click **Save**

### Mapping Assessments to CLOs

1. Open the assessment
2. Click **Add Component**
3. Select the CLO being assessed
4. Set the maximum score for this component
5. Click **Save**

### Entering Student Scores

#### Manual Entry

1. Open the assessment
2. Click **Enter Scores**
3. Enter scores for each student
4. Click **Save Scores**

#### Bulk Import

1. Open the assessment
2. Click **Import Scores**
3. Download the template
4. Fill in scores in Excel
5. Upload the completed file
6. Review and confirm

### Viewing Score Statistics

Each assessment shows:

- Average score
- Standard deviation
- Distribution histogram
- Highest/Lowest scores

---

## 8. Attainment Analysis

### CLO Attainment

1. Navigate to **Analysis**
2. Select a course offering
3. View CLO attainment results

#### Calculation Methods

- **Direct Method:** Average of all normalized scores
- **Threshold Method:** Percentage of students above passing threshold
- **Weighted Method:** Weighted average considering assessment weights

#### Attainment Levels

| Level | Percentage | Color |
|-------|------------|-------|
| Excellent | ≥85% | Green |
| Good | ≥70% | Yellow-Green |
| Satisfactory | ≥60% | Yellow |
| Needs Improvement | <60% | Red |

### PLO Attainment

1. Select a program
2. Select a semester
3. View aggregated PLO attainment

PLO attainment is calculated by aggregating CLO attainments based on:
- CLO-PLO mapping weights
- Contribution levels

### Trend Analysis

1. Click **Trend Analysis**
2. Select a PLO or GA
3. Select the date range
4. View the trend chart

Trends show:
- Attainment values over time
- Trend direction (improving/declining)
- Growth rate

### AI-Powered Insights

1. Open any attainment view
2. Click **Get Insights**
3. Review:
   - Strengths identified
   - Areas of concern
   - Recommended actions
   - Predicted impact

---

## 9. Reports

### Report Types

| Report | Description | Audience |
|--------|-------------|----------|
| Program Attainment | Comprehensive PLO analysis | Coordinators |
| Course Attainment | Detailed CLO analysis | Instructors |
| Student Progress | Individual student tracking | Advisors |
| Trend Analysis | Historical performance | Administrators |
| Accreditation | ABET-compliant documentation | QA Staff |
| Improvement Plan | Action items and recommendations | All |

### Generating a Report

1. Navigate to **Reports**
2. Select report type
3. Configure parameters:
   - Program/Course
   - Semester/Date range
   - Output format (PDF, Excel, CSV)
4. Click **Generate**
5. Wait for processing
6. Download when ready

### Report Contents

**Program Attainment Report includes:**
- Executive summary
- PLO attainment table
- CLO-PLO mapping matrix
- Statistical analysis
- Trend charts
- Recommendations

### Scheduling Reports

1. Click **Schedule Report**
2. Select frequency (Weekly, Monthly, Semester-end)
3. Configure recipients
4. Click **Save Schedule**

---

## 10. Student Management

### Viewing Students

1. Click **Students** in sidebar
2. View student list with filters
3. Click on a student for details

### Student Profile

Each student profile shows:
- Personal information
- Enrolled courses
- Individual CLO attainment
- Aggregated PLO attainment
- At-risk indicators

### At-Risk Students

The system automatically flags students who:
- Have attainment below 60%
- Show declining trends
- Are missing assessments

To view at-risk students:
1. Click **Students**
2. Filter by "At Risk"
3. Review and take action

### Personalized Recommendations

For at-risk students, the system provides:
- Identified weak areas
- Suggested study resources
- Recommended activities
- Peer tutoring connections

---

## 11. Settings

### Profile Settings

Update your personal information:
- Full Name
- Email
- Phone
- Profile Picture

### OBE Configuration

Configure calculation settings:
- Attainment threshold (default: 70%)
- Excellence threshold (default: 85%)
- Warning threshold (default: 60%)
- Calculation method preference
- Include formative assessments toggle

### Notification Settings

Configure alerts for:
- At-risk student notifications
- Report completion alerts
- Weekly digest emails
- Monthly summary reports

### Security Settings

Manage your account security:
- Change password
- Enable two-factor authentication
- View active sessions
- Manage API keys

---

## 12. Troubleshooting

### Common Issues

#### Cannot Log In
- Verify your email and password
- Check if your account is active
- Try resetting your password
- Contact administrator if issues persist

#### Data Not Showing
- Check your filter settings
- Verify you have access permissions
- Refresh the page
- Clear browser cache

#### Report Generation Fails
- Check if all required data is entered
- Verify date range is valid
- Try generating a smaller report
- Contact support if issue persists

#### Calculation Discrepancies
- Verify all scores are entered
- Check CLO-PLO mappings
- Review weight configurations
- Use the calculation log to trace issues

### Getting Help

- **In-app Help:** Click the help icon (?) for contextual help
- **User Guide:** Access this manual from Settings
- **Support Portal:** Submit tickets at support.university.edu
- **Email Support:** help@university.edu
- **Phone Support:** +1-234-567-8900 (Mon-Fri, 9AM-5PM)

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Ctrl/Cmd + K | Quick search |
| Ctrl/Cmd + S | Save current form |
| Ctrl/Cmd + P | Print current page |
| Esc | Close modal/dialog |

---

## Appendix A: Glossary

| Term | Definition |
|------|------------|
| **CLO** | Course Learning Outcome - specific skills/knowledge from a course |
| **PLO** | Program Learning Outcome - broader outcomes for a degree program |
| **GA** | Graduate Attribute - overarching competencies expected of graduates |
| **Attainment** | Percentage of students achieving the learning outcome |
| **Mapping** | Relationship between CLOs, PLOs, and GAs |
| **Bloom's Taxonomy** | Framework for classifying cognitive learning levels |
| **OBE** | Outcome-Based Education |
| **ABET** | Accreditation Board for Engineering and Technology |

---

## Appendix B: Best Practices

### Defining Good CLOs
1. Use action verbs aligned with Bloom's Taxonomy
2. Make them measurable and observable
3. Ensure they are achievable within the course
4. Align with program PLOs

### Effective Assessment Design
1. Map each assessment component to specific CLOs
2. Use multiple assessment types
3. Balance formative and summative assessments
4. Provide clear rubrics

### Continuous Improvement
1. Review attainment data each semester
2. Identify patterns and trends
3. Implement targeted interventions
4. Document changes and track impact

---

**Version:** 1.0.0
**Last Updated:** December 2024
**Document Owner:** OBE Analysis Team
