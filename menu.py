"""
Smart Attendance System - Helper Menu
Easy way to test and troubleshoot camera issues
"""

import os
import sys
import subprocess

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_menu():
    clear_screen()
    print("=" * 70)
    print("SMART ATTENDANCE SYSTEM - CAMERA HELPER MENU")
    print("=" * 70)
    print("\nCamera Issues? Use this menu to diagnose and fix.\n")
    print("Available Options:")
    print("-" * 70)
    print("1. Test if camera is accessible")
    print("2. Test face recognition directly (without web)")
    print("3. Start Flask server (for web interface)")
    print("4. Open dashboard in browser")
    print("5. Test camera device numbers (0-4)")
    print("6. View error logs")
    print("7. Check Python and OpenCV versions")
    print("8. View troubleshooting guide")
    print("9. View complete help")
    print("0. Exit")
    print("-" * 70)
    return input("\nSelect option (0-9): ").strip()

def test_camera():
    print("\nRunning camera diagnostics...")
    print("=" * 70)
    os.system("python test_camera.py")
    input("\nPress Enter to continue...")

def test_face_recognition():
    print("\nStarting face recognition test...")
    print("=" * 70)
    print("Actions:")
    print("  • SPACE - Test recognition on current frame")
    print("  • ESC - Exit test")
    print("=" * 70)
    os.system("python test_face_recognition.py")
    input("\nPress Enter to continue...")

def start_flask():
    print("\nStarting Flask Server...")
    print("=" * 70)
    print("Flask will run on: http://localhost:5000")
    print("Keep this terminal open while using the web interface")
    print("Press Ctrl+C to stop\n")
    input("Press Enter to start Flask...")
    os.system("python app.py")

def open_dashboard():
    print("\nOpening dashboard in browser...")
    print("=" * 70)
    print("Make sure Flask is running in another terminal!")
    print("If Firefox/Chrome doesn't open automatically,")
    print("manually open: http://localhost:5000\n")
    input("Press Enter to open dashboard...")
    
    import webbrowser
    webbrowser.open('http://localhost:5000')
    print("Dashboard should open in your default browser.")
    input("Press Enter to continue...")

def test_device_numbers():
    print("\nTesting camera device numbers...")
    print("=" * 70)
    os.system("""python -c "
import cv2
print('Testing camera devices 0-4...')
print('-' * 40)
found = False
for i in range(5):
    cap = cv2.VideoCapture(i)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    if cap.isOpened():
        ret, frame = cap.read()
        if ret:
            print(f'✓ Device {i}: ACCESSIBLE ({frame.shape[1]}x{frame.shape[0]})')
            found = True
        else:
            print(f'✗ Device {i}: Opened but cannot read frames')
        cap.release()
    else:
        print(f'✗ Device {i}: Not accessible')

if not found:
    print()
    print('No accessible cameras found!')
    print('Troubleshooting:')
    print('  1. Check camera is connected')
    print('  2. Close Zoom/Teams/Discord')
    print('  3. Check Windows Settings > Privacy > Camera')
"
    """)
    input("\nPress Enter to continue...")

def view_logs():
    print("\nRecognition Log (last 30 lines):")
    print("=" * 70)
    if os.path.exists('recognition.log'):
        os.system("powershell -Command \"Get-Content recognition.log -Tail 30\"")
    else:
        print("No recognition.log file found yet.")
        print("Run face recognition first to generate logs.")
    input("\nPress Enter to continue...")

def check_versions():
    print("\nSystem Information:")
    print("=" * 70)
    os.system("""python -c "
import sys
import cv2
print(f'Python Version: {sys.version}')
print(f'OpenCV Version: {cv2.__version__}')

import numpy as np
print(f'NumPy Version: {np.__version__}')

try:
    import flask
    print(f'Flask Version: {flask.__version__}')
except:
    print('Flask Version: Not installed')

try:
    import requests
    print(f'Requests Version: {requests.__version__}')
except:
    print('Requests Version: Not installed')
"
    """)
    input("\nPress Enter to continue...")

