"""
Camera Diagnostics Script - Test if camera is accessible
Run this to verify your camera works before using face recognition
"""

import cv2
import sys

print("=" * 60)
print("CAMERA DIAGNOSTICS")
print("=" * 60)

# Test 1: Check OpenCV version
print(f"\n✓ OpenCV Version: {cv2.__version__}")

# Test 2: Try to access camera with device 0
print("\nTesting Camera Device 0...")
try:
    cap = cv2.VideoCapture(0)
    
    if cap.isOpened():
        print("✓ Camera 0: ACCESSIBLE")
        
        # Try to read a frame
        ret, frame = cap.read()
        if ret:
            print(f"✓ Frame Read: SUCCESS ({frame.shape[1]}x{frame.shape[0]})")
        else:
            print("✗ Frame Read: FAILED")
        
        cap.release()
    else:
        print("✗ Camera 0: NOT ACCESSIBLE")
        print("  Try using different device number...")
        
        # Test other device numbers
        for i in range(1, 5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                print(f"  ✓ Found camera at device {i}")
                cap.release()
                
except Exception as e:
    print(f"✗ Error accessing camera: {e}")
    sys.exit(1)

# Test 3: Check camera settings
print("\nChecking Camera Properties...")
cap = cv2.VideoCapture(0)
if cap.isOpened():
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    print(f"  Resolution: {width}x{height}")
    print(f"  FPS: {fps}")
    cap.release()

# Test 4: Haarcascade availability
print("\nChecking Face Detection Model...")
try:
    cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    if cascade.empty():
        print("✗ Haarcascade: NOT FOUND")
    else:
        print("✓ Haarcascade: LOADED")
except Exception as e:
    print(f"✗ Haarcascade Error: {e}")

print("\n" + "=" * 60)
print("TROUBLESHOOTING TIPS:")
print("=" * 60)
print("""
✓ Camera accessible?
  → Proceed to face recognition

✗ Camera NOT accessible?
  
  1. CHECK PERMISSIONS:
     - Settings → Privacy → Camera
     - Make sure Python/VS Code has camera permission
     
  2. CLOSE OTHER APPS:
     - Zoom, Teams, Discord, OBS, etc.
     - Only one app can use camera at a time
     
  3. TRY ANOTHER DEVICE:
     - Edit recognize.py line 126:
     - Change: cap = cv2.VideoCapture(0)
     - Try:    cap = cv2.VideoCapture(1)
     - Or:     cap = cv2.VideoCapture(2)
     
  4. UPDATE CAMERA DRIVER:
     - Device Manager → Cameras
     - Right-click → Update Driver
     
  5. CHECK USB CONNECTION (if external):
     - Try different USB port
     - Use USB 2.0/3.0 cable
     - Check cable connection

6. RESTART COMPUTER:
   - Sometimes Windows needs restart to
     properly detect camera
""")

print("\n✓ Diagnostics Complete!")
