# System Architecture & Data Flow

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     WEB BROWSER (Client)                        │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Dashboard UI                           │  │
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐     │  │
│  │  │ Navbar   │ │ Stats    │ │ Charts   │ │ Forms    │     │  │
│  │  │ Controls │ │ Cards    │ │ (Charts. │ │ Modals   │     │  │
│  │  └──────────┘ └──────────┘ │ js)      │ └──────────┘     │  │
│  │                              └──────────┘                   │  │
│  │              script.js (Event Handlers & API Calls)        │  │
│  │                    style.css (Styling)                      │  │
│  └───────────────────────────────────────────────────────────┘  │
│                            ↓ (HTTP/JSON)                        │
└────────────────┬──────────────────────────────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────────────────────────────┐
│              Flask Backend (Python Web Server)                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              HTTP Request Router                          │  │
│  │  ┌──────────────┬──────────────┬──────────────┐          │  │
│  │  │ /            │ /api/stats   │ /api/mark-  │          │  │
│  │  │ (index)      │              │ attendance  │          │  │
│  │  └──────────────┴──────────────┴──────────────┘          │  │
│  │                                                            │  │
│  │  ┌──────────────────────────────────────────────────────┐ │  │
│  │  │       API Endpoints (RESTful)                        │ │  │
│  │  │  • GET /api/stats                                    │ │  │
│  │  │  • GET /api/attendance                               │ │  │
│  │  │  • POST /api/mark-attendance                         │ │  │
│  │  │  • POST /api/add-employee                            │ │  │
│  │  │  • GET /api/employees                                │ │  │
│  │  │  • DELETE /api/delete-record/<id>                    │ │  │
│  │  │  • GET /api/export-attendance                        │ │  │
│  │  │  • GET /api/attendance-report                        │ │  │
│  │  │  • GET /api/face-recognition-status                  │ │  │
│  │  └──────────────────────────────────────────────────────┘ │  │
│  │                                                            │  │
│  │  ┌──────────────────────────────────────────────────────┐ │  │
│  │  │     Core Logic (Business Logic Layer)                │ │  │
│  │  │  • Attendance marking logic                           │ │  │
│  │  │  • Statistics calculation                             │ │  │
│  │  │  • Data validation & error handling                   │ │  │
│  │  │  • CSV export formatting                              │ │  │
│  │  └──────────────────────────────────────────────────────┘ │  │
│  └───────────────────────────────────────────────────────────┘  │
│                            ↓ (SQL Queries)                      │
└──────────────────┬─────────────────────────────────────────────────┘
                   │
                   ↓
┌─────────────────────────────────────────────────────────────────┐
│                  SQLite3 Database (Data Layer)                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  ┌──────────────────┐      ┌──────────────────┐          │  │
│  │  │  EMPLOYEES Table │      │  ATTENDANCE Table│          │  │
│  │  ├──────────────────┤      ├──────────────────┤          │  │
│  │  │ id (PK)          │      │ id (PK)          │          │  │
│  │  │ name (UNIQUE)    │      │ employee_id (FK) │          │  │
│  │  │ status           │      │ name             │          │  │
│  │  └──────────────────┘      │ date             │          │  │
│  │                             │ time             │          │  │
│  │                             │ status           │          │  │
│  │                             └──────────────────┘          │  │
│  │                                                            │  │
│  │  📁 File: attendance.db (auto-created on first run)      │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘

                    ↓ (Optional)
┌─────────────────────────────────────────────────────────────────┐
│           Face Recognition Engine (face_recognition_engine.py)  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │  • Camera capture & face detection                         │  │
│  │  • Face comparison with trained dataset                    │  │
│  │  • Automatic attendance marking                            │  │
│  │  • Real-time visual feedback                               │  │
│  │  • Duplicate prevention per day                            │  │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow Diagram

### Scenario 1: Mark Attendance (Manual)

