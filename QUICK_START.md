# QUICK START GUIDE

## 🚀 Getting Started in 3 Minutes

### Step 1: Install Dependencies
```bash
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install all required packages
pip install -r requirements.txt
```

### Step 2: Run the Dashboard
```bash
python app.py
```

### Step 3: Open in Browser
```
http://localhost:5000
```

---

## 📊 Dashboard Features

### 1. **Statistics Dashboard**
- Total employees count
- Present today count
- Absent today count
- Attendance percentage

### 2. **Real-time Charts**
- **Pie Chart**: Today's attendance (Present vs Absent)
- **Line Chart**: 7-day attendance trend

### 3. **Attendance Management**
- Mark attendance manually
- Mark attendance using camera (NEW!)
- Filter by date
- View records
- Delete records
- Export to CSV

### 4. **Employee Directory**
- Add new employees
- View all employees
- Status indicators

### 5. **Camera Attendance** (NEW!)
- Register faces
- Real-time face recognition
- Automatic attendance marking
- Live recognition log

---

## 🎯 Key Tasks

### Mark Attendance Manually
1. Click **"Mark Attendance"** button
2. Select employee name
3. Click **"Mark Present"**

### Register Face for Camera Attendance (NEW!)
1. Click **"Register Face"** button on dashboard
2. Enter name
3. Position face in camera view
4. Press SPACE to capture images (capture 10-20 images from different angles)
5. Press Q to finish when done

### Mark Attendance with Camera (NEW!)
1. Make sure faces are registered (see "Register Face" above)
2. Click **"Camera Attendance"** button on dashboard
3. Click **"Start Face Recognition"**
4. A camera window will open
5. Recognized faces will automatically mark attendance
6. Press ESC in the camera window to stop

### Add Employee
1. Click **"+"** in Employee Directory
2. Enter name
3. Click **"Add Employee"**

### Filter by Date
1. Change date in date picker
2. Table updates automatically

### Export Data
1. Select date
2. Click **"Export CSV"**

---

## 🔐 Database

The system uses SQLite3 (built-in to Python)
- Database file: `attendance.db`
- Automatically created on first run
- Imports data from `attendance.csv` automatically

---

## 📷 Camera Attendance Setup

### Prerequisites
- Registered faces in `/dataset/` folder
- Flask server running
- Camera/webcam access enabled

### Quick Setup
```bash
# 1. Activate virtual environment
.venv\Scripts\Activate.ps1

# 2. Install dependencies (includes requests for API calls)
pip install -r requirements.txt

# 3. Start Flask server
python app.py

# 4. Open browser
# http://localhost:5000

# 5. Register faces (if not done)
# Click "Register Face" button

# 6. Start camera attendance
# Click "Camera Attendance" then "Start Face Recognition"
```

### Features
✅ Real-time face detection and recognition  
✅ Automatic attendance marking in database  
✅ Duplicate prevention (5-minute cooldown)  
✅ Live recognition log with timestamps  
✅ Confidence scores for each detection  
✅ Toast notifications for status updates  

### Configuration
Edit `recognize.py` to adjust:
- `FACE_THRESHOLD = 2000` - Lower for stricter matching
- `CONFIDENCE_THRESHOLD = 0.85` - Required confidence (0-1)
- `ATTENDANCE_COOLDOWN = 300` - Seconds between marking same person

For detailed setup, see [CAMERA_ATTENDANCE_SETUP.md](CAMERA_ATTENDANCE_SETUP.md)

---

## 🎮 Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Ctrl + M** | Mark Attendance |
| **Ctrl + E** | Export CSV |
| **ESC** | Stop Camera Recognition |

---

## 🎨 Customization

### Change Port Number
Edit `app.py` line 157:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

### Change Face Recognition Threshold
Edit `static/style.css` line 1-8:
```css
:root {
    --primary-color: #667eea;      /* Change this */
    --secondary-color: #3498db;    /* Change this */
    ...
}
```

---

## 📁 File Structure

```
open cv/
├── app.py                      # Main application
├── face_recognition_engine.py  # Face recognition module
├── requirements.txt            # Dependencies
├── attendance.csv              # Old data
├── attendance.db              # Database (auto-created)
├── templates/
│   └── dashboard.html         # Web interface
└── static/
    ├── style.css              # Styling
    └── script.js              # JavaScript
```

---

## 🐛 Troubleshooting

### Issue: Port 5000 already in use
**Solution**: Change port in `app.py` or close other apps using port 5000

### Issue: "Module not found" error
**Solution**: Install dependencies: `pip install -r requirements.txt`

### Issue: Database empty
**Solution**: Delete `attendance.db` and restart the app

### Issue: Styles not loading
**Solution**: Hard refresh browser (Ctrl + Shift + R)

---

## 🔄 System Workflow

```
1. Start App
   ↓
2. Flask server runs on localhost:5000
   ↓
3. Dashboard loads in browser
   ↓
4. APIs fetch data from database
   ↓
5. Charts render with real-time data
   ↓
6. Mark attendance / Add employees
   ↓
7. Database updates automatically
   ↓
8. Dashboard refreshes (30 seconds auto-refresh)
```

---

## 📊 Data Flow

```
User Action → JavaScript → API Endpoint → Database → Response → Update UI
```

Example:
```
Click "Mark Attendance" → loadEmployeeDropdown() → /api/employees → 
employees.db → JSON response → Populate dropdown
```

---

## 🚄 Performance Features

- ✅ Auto-refresh every 30 seconds
- ✅ Lazy loading of data
- ✅ Cached API responses
- ✅ Optimized database queries
- ✅ CSS animations are GPU-accelerated
- ✅ Mobile-responsive design

---

## 📱 Mobile Support

The dashboard is fully responsive:
- Desktop: Full layout
- Tablet: Adjusted columns
- Mobile: Stacked layout

---

## 🔒 Security Notes

Current system is for internal use. For production:
1. Add user authentication
2. Use HTTPS
3. Add input validation
4. Implement access control
5. Add data encryption
6. Enable audit logging

---

## 💡 Tips & Tricks

### Bulk Mark Attendance
1. Use API endpoint directly via browser console:
```javascript
fetch('/api/mark-attendance', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name: 'Shubham'})
});
```

### Export Multiple Dates
Change date and click Export CSV multiple times

### View Raw API Data
Open browser console and run:
```javascript
fetch('/api/stats').then(r => r.json()).then(console.log)
```

---

## 📞 Support

For issues:
1. Check DASHBOARD_README.md
2. Review browser console for errors (F12)
3. Check database with SQLite viewer

---

## 🎉 You're All Set!

Your attendance management dashboard is ready!

**Next Steps**:
- [ ] Explore the dashboard
- [ ] Add all employees
- [ ] Configure date filters
- [ ] Set up regular exports
- [ ] Customize colors (optional)
- [ ] Integrate face recognition (optional)

Happy tracking! 📊✨

