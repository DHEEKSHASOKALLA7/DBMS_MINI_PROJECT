# 🛡️ Disaster Response Management System
## Full-Stack Database Management Project

A comprehensive disaster response management system built with Flask (Python) backend and modern HTML/CSS/JavaScript frontend. This project demonstrates complete database operations including CRUD, stored procedures, functions, views, triggers, and complex queries.

---

## 📋 Table of Contents
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation & Setup](#installation--setup)
- [Database Schema](#database-schema)
- [Usage Guide](#usage-guide)
- [Evaluation Rubric Coverage](#evaluation-rubric-coverage)
- [API Endpoints](#api-endpoints)

---

## ✨ Features

### 🔐 Authentication & Authorization
- Secure login/signup with PBKDF2-HMAC-SHA256 password hashing
- Role-based access control (Admin, Coordinator, Field_Worker, Student)
- Session management with Flask sessions
- Password reset functionality

### 📊 Dashboard
- Real-time statistics cards (Events, Areas, Individuals, Teams, Donations)
- Interactive database views (Event Dashboard, Critical Areas, Team Resources)
- Stored procedure execution with parameter input
- Complex query runner (Nested, Join, Aggregate queries)

### 🛠️ CRUD Management
- Full Create, Read, Update, Delete operations for all tables
- Dynamic form generation based on table schema
- Admin-only write protection
- Real-time table browsing with 100+ record support

### 📚 Documentation
- Interactive ER Diagram (Mermaid.js)
- Complete relational schema documentation
- Normalization analysis (1NF, 2NF, 3NF)
- Feature overview (Procedures, Functions, Views, Triggers)
- User privilege matrix

### 🔍 Advanced SQL Features
- **5 Stored Procedures**: GetTeamsByEvent, AddIndividual, GenerateEventReport, CheckResources, GetIndividualsBySeverity
- **2 Functions**: CountIndividuals, AreaSeverity
- **3 Views**: vw_event_dashboard, vw_critical_areas, vw_team_resources
- **5 Triggers**: High donation logging, resource validation, audit trails
- **Complex Queries**: Nested queries, multi-table joins, aggregate functions

---

## 🛠️ Technology Stack

### Backend
- **Flask 2.3.2** - Python web framework
- **mysql-connector-python 8.1.0** - MySQL database driver
- **Python 3.x** - Core language

### Frontend
- **Bootstrap 5.3** - UI framework
- **Vanilla JavaScript** - Dynamic interactions
- **Mermaid.js 10** - ER diagram rendering
- **Jinja2** - Template engine

### Database
- **MySQL 8.x** - Relational database
- **9 Core Tables** - EMERGENCY_EVENT, AFFECTED_AREA, AFFECTED_INDIVIDUAL, TASK, EVENT_RESPONSE, TEAM, EVACUATION, RESOURCES, DONATION
- **3 Auxiliary Tables** - USER, AUDIT_LOG, DONATION_LOG

---

## 📁 Project Structure

```
DBMS_MINIPROJECT/
│
├── app.py                      # Flask application (main backend)
├── Final.sql                   # Complete database schema + data
├── requirements.txt            # Python dependencies
│
├── templates/                  # HTML templates (Jinja2)
│   ├── layout.html            # Base layout with navbar
│   ├── login.html             # Login page
│   ├── signup.html            # Registration page
│   ├── forgot.html            # Password reset
│   ├── dashboard.html         # Main dashboard with stats & views
│   ├── manage.html            # CRUD management interface
│   └── docs.html              # Documentation & ER diagram
│
├── main.py                     # Desktop Tkinter app (optional)
├── tkinter_app_modern.py      # Desktop UI alternative
└── update_password.py         # CLI password update tool
```

---

## 🚀 Installation & Setup

### 1. Prerequisites
- Python 3.8 or higher
- MySQL 8.0 or higher
- pip (Python package manager)

### 2. Clone & Install
```powershell
# Navigate to project directory
cd C:\Users\Chetan\OneDrive\Desktop\PES\DBMS_MINIPROJECT

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Database Setup
```sql
-- Run the SQL script to create database and populate data
mysql -u root -p < Final.sql

-- OR use MySQL Workbench to execute Final.sql

-- Verify installation
USE DisasterResponseDB;
SHOW TABLES;
```

### 4. Configure Database Connection
Set environment variable for database host (default: 'localhost'):

**PowerShell:**
```powershell
$env:DB_HOST='localhost'
```

**Linux/Mac:**
```bash
export DB_HOST='localhost'
```

### 5. Run the Application
```powershell
# Start Flask server
python app.py

# Server will start at: http://127.0.0.1:5000
```

### 6. Default Login Credentials
```
Username: admin_raj
Role: Admin
Password: (Not set - login without password or use signup to create new user)

# Create admin account via signup with Admin role
# Then use update_password.py to set password for existing users
```

---

## 🗄️ Database Schema

### Core Entities (9 Tables)

1. **EMERGENCY_EVENT** - Disaster incidents
   - EMG_ID (PK), DISASTER_TYPE, START_DATE

2. **AFFECTED_AREA** - Geographic regions impacted
   - AREA_ID (PK), POPULATION, LOCATION, DAMAGE_EXTENT, EMG_ID (FK)

3. **AFFECTED_INDIVIDUAL** - People requiring assistance
   - INDIVIDUAL_ID (PK), NAME, INJURY_TYPE, SEVERITY, AREA_ID (FK)

4. **TASK** - Response activities
   - TASK_ID (PK), TASK_NAME

5. **EVENT_RESPONSE** - M:N relationship (Task ↔ Event)
   - TASK_ID (PK, FK), EMG_ID (PK, FK)

6. **TEAM** - Response teams
   - TEAM_ID (PK), TEAM_NAME, TEAM_LEADER, EQUIPMENT, PERSONNEL, TASK_ID (FK)

7. **EVACUATION** - Evacuation operations
   - EVA_ID (PK), TRANSPORT, LOCATION, DESTINATION, TEAM_ID (FK), AREA_ID (FK)

8. **RESOURCES** - Team equipment/supplies
   - RES_ID (PK), QUANTITY, TYPE, TEAM_ID (FK)

9. **DONATION** - Financial/material contributions
   - DONATION_ID (PK), NAME, TYPE, AMOUNT, AREA_ID (FK)

### Normalization
✅ **3NF Compliant** (Third Normal Form)
- All tables have atomic values (1NF)
- No partial dependencies (2NF)
- No transitive dependencies (3NF)

---

## 📖 Usage Guide

### 1. Login & Authentication
1. Navigate to `http://127.0.0.1:5000`
2. Click "Sign Up" to create new account
3. Select role (Admin, Coordinator, Field_Worker, Student)
4. Enter credentials and create account
5. Login with username and password

### 2. Dashboard
- **Statistics Cards**: View real-time counts and totals
- **Database Views**: Click buttons to load pre-defined views
- **Stored Procedures**: Execute procedures with parameter prompts
- **Complex Queries**: Run advanced SQL queries with results display

### 3. Manage (CRUD Operations)
- Navigate to **Manage** from navbar
- Select table to manage
- **Create**: Click "Create New" button (Admin only)
- **Read**: View all records in table
- **Update**: Click "Edit" button on any row (Admin only)
- **Delete**: Click "Delete" button with confirmation (Admin only)

### 4. Documentation
- Navigate to **Docs** from navbar
- View ER Diagram (interactive Mermaid diagram)
- Browse Relational Schema table
- Read Normalization analysis
- Check feature lists (Procedures, Functions, Views, Triggers)

---

## 🎯 Evaluation Rubric Coverage

### ✅ ER Diagram (2 Marks)
- Interactive Mermaid.js diagram in `/docs`
- Shows all 9 entities with relationships
- Includes cardinality (1:1, 1:N, M:N)

### ✅ Relational Schema (Correct Mapping)
- Complete schema documentation in `/docs`
- All tables with primary/foreign keys listed
- Attribute types specified

### ✅ Normal Form (3NF)
- Detailed normalization analysis in `/docs`
- 1NF, 2NF, 3NF compliance explained with examples

### ✅ Users Creation/Varied Privileges (With GUI)
- Signup page creates users with role selection
- Role-based access: Admin (full), Coordinator (limited), Field_Worker (basic), Student (read-only)
- GUI-based user management in `/manage`

### ✅ Triggers (With GUI)
- 5 triggers implemented (high donation log, resource validation, audit trails)
- Trigger logs viewable in dashboard
- DONATION_LOG and AUDIT_LOG tables track trigger actions

### ✅ Procedures/Functions (With GUI)
- **5 Stored Procedures** callable from dashboard with parameter input
- **2 Functions** executable via dashboard
- Results displayed in formatted tables

### ✅ Create Operations (All tables created)
- All 9 core + 3 auxiliary tables created via `/manage`
- Dynamic form generation for any table
- Admin-protected create operations

### ✅ Read Operations (With GUI)
- View all records for any table via `/manage`
- Dashboard views for common queries
- Search and filter capabilities

### ✅ Update Operations (With GUI)
- Edit any record via `/manage`
- Dynamic form pre-filled with current values
- Validation and error handling

### ✅ Delete Operations (With GUI)
- Delete records with confirmation dialog
- Cascade constraints respected
- Admin-only protection

### ✅ Queries based on Application functionality
- **1 Nested Query with GUI**: Teams in most affected disaster (`/api/query/affected_teams`)
- **1 Join Query with GUI**: Disaster statistics with 4-table LEFT JOIN (`/api/query/disaster_stats`)
- **1 Aggregate Query with GUI**: Below-average donations with subquery (`/api/query/below_avg_donations`)

---

## 🔌 API Endpoints

### Authentication
```
POST   /api/login          - User login
POST   /api/signup         - User registration
POST   /api/forgot         - Password reset
GET    /api/me             - Get current user
POST   /api/logout         - Logout
```

### Dashboard Data
```
GET    /api/stats          - Statistics (counts, totals)
GET    /api/view/<name>    - Database views (event_dashboard, critical_areas, team_resources)
POST   /api/proc/<name>    - Execute stored procedure
GET    /api/data           - Sample data rows
```

### CRUD Operations
```
GET    /api/table/<table>/columns  - Get table schema
GET    /api/table/<table>          - Read records (limit 200)
POST   /api/table/<table>          - Create record (Admin only)
PUT    /api/table/<table>          - Update record (Admin only)
DELETE /api/table/<table>          - Delete record (Admin only)
```

### Complex Queries
```
GET    /api/query/disaster_stats       - Join + Aggregate query
GET    /api/query/affected_teams       - Nested query
GET    /api/query/below_avg_donations  - Aggregate + Subquery
```

---

## 🎨 UI Screenshots

### Dashboard
- Modern card-based design with gradient background
- Real-time statistics display
- Interactive view selection
- Query execution with tabular results

### Manage Page
- Table selection interface
- Dynamic CRUD forms
- Responsive data tables
- Admin access controls

### Docs Page
- Interactive ER diagram
- Comprehensive schema documentation
- Normalization analysis
- Feature matrix

---

## 🔒 Security Features

- **Password Hashing**: PBKDF2-HMAC-SHA256 with salt
- **Role-Based Access**: Admin/Coordinator/Field_Worker/Student roles
- **Session Management**: Secure Flask sessions
- **SQL Injection Protection**: Parameterized queries
- **CSRF Protection**: (Recommended: Add Flask-WTF for production)

---

## 📝 Notes

### Database Host Configuration
The default database host is `'project'`. If your MySQL runs on `localhost`, set environment variable:
```powershell
$env:DB_HOST='localhost'
```

### Password Column
If the `USER` table doesn't have `PASSWORD` column, the app will fall back to username-only authentication with a warning. To enable password auth:
```sql
ALTER TABLE USER ADD COLUMN PASSWORD VARCHAR(255);
```

### Desktop Alternative
The project includes a Tkinter-based desktop application (`main.py`, `tkinter_app_modern.py`) as an alternative to the web interface.

---

## 👥 Authors

**Chetan**  
PES University - DBMS Mini Project

---

## 📄 License

This project is created for educational purposes as part of DBMS coursework.

---

## 🙏 Acknowledgments

- Flask documentation
- Bootstrap team
- Mermaid.js contributors
- MySQL community

---

**Last Updated**: November 15, 2025
