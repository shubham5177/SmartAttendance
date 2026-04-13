# 📷 Camera Not Opening - Troubleshooting Guide

## Quick Fix (Try These Steps)

### Step 1: Run Camera Diagnostics
```bash
# Activate virtual environment
.venv\Scripts\Activate.ps1

# Run diagnostic script
python test_camera.py
```

This will tell you:
- ✓ Is your camera accessible?
- ✓ What device number to use?
- ✓ Camera resolution & FPS
- ✓ What's blocking the camera

### Step 2: Close Other Camera Apps
Camera can only be used by ONE application at a time!

**Close these apps if running:**
- ❌ Zoom
- ❌ Microsoft Teams
- ❌ Discord
- ❌ Skype
- ❌ OBS Studio
- ❌ WebEx
- ❌ Any other video conferencing
- ❌ Web browsers (if using webcam)

### Step 3: Check Windows Camera Permissions
1. **Settings** → **Privacy & security** → **Camera**
2. Turn ON "Camera" toggle
3. Check Python has permission:
   ```
   Scroll down → "Allow apps to access your camera"
   Make sure Python/VS Code is enabled
   ```

### Step 4: Verify Camera Works
```bash
# Quick test
python -c "import cv2; cap = cv2.VideoCapture(0); print('✓ Camera OK' if cap.isOpened() else '✗ Camera FAILED'); cap.release()"
```

**Output:**
- `✓ Camera OK` → Camera is working!
- `✗ Camera FAILED` → See solutions below

---

## Camera Device Number

If camera device 0 doesn't work, try others:

```bash
# Test device 1
python -c "import cv2; cap = cv2.VideoCapture(1); print('Device 1:', 'OK' if cap.isOpened() else 'FAILED'); cap.release()"

# Test device 2
python -c "import cv2; cap = cv2.VideoCapture(2); print('Device 2:', 'OK' if cap.isOpened() else 'FAILED'); cap.release()"
```

**Found a working device?** Edit `recognize.py`:
```python
# Line 126 - Change from:
cap = cv2.VideoCapture(0)

# To (if device 1 works):
cap = cv2.VideoCapture(1)
```

---

## Common Problems & Solutions

### Problem 1: "Cannot access camera on startup"

**Symptoms:**
- Script exits immediately
- Message: "Cannot access camera device"

**Solutions:**

a) **Check Permissions (Windows)**
   - Settings → Privacy → Camera → ON
   - Restart VS Code
   
b) **Close Camera Blocking Apps**
   ```bash
   # Open Task Manager (Ctrl+Shift+Esc)
   # Kill any video apps (Zoom, Teams, etc.)
   ```

c) **Try Different Device Number**
   ```bash
   # Run diagnostics
   python test_camera.py
   
   # If finds camera on device 1:
   # Edit recognize.py line 126: cap = cv2.VideoCapture(1)
   ```

---

### Problem 2: Camera Works But Face Recognition Doesn't Start

**Check:**
1. Is Flask server running?
   ```bash
   # In another terminal:
   python app.py
   # Should show: "Running on http://localhost:5000"
   ```

2. Is `recognize.py` starting?
   ```bash
   # Run directly (not through web):
   python recognize.py
   ```

3. Check logs:
   ```bash
   # View recognition.log
   type recognition.log
   ```

---

### Problem 3: Camera Opens But No Video or Freezes

**Solutions:**

a) **Update USB Driver**
   - Device Manager → Cameras
   - Right-click your camera
   - "Update driver"

b) **Try Different USB Port** (if external camera)
   - Try USB 2.0 port
   - Try different port on same hub
   - Try direct to computer (not USB hub)

c) **Reduce Frame Rate**
   ```python
   # In recognize.py, add after line 130:
   cap.set(cv2.CAP_PROP_FPS, 15)  # Lower FPS
   ```

d) **Increase Buffer Size**
   ```python
   # In recognize.py, line 128:
   cap.set(cv2.CAP_PROP_BUFFERSIZE, 3)
   ```

---

### Problem 4: Camera Works in One App But Not Others

**Issue:** Camera gets "stuck" with one app

**Solutions:**
1. **Restart Computer** - Most reliable
   
2. **Kill Camera Process**
   ```bash
   # PowerShell - Kill any camera access
   taskkill /F /IM camera* /T 2>$null
   ```

3. **Disable/Re-enable Camera in Device Manager**
   - Device Manager → Cameras → Disconnect
   - Wait 10 seconds
   - Reconnect

---

## Advanced Troubleshooting

