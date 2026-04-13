# Camera Attendance - Automatic Marking Setup

## Overview
The camera attendance system now automatically marks attendance when faces are recognized. This eliminates the need for manual attendance marking after registration.

## Features
✅ **Real-time Face Recognition**: Continuous camera feed analysis  
✅ **Automatic Attendance Marking**: Marks attendance in database when a recognized face is detected  
✅ **Duplicate Prevention**: Uses 5-minute cooldown to prevent marking same person multiple times  
✅ **Live Recognition Log**: Shows recognized faces in real-time  
✅ **Confidence Score**: Displays confidence level of each recognition  
✅ **Toast Notifications**: Instant feedback when attendance is marked  

## How It Works

### 1. System Architecture
```
Camera Feed (Live Video)
    ↓
Face Detection (Haar Cascade)
    ↓
Face Recognition (Compare with trained faces)
    ↓
Confidence Check (If > 85%)
    ↓
API Call → Flask Server
    ↓
Database Update (Mark Attendance)
```

### 2. Configuration Parameters
Edit `recognize.py` to adjust:

```python
FACE_THRESHOLD = 2000           # Lower = stricter matching (range: 1000-3000)
CONFIDENCE_THRESHOLD = 0.85     # Required confidence level (0-1)
ATTENDANCE_COOLDOWN = 300       # Seconds between marking same person (300 = 5 min)
```

## Setup Instructions

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

The `requests` library has been added to requirements.txt for HTTP API calls.

### Step 2: Register Faces
1. Go to Dashboard → "Register Face"
2. Enter name and capture images (at least 10-20 images per person)
3. Press SPACE to capture, Q to finish

### Step 3: Start Attendance System
1. Ensure Flask server is running:
   ```bash
   python app.py
   ```
   Server will run on `http://localhost:5000`

2. Open browser to `http://localhost:5000`

3. Click "Camera Attendance" button

4. Click "Start Face Recognition"

5. Allow camera access when prompted

6. A camera window will open showing:
   - Live video feed
   - Detected faces with confidence scores
   - Names of recognized people (in green)
   - Unknown faces (in orange)

### Step 4: Monitor Attendance
- **Web UI**: Shows recognized faces in real-time with timestamps
- **Recognition Log**: Live list of detected faces
- **Toast Notifications**: Confirmations when attendance is marked
- **Database**: Check dashboard to see marked records

## How Automatic Marking Works

### Recognition Process
1. **Face Detection**: Haar Cascade detects faces in camera feed every frame
2. **Face Recognition**: Compares detected face with all trained faces
3. **Confidence Calculation**: Calculates matching confidence level
4. **API Call**: If confidence > 85%, sends attendance mark request to Flask
5. **Cooldown Check**: Prevents duplicate marking for same person within 5 minutes
6. **Database Update**: Inserts attendance record with timestamp

### Attendance Record Details Stored
- Employee Name
- Date (YYYY-MM-DD)
- Time (HH:MM:SS)
- Status (Present)
- Employee ID (linked from database)

## Log Files

Recognition activities are logged in `recognition.log`:
```
2024-01-15 10:30:45,123 - INFO - ✓ Attendance marked for John
2024-01-15 10:31:20,456 - INFO - Loaded 15 images for John
2024-01-15 10:45:00,789 - INFO - Attendance marked skipped - cooldown active
```

## Troubleshooting

### Issue: "Could not connect to API"
**Solution**: 
- Ensure Flask server is running
- Check Flask runs on port 5000
- Verify `http://localhost:5000` is accessible

### Issue: Faces not recognized correctly
**Solution**:
- Re-register faces with varied angles and lighting
- Adjust `FACE_THRESHOLD` value (lower = stricter)
- Increase `CONFIDENCE_THRESHOLD` for stricter matching

### Issue: Duplicate attendance marking
**Solution**:
- Increase `ATTENDANCE_COOLDOWN` value
- Current: 300 seconds (5 minutes)
- Adjustment example: `ATTENDANCE_COOLDOWN = 600` (10 minutes)

### Issue: Faces always marked as "Unknown"
**Solution**:
- Check if faces are registered in `/dataset/` folder
- Ensure images are in proper format (.jpg, .png)
- Run registration again for that person
- Verify Flask is running and accessible

### Issue: Camera not opening
**Solution**:
```bash
# Check if camera is accessible
python -c "import cv2; cap = cv2.VideoCapture(0); print(cap.isOpened())"
```
- Results: `True` = working, `False` = not accessible
- Check camera permissions in Windows/OS settings
- If using remote camera, update `cv2.VideoCapture(0)` to appropriate device number

## API Endpoint Details

### Mark Attendance Endpoint
```
POST /api/mark-attendance
Content-Type: application/json

Body: {"name": "John Doe"}

Response Success (200):
{
    "success": true,
    "message": "Attendance marked for John Doe"
}

Response Error (400):
{
    "success": false,
    "message": "Already marked present today"
}
```

## Performance Optimization

For better performance on slower computers:

```python
# In recognize.py, modify:
recognition_interval = 5  # Process every 5th frame instead of 3rd
frame_count += 1
if frame_count % recognition_interval == 0:
    markAttendanceAPI(name)
```

## Stopping Recognition

### Method 1: Press ESC
Press ESC key in the camera window to gracefully stop

### Method 2: Web UI
Click "Stop Recognition" button on the web interface

### Method 3: Terminal
Press Ctrl+C in the terminal running recognize.py

## Viewing Marked Attendance

### Dashboard
Dashboard shows today's statistics:
- Present Today count
- Absent count
- Attendance percentage

### Attendance Records
Scroll down to see detailed attendance records with:
- Employee names
- Date and time of marking
- Status (Present)

### Export
Click "Export CSV" to download attendance data

## Integration with Dashboard

The attendance marked via camera is automatically:
- Stored in SQLite database
- Reflected in dashboard statistics (within 30 seconds)
- Exportable via CSV download
- Accessible via API endpoints

## Security Notes

⚠️ **Current Setup** (Development):
- Flask running in debug mode
- No authentication on recognition endpoint
- Suitable for internal/local use only

For **Production Deployment**:
1. Disable Flask debug mode
2. Add authentication tokens
3. Use HTTPS
4. Implement rate limiting on `/api/mark-attendance`
5. Add IP whitelisting
6. Use environment variables for configuration

## Advanced Configuration

### Using Different Face Detector
Replace Haar Cascade with DNN-based detector for better accuracy:

```python
# In recognize.py
# Download face detection model (DNN)
import cv2

net = cv2.dnn.readNetFromCaffe(
    'deploy.prototxt',
    'res10_300x300_ssd_iter_140000.caffemodel'
)

# Use in detection loop
blob = cv2.dnn.blobFromImage(frame, 1.0, (300, 300), [104, 117, 123], False, False)
net.setInput(blob)
detections = net.forward()
```

## Statistics

Each session tracks:
- Number of unique faces recognized
- Total recognitions in session
- Failed recognition attempts
- API call success/failure rate
- Average confidence score

## Future Enhancements

Potential improvements:
- Real-time WebSocket updates instead of polling
- Better face recognition algorithm (Face Recognition library)
- Multi-face detection and simultaneous marking
- Web camera stream to dashboard
- Email notifications on attendance
- Face spoofing detection
- Liveness detection

## Support

For issues or questions:
1. Check `recognition.log` for error details
2. Verify Flask server status
3. Test camera with: `python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera Failed')"`
4. Check network connectivity: `ping localhost`

---

**Last Updated**: January 2024  
**System Version**: 1.1  
**Python Version**: 3.7+  
**OpenCV Version**: 4.0+
