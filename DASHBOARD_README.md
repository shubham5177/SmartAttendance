# Attendance Management System - Web Dashboard

A modern, fully-functional web-based attendance management system with an interactive dashboard, real-time charts, and ERP-style interface.

## Features

✨ **Modern Dashboard**
- Responsive design with Bootstrap 5
- Beautiful gradient UI with smooth animations
- Real-time statistics and metrics

📊 **Data Visualization**
- Pie charts for today's attendance (Present/Absent)
- Line charts showing 7-day attendance trends
- Color-coded status indicators
- Interactive tooltips and legends

👥 **Employee Management**
- Add new employees
- View employee directory
- Mark attendance manually
- Employee status tracking

📋 **Attendance Tracking**
- Mark attendance for employees
- Date-wise filtering
- Attendance history records
- Real-time updates

💾 **Data Management**
- Export attendance data to CSV
- Database persistence with SQLite
- Automatic data migration from CSV
- Delete/edit records capability

📱 **Responsive Design**
- Works on desktop, tablet, and mobile
- Touch-friendly interface
- Optimized performance

🎯 **Additional Features**
- 7-day attendance trend analysis
- Attendance percentage calculation
- Keyboard shortcuts (Ctrl+M to mark, Ctrl+E to export)
- Auto-refresh data every 30 seconds
- Department/Team statistics

## Installation & Setup

### 1. Clone or Navigate to Project
```bash
cd c:\Users\SHUBHAM\OneDrive\Desktop\open cv
```

### 2. Create Virtual Environment (if not exists)
```bash
python -m venv .venv
```

### 3. Activate Virtual Environment
```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# Windows Command Prompt
.venv\Scripts\activate.bat
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Application
```bash
python app.py
```

### 6. Access the Dashboard
Open your browser and navigate to:
```
http://localhost:5000
```

## File Structure

```
open cv/
├── app.py                 # Flask application & API endpoints
├── requirements.txt       # Python dependencies
├── attendance.csv         # Legacy attendance data
├── attendance.db          # SQLite database (auto-created)
├── trainer.yml            # Face recognition model
├── recognize.py           # Face recognition script
├── register.py            # Employee registration script
├── train.py              # Model training script
├── templates/
│   └── dashboard.html    # Main dashboard template
└── static/
    ├── style.css         # Styling & animations
    └── script.js         # JavaScript functionality
```

## API Endpoints

### Statistics
- `GET /api/stats` - Get today's attendance statistics

### Attendance
- `GET /api/attendance` - Get attendance records (with date filter)
- `POST /api/mark-attendance` - Mark attendance for employee
- `DELETE /api/delete-record/<id>` - Delete attendance record
- `GET /api/export-attendance` - Export attendance to CSV

### Employees
- `GET /api/employees` - Get all employees
- `POST /api/add-employee` - Add new employee
- `GET /api/attendance-report` - Get attendance report for date range

## Usage

### Mark Attendance
1. Click "Mark Attendance" button
2. Select employee from dropdown
3. Click "Mark Present"

### Add Employee
1. Click the "+" button in Employee Directory
2. Enter employee name
3. Click "Add Employee"

### Filter by Date
1. Select date from the date filter in attendance table
2. Table automatically updates with records for selected date

### Export Data
1. Select desired date
2. Click "Export CSV" button
3. CSV file downloads automatically

## Keyboard Shortcuts

- **Ctrl + M** - Open Mark Attendance dialog
- **Ctrl + E** - Export attendance data

## Dashboard Sections

### Statistics Cards
- Total Employees
- Present Today
- Absent Today
- Attendance Percentage

### Charts
- **Today's Attendance** - Doughnut chart showing Present vs Absent
- **7-Day Trend** - Line chart showing daily attendance trends

### Attendance Records
- Date-wise attendance table
- Employee names and check-in times
- Status badges
- Delete functionality

### Employee Directory
- Active employee list
- Color-coded status indicators
- Quick add employee option

## Features Coming Soon

- 📸 Face recognition integration from recognize.py
- 👨‍💼 Department/Team management
- 📅 Monthly/Yearly reports
- 🏢 Multiple office location support
- 📧 Email notifications
- 🔔 Mobile app
- 🎓 Performance analytics
- 📍 GPS location tracking

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify in `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### Database Issues
Delete `attendance.db` and run the app again to recreate the database.

### Missing Data
Run the app once to auto-migrate data from `attendance.csv` to the database.

## System Requirements

- Python 3.7+
- 100MB disk space
- Modern web browser (Chrome, Firefox, Edge, Safari)
- 512MB RAM minimum

## Security Notes

⚠️ This system includes basic functionality. For production:
- Add user authentication
- Implement role-based access control
- Add HTTPS support
- Set up proper database backups
- Add data validation & sanitization
- Implement audit logging

## Support

For issues or feature requests, refer to the code comments or documentation.

## License

This project is provided as-is for educational and organizational use.

---

**Version**: 1.0.0  
**Last Updated**: April 2024  
**Developed for**: Attendance Management System