```
User clicks "Mark Attendance" 
         ↓
Modal dialog opens → loadEmployeeDropdown() [API: /api/employees]
         ↓
User selects employee & clicks "Mark Present"
         ↓
submitMarkAttendance() → POST /api/mark-attendance
         ↓
Flask validates & inserts into database
         ↓
Response: success/error message
         ↓
Dashboard updates: loadStats() & loadAttendance()
         ↓
Charts & tables re-render with new data
         ↓
✅ Attendance marked!
```

### Scenario 2: View Daily Statistics

```
Page loads → document.addEventListener('DOMContentLoaded')
    ↓
All functions initialize:
  • setCurrentDate()
  • loadStats() → GET /api/stats
  • loadAttendance() → GET /api/attendance
  • loadEmployees() → GET /api/employees
    ↓
Flask queries database:
  • Count present employees
  • Count total employees
  • Calculate percentage
  • Get 7-day trend data
    ↓
JSON response with data
    ↓
JavaScript processes:
  • Updates stat cards
  • Renders pie chart (Chart.js)
  • Renders line chart (Chart.js)
    ↓
Dashboard displays all data
    ↓
Auto-refresh set for 30 seconds
    ↓
✅ Real-time dashboard ready!
```

### Scenario 3: Export Attendance Data

```
User selects date & clicks "Export CSV"
         ↓
exportAttendance() function
         ↓
GET /api/export-attendance?date=2024-04-12
         ↓
Flask queries: SELECT * FROM attendance WHERE date = ?
         ↓
Data formatted to CSV:
  Employee Name, Date, Time, Status
  Shubham, 2024-04-12, 09:15:30, Present
  ...
         ↓
Response sent as file download
         ↓
Browser triggers file download
         ↓
✅ CSV file saved!
```

---

## 📊 Component Interaction Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                    User Interface Layer                       │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  │
│  │ dashboard.html │  │ style.css      │  │ script.js      │  │
│  │ (Structure)    │  │ (Styling)      │  │ (Behavior)     │  │
│  └────────────────┘  └────────────────┘  └────────────────┘  │
│        ↓                    ↓                     ↓            │
│    Renders HTML      Applies CSS           Handles Events     │
└──────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌──────────────────────────────────────────────────────────────┐
│                    API Client Layer                           │
│  JavaScript makes async HTTP requests using fetch API         │
│  ┌────────────────┬────────────────┬────────────────┐        │
│  │  GET Requests  │ POST Requests  │ DELETE Requests│        │
│  │  /api/stats    │ /api/mark...   │ /api/delete..  │        │
│  │  /api/emplo... │ /api/add...    │                │        │
│  └────────────────┴────────────────┴────────────────┘        │
└──────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌──────────────────────────────────────────────────────────────┐
│                   HTTP Network Layer                          │
│  JSON data transfer via HTTP protocols                        │
│  Request/Response cycle over port 5000                        │
└──────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌──────────────────────────────────────────────────────────────┐
│                  Flask Server Layer                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │ Routing      │  │ Logic        │  │ Validation   │        │
│  │ @app.route   │  │ Processing   │  │ Error Handle │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
└──────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌──────────────────────────────────────────────────────────────┐
│                 Database Query Layer                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐        │
│  │ SELECT       │  │ INSERT       │  │ DELETE       │        │
│  │ Queries      │  │ Operations   │  │ Operations   │        │
│  └──────────────┘  └──────────────┘  └──────────────┘        │
└──────────────────────────────────────────────────────────────┘
              ↓              ↓              ↓
┌──────────────────────────────────────────────────────────────┐
│                   SQLite Database Layer                       │
│  ┌──────────────┐                    ┌──────────────┐        │
│  │ Employees    │ ← Foreign Key →    │ Attendance   │        │
│  │ Table        │                    │ Table        │        │
│  └──────────────┘                    └──────────────┘        │
└──────────────────────────────────────────────────────────────┘
```

---

## 📝 Request/Response Flow Example

### Example: Mark Attendance API Call

**CLIENT REQUEST:**
```
POST /api/mark-attendance HTTP/1.1
Host: localhost:5000
Content-Type: application/json
Content-Length: 23