### View Camera Capabilities
```bash
# Check what devices and formats your camera supports
python -c "
import cv2
for i in range(5):
    cap = cv2.VideoCapture(i)
    if cap.isOpened():
        print(f'Device {i}:')
        print(f'  Width: {int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))}')
        print(f'  Height: {int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}')
        print(f'  FPS: {cap.get(cv2.CAP_PROP_FPS)}')
        cap.release()
"
```

### Check if Process Holding Camera
```bash
# PowerShell - Find what's using camera
wmic process list brief | findstr -i camera
```

### Reset Camera in Registry (Advanced - Windows Only)
```powershell
# As Administrator
reg delete "HKCU\Software\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\webcam" /f
# Restart computer
```

---

## Step-by-Step Recovery

If camera is completely stuck:

### Option A: Soft Reset
```bash
# 1. Close VS Code
# 2. Kill Python (Ctrl+Shift+Esc → End Task)
# 3. Close all camera apps
# 4. Wait 10 seconds
# 5. Restart Python and try again
```

### Option B: Driver Restart
```bash
# Device Manager → Cameras → Right-click your camera
# Disable device
# Wait 5 seconds
# Enable device
# Try again
```

### Option C: Hard Reset (Last Resort)
```bash
# Restart Computer!
# Windows sometimes needs restart
```

---

## Windows Camera Settings Check

### Verify Settings
1. Windows Settings
2. Privacy & security
3. Camera
4. Turn ON: "Camera"
5. Turn ON: "Let apps access your camera"
6. Scroll: Make sure Python/VS Code is enabled
7. Click: "Clear" button (resets cached permissions)

---

## Test Full Flow

Once camera is working:

```bash
# 1. Run diagnostics
python test_camera.py

# 2. Start Flask server (Terminal 1)
python app.py
# Should show: "Running on http://localhost:5000"

# 3. Open browser (Terminal left open)
# Go to: http://localhost:5000

# 4. Test face recognition directly (Terminal 2)
python recognize.py
# Camera window should appear

# 5. Your face should appear in camera
# Press ESC to stop
```

---

## Permanent Solution

If problem keeps coming back:

### Reinstall OpenCV
```bash
pip uninstall opencv-python -y
pip install opencv-python --upgrade
```

### Check OpenCV Camera Backend
```bash
python -c "import cv2; print(cv2.getBuildInformation())" | findstr -i "camera\|v4l\|dshow"
```

---

## What to Do If Still Stuck

Collect this info and check documentation:

```bash
# 1. Diagnostic output
python test_camera.py > diagnostic.txt

# 2. Logs
type recognition.log > logs.txt

# 3. Python info
python --version

# 4. OpenCV info
python -c "import cv2; print(cv2.__version__)"
```

Then:
- Check [CAMERA_ATTENDANCE_SETUP.md](CAMERA_ATTENDANCE_SETUP.md)
- Review [IMPLEMENTATION_NOTES.md](IMPLEMENTATION_NOTES.md)
- Check Flask is running on port 5000
- Ensure camera is registered (see screenshots)

---

## Quick Checklist

Before reporting issue, verify:

- [ ] `test_camera.py` shows camera is accessible
- [ ] All camera apps closed (Zoom, Teams, etc.)
- [ ] Camera permission enabled in Windows Settings
- [ ] Flask server running (`python app.py`)
- [ ] Tried different camera device number (0, 1, 2)
- [ ] Restarted computer at least once
- [ ] `recognition.log` shows no errors

---

## Camera Recovery Steps (In Order)

Try these in this exact order:

1. **Close all apps** using camera (5 min)
2. **Run diagnostics** (`python test_camera.py`)
3. **Check Windows permissions** (1 min)
4. **Restart VS Code** (2 min)
5. **Try different device number** (2 min)
6. **Update camera driver** (5 min)
7. **Disable/re-enable camera** in Device Manager (2 min)
8. **Restart computer** (Final solution)

---

**If camera still not working after these steps:**
- It's likely a hardware, driver, or Windows permission issue
- Reinstall camera drivers from manufacturer
- Try on different computer if available
- Check if camera works in other apps (Windows Camera app)

---

## Success Indicators

When camera is working properly:

✅ `test_camera.py` shows "Camera 0: ACCESSIBLE"  
✅ Camera window opens when starting recognition  
✅ You see yourself in the camera feed  
✅ Face detection boxes appear (green/orange)  
✅ `recognition.log` shows no camera errors  
✅ Dashboard shows recognized faces in log  

---

**Need more help?** See full documentation at [CAMERA_ATTENDANCE_SETUP.md](CAMERA_ATTENDANCE_SETUP.md)