def show_troubleshooting():
    print("\nMost Common Camera Issues:")
    print("=" * 70)
    print("""
❌ ISSUE: "Cannot access camera"
   ✓ FIX: 
     1. Settings → Privacy → Camera → ON
     2. Close other camera apps (Zoom, Teams)
     3. Run: python test_camera.py

❌ ISSUE: Camera works elsewhere but not here
   ✓ FIX:
     1. Close ALL other apps using camera
     2. Restart VS Code
     3. Try: python test_face_recognition.py

❌ ISSUE: "Failed to read frame"
   ✓ FIX:
     1. Update camera driver (Device Manager)
     2. Restart computer
     3. Try different USB port (if external)

❌ ISSUE: Camera works but faces not recognized
   ✓ FIX:
     1. Register faces first (Register Face button)
     2. Use good lighting
     3. Capture images from different angles
     4. Try: python test_face_recognition.py

❌ ISSUE: Flask won't start
   ✓ FIX:
     1. Check port 5000 not in use
     2. Kill any old Python processes
     3. Run: netstat -ano | findstr :5000
""")
    input("\nPress Enter to continue...")

def show_help():
    print("\nCOMPLETE HELP GUIDE:")
    print("=" * 70)
    print("""
QUICK START:
============

1. Test Camera Works:
   → Option 1: Test if camera is accessible
   
2. Register Faces (if not done):
   → Start Flask (Option 3)
   → Open Dashboard (Option 4)
   → Click "Register Face"
   → Capture 10-20 images per person

3. Test Face Recognition:
   → Option 2: Test face recognition directly
   → Stand in front of camera
   → Press SPACE to test

4. Use Web Interface:
   → Option 3: Start Flask
   → Option 4: Open Dashboard
   → Click "Camera Attendance"
   → Click "Start Face Recognition"
   → Wait for camera to open


TROUBLESHOOTING STEPS:
=====================

Step 1: Check Camera Access
   → Option 1: Test if camera is accessible
   Look for: "✓ Camera 0: ACCESSIBLE"

Step 2: Check Device Number  
   → Option 5: Test camera device numbers
   If device 0 fails, note which works (e.g., device 1)

Step 3: Edit recognize.py
   If device 1 works:
   - Line 126: cap = cv2.VideoCapture(0)
   - Change to: cap = cv2.VideoCapture(1)

Step 4: Test Again
   → Option 2: Test face recognition directly
   Camera window should appear

Step 5: Check Logs
   → Option 6: View error logs
   Look for error messages


TIPS:
=====

• Close Zoom/Teams/Discord before testing
  (Only one app can use camera!)

• Make sure Flask is running before opening dashboard
  Do this in a separate terminal (Option 3)

• Run test_face_recognition.py without needing Flask
  Good for testing just the camera

• If camera device 0 doesn't work, try 1, 2, 3, etc.
  Use Option 5 to find which works


FILES CREATED TO HELP:
======================

test_camera.py
  → Complete camera diagnostics
  → Check which device number works
  → See camera resolution and FPS

test_face_recognition.py  
  → Test face recognition directly
  → No Flask/web needed
  → See recognized faces in real-time

CAMERA_FIX.md
  → Quick fix guide for camera issues
  → Common problems and solutions

CAMERA_TROUBLESHOOTING.md
  → Detailed troubleshooting guide
  → Advanced solutions
  → Windows settings instructions


NEXT STEPS:
===========

Option 1: All tests passing?
   → Use web interface (Option 3-4)
   → Start recording attendance!

Option 2: Still having issues?
   → Check CAMERA_TROUBLESHOOTING.md
   → Post error from logs (Option 6)
   → Check Windows permissions


DOCUMENTATION:
===============

START_HERE.md
  Quick user-friendly guide

CAMERA_FIX.md (READ THIS!)
  Fixes for camera not opening

CAMERA_TROUBLESHOOTING.md
  Complete troubleshooting guide

QUICK_START.md
  How to use the system

CAMERA_ATTENDANCE_SETUP.md
  Detailed setup instructions
""")
    input("\nPress Enter to continue...")

def main():
    while True:
        choice = show_menu()
        
        if choice == '1':
            test_camera()
        elif choice == '2':
            test_face_recognition()
        elif choice == '3':
            start_flask()
        elif choice == '4':
            open_dashboard()
        elif choice == '5':
            test_device_numbers()
        elif choice == '6':
            view_logs()
        elif choice == '7':
            check_versions()
        elif choice == '8':
            show_troubleshooting()
        elif choice == '9':
            show_help()
        elif choice == '0':
            print("\nGoodbye! 👋")
            sys.exit(0)
        else:
            input("Invalid option. Press Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nExiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        input("Press Enter to continue...")