{"name":"Shubham"}
```

**SERVER PROCESSING:**
```python
@app.route('/api/mark-attendance', methods=['POST'])
def mark_attendance():
    1. Parse JSON: data = request.json
    2. Validate: if not name
    3. Query DB: Check if already marked
    4. Insert: INSERT INTO attendance (...)
    5. Commit: conn.commit()
    6. Return: JSON response
```

**SERVER RESPONSE:**
```json
{
    "success": true,
    "message": "Attendance marked for Shubham"
}
```

**CLIENT HANDLING:**
```javascript
if (data.success) {
    1. Show success message
    2. Hide modal
    3. Refresh data: loadStats()
    4. Update UI
}
```

---

## 🔌 API Call Sequence Diagram

```
USER                BROWSER              FLASK SERVER           DATABASE
 │                    │                      │                      │
 │─ Click Button ─→   │                      │                      │
 │                    │─ JavaScript Event ─→ │                      │
 │                    │ fetch('/api/...')    │                      │
 │                    │                      │                      │
 │                    │─ HTTP Request ──────→ │                      │
 │                    │                      │─ Parse Request ───→   │
 │                    │                      │─ Validate Data ───→   │
 │                    │                      │─ Execute Query ───→   │
 │                    │                      │                      │
 │                    │                      │ ← Query Result ───   │
 │                    │                      │─ Process Data ────→   │
 │                    │                      │                      │
 │                    │ ← HTTP Response ──── │                      │
 │                    │ (JSON)               │                      │
 │                    │                      │                      │
 │                    │─ Parse Response ─→   │                      │
 │ ← Update UI ──────│                      │                      │
 │                    │─ Re-render ─→        │                      │
 │                    │                      │                      │
 ✅ Success!
```

---

## 🎯 Module Dependencies

```
app.py
├── Flask (Web Framework)
├── sqlite3 (Database)
├── json (JSON handling)
├── csv (CSV Export)
├── datetime (Date/Time)
└── io (File handling)

templates/dashboard.html
├── Bootstrap 5 (CSS Framework)
├── Chart.js (Charting)
├── Bootstrap Icons (Icons)
└── static/script.js

static/script.js
├── fetch API (HTTP Requests)
├── Chart.js (Charts)
├── DOM API (DOM Manipulation)
└── Browser Storage API

face_recognition_engine.py
├── cv2 (OpenCV)
├── numpy (Arrays)
├── sqlite3 (Database)
└── datetime (Timestamps)
```

---

## 🔐 Security Architecture

```
┌─────────────────────────────────────────┐
│  User Input Validation Layer            │
│  • Check for empty fields               │
│  • Sanitize string inputs               │
│  • Validate data types                  │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Application Logic Layer                │
│  • Business rules verification          │
│  • Duplicate checks                     │
│  • Authorization checks                 │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Database Query Layer                   │
│  • Parameterized queries (SQL injection)│
│  • Transaction management               │
│  • Error handling                       │
└─────────────────────────────────────────┘
              ↓
┌─────────────────────────────────────────┐
│  Data Storage Layer                     │
│  • Persistent data storage              │
│  • Backup capability                    │
│  • Data integrity checks                │
└─────────────────────────────────────────┘
```

---

## 📈 Performance Considerations

```
┌──────────────────────────────────────────┐
│  Frontend Optimization                   │
│  • Chart.js caching                      │
│  • Lazy loading                          │
│  • Event delegation                      │
│  • CSS animations (GPU accelerated)      │
└──────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────┐
│  API Optimization                        │
│  • JSON response caching                 │
│  • Query result caching                  │
│  • Limit depth of data                   │
│  • Pagination support                    │
└──────────────────────────────────────────┘
              ↓
┌──────────────────────────────────────────┐
│  Database Optimization                   │
│  • Indexed columns                       │
│  • Foreign key relationships             │
│  • Query optimization                    │
│  • Connection pooling ready              │
└──────────────────────────────────────────┘
```

---

**System is designed for scalability and maintainability!** 🚀
