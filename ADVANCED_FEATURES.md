# Advanced Features & Integration Guide

## 🎯 Full Feature Set

### 1. **Face Recognition Integration** (Advanced)

Run face recognition camera for automatic attendance marking:

```bash
python face_recognition_engine.py
```

**Features:**
- Real-time face detection and recognition
- Automatic attendance marking
- Visual feedback on camera
- No duplicate marks per day

**How it works:**
1. Camera captures faces
2. Compares with trained dataset
3. Automatically marks attendance
4. Shows name on screen

### 2. **Statistics & Reports**

#### Employee Attendance Summary
```bash
curl http://localhost:5000/api/attendance-report?start_date=2024-01-01&end_date=2024-01-31
```

Returns employee-wise attendance count for the period.

#### Daily Statistics
```bash
curl http://localhost:5000/api/stats
```

Returns today's attendance metrics.

### 3. **Data Export Options**

#### CSV Export (via UI)
- Select date
- Click "Export CSV"
- Opens file dialog

#### Programmatic Export
```python
import requests

response = requests.get(
    'http://localhost:5000/api/export-attendance',
    params={'date': '2024-01-15'}
)
with open('attendance.csv', 'wb') as f:
    f.write(response.content)
```

### 4. **Database Operations**

#### View All Attendance Records
```bash
curl http://localhost:5000/api/attendance?date=2024-01-15
```

#### Get All Employees
```bash
curl http://localhost:5000/api/employees
```

---

## 🔧 Integration Examples

### JavaScript/Frontend Integration

```javascript
// Mark attendance via API
async function markAttendanceCustom(name) {
    const response = await fetch('/api/mark-attendance', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name: name})
    });
    return await response.json();
}

// Get statistics
async function getStats() {
    const response = await fetch('/api/stats');
    return await response.json();
}

// Export attendance
function exportData(date) {
    window.location.href = `/api/export-attendance?date=${date}`;
}
```

### Python Integration

```python
import requests

BASE_URL = 'http://localhost:5000/api'

# Mark attendance
def mark_attendance(name):
    response = requests.post(
        f'{BASE_URL}/mark-attendance',
        json={'name': name}
    )
    return response.json()

# Add employee
def add_employee(name):
    response = requests.post(
        f'{BASE_URL}/add-employee',
        json={'name': name}
    )
    return response.json()

# Get stats
def get_stats():
    response = requests.get(f'{BASE_URL}/stats')
    return response.json()

# Usage
print(mark_attendance('John Doe'))
print(add_employee('Jane Smith'))
print(get_stats())
```

### cURL Commands

```bash
# Check stats
curl http://localhost:5000/api/stats

# Get attendance for date
curl "http://localhost:5000/api/attendance?date=2024-01-15"

# Mark attendance
curl -X POST http://localhost:5000/api/mark-attendance \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe"}'

# Add employee
curl -X POST http://localhost:5000/api/add-employee \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane Smith"}'

# Export attendance
curl "http://localhost:5000/api/export-attendance?date=2024-01-15" -o attendance.csv

# Delete record
curl -X DELETE http://localhost:5000/api/delete-record/1

# Get employees
curl http://localhost:5000/api/employees

# Get attendance report
curl "http://localhost:5000/api/attendance-report?start_date=2024-01-01&end_date=2024-01-31"
```

---

## 🚀 Advanced Customization

### Custom API Endpoint

Add this to `app.py`:

```python
@app.route('/api/custom-report', methods=['POST'])
def custom_report():
    """Custom reporting endpoint"""
    data = request.json
    start_date = data.get('start_date')
    end_date = data.get('end_date')
    department = data.get('department', '')
    
    # Your custom logic here
    return jsonify({'status': 'success', 'data': []})
```

### Scheduled Tasks

Run scheduled exports every day:

```python
from apscheduler.schedulers.background import BackgroundScheduler
import atexit

def export_daily():
    # Export logic here
    print("Daily export completed")

scheduler = BackgroundScheduler()
scheduler.add_job(func=export_daily, trigger="cron", hour=17, minute=30)
scheduler.start()

atexit.register(lambda: scheduler.shutdown())
```

### Email Notifications

```python
import smtplib
from email.mime.text import MIMEText

def send_attendance_report(email_list, date):
    # Your email logic here
    pass
```

---

## 📊 Analytics & Insights

### Get Monthly Report
```python
import requests
from datetime import datetime, timedelta

def get_monthly_report(month_year):
    year, month = month_year.split('-')
    start = f'{year}-{month}-01'
    end = f'{year}-{month}-31'
    
    response = requests.get(
        'http://localhost:5000/api/attendance-report',
        params={'start_date': start, 'end_date': end}
    )
    return response.json()
```

### Calculate Metrics
```python
def calculate_metrics(employee_name, start_date, end_date):
    response = requests.get(
        'http://localhost:5000/api/attendance-report',
        params={'start_date': start_date, 'end_date': end_date}
    )
    
    data = response.json()
    for emp in data:
        if emp['name'] == employee_name:
            total_days = (datetime.strptime(end_date, '%Y-%m-%d') - 
                         datetime.strptime(start_date, '%Y-%m-%d')).days + 1
            attendance_rate = (emp['days_present'] / total_days) * 100
            return {
                'present': emp['days_present'],
                'total': total_days,
                'percentage': attendance_rate
            }
```

---

## 🔐 API Security Enhancements

### Add API Key Authentication

```python
from functools import wraps
from flask import request, jsonify

API_KEYS = ['your-secret-key-here']

def require_api_key(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        key = request.headers.get('X-API-Key')
        if not key or key not in API_KEYS:
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/secure-endpoint')
@require_api_key
def secure_endpoint():
    return jsonify({'data': 'sensitive'})
```

### Rate Limiting

```python
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/mark-attendance', methods=['POST'])
@limiter.limit("10 per minute")
def mark_attendance():
    # Limited to 10 requests per minute
    pass
```

---

## 📱 Mobile App Integration

### iOS Integration (Swift)

```swift
import Foundation

let url = URL(string: "http://localhost:5000/api/stats")!
var request = URLRequest(url: url)
request.httpMethod = "GET"

URLSession.shared.dataTask(with: request) { data, response, error in
    if let data = data {
        let json = try? JSONSerialization.jsonObject(with: data)
        print(json)
    }
}.resume()
```

### Android Integration (Kotlin)

```kotlin
import com.android.volley.Request
import com.android.volley.toolbox.StringRequest
import com.android.volley.toolbox.Volley

val queue = Volley.newRequestQueue(this)
val url = "http://localhost:5000/api/stats"

val stringRequest = StringRequest(Request.Method.GET, url,
    { response -> Log.d("Response", response) },
    { error -> Log.d("Error", error.toString()) })

queue.add(stringRequest)
```

---

## 🎓 Troubleshooting Advanced Features

### Face Recognition Not Working
1. Check camera permissions
2. Ensure dataset folder has training images
3. Verify face_recognition_engine.py has access to database
4. Check console for error messages

### API Timeout
- Increase Flask timeout in app.py
- Optimize database queries
- Add caching layer (Redis)

### High Memory Usage
- Limit number of concurrent connections
- Optimize database indexes
- Implement connection pooling

---

## 📚 Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [OpenCV Documentation](https://docs.opencv.org/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Bootstrap Documentation](https://getbootstrap.com/docs/)

---

**For more help, check the main README or QUICK_START guide!**
