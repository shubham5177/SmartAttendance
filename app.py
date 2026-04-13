from flask import Flask, render_template, jsonify, request, send_file
from datetime import datetime, timedelta
import sqlite3
import os
import csv
import io
from functools import wraps
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SECRET_KEY'] = 'attendance-system-2024'
app.config['JSON_SORT_KEYS'] = False

# Database initialization
def init_db():
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    # Create tables if they don't exist
    c.execute('''CREATE TABLE IF NOT EXISTS employees
                 (id INTEGER PRIMARY KEY, name TEXT UNIQUE, status TEXT DEFAULT 'Active')''')
    
    c.execute('''CREATE TABLE IF NOT EXISTS attendance
                 (id INTEGER PRIMARY KEY, employee_id INTEGER, name TEXT, 
                  date TEXT, time TEXT, status TEXT DEFAULT 'Present',
                  FOREIGN KEY(employee_id) REFERENCES employees(id))''')
    
    conn.commit()
    conn.close()

# Load existing attendance data from CSV to database
def load_csv_to_db():
    init_db()
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    # Check if data already loaded
    c.execute("SELECT COUNT(*) FROM attendance")
    if c.fetchone()[0] == 0:
        if os.path.exists('attendance.csv'):
            with open('attendance.csv', 'r') as f:
                for line in f:
                    parts = line.strip().split(',')
                    if len(parts) >= 2:
                        name = parts[0]
                        time_str = parts[1]
                        
                        # Ensure employee exists
                        c.execute("INSERT OR IGNORE INTO employees (name, status) VALUES (?, 'Active')", (name,))
                        c.execute("SELECT id FROM employees WHERE name=?", (name,))
                        emp_id = c.fetchone()[0]
                        
                        # Get today's date
                        today = datetime.now().strftime("%Y-%m-%d")
                        c.execute("INSERT INTO attendance (employee_id, name, date, time, status) VALUES (?, ?, ?, ?, 'Present')",
                                (emp_id, name, today, time_str))
        
        conn.commit()
    conn.close()

@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/api/stats')
def get_stats():
    """Get attendance statistics"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    today = datetime.now().strftime("%Y-%m-%d")
    
    # Today's attendance
    c.execute("SELECT COUNT(*) FROM attendance WHERE date=? AND status='Present'", (today,))
    present_today = c.fetchone()[0]
    
    # Total employees
    c.execute("SELECT COUNT(*) FROM employees WHERE status='Active'")
    total_employees = c.fetchone()[0]
    
    absent_today = total_employees - present_today
    
    # Attendance trend (last 7 days)
    trend = []
    for i in range(6, -1, -1):
        date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        c.execute("SELECT COUNT(*) FROM attendance WHERE date=? AND status='Present'", (date,))
        count = c.fetchone()[0]
        trend.append({
            'date': date,
            'count': count
        })
    
    conn.close()
    
    return jsonify({
        'present_today': present_today,
        'absent_today': absent_today,
        'total_employees': total_employees,
        'attendance_percentage': round((present_today / total_employees * 100) if total_employees > 0 else 0, 2),
        'trend': trend
    })

@app.route('/api/attendance')
def get_attendance():
    """Get attendance records with filtering"""
    date_filter = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    c.execute("""SELECT id, name, date, time, status FROM attendance 
                 WHERE date=? ORDER BY time DESC""", (date_filter,))
    
    records = []
    for row in c.fetchall():
        records.append({
            'id': row[0],
            'name': row[1],
            'date': row[2],
            'time': row[3],
            'timestamp': f"{row[2]} {row[3]}",
            'status': row[4]
        })
    
    conn.close()
    return jsonify(records)

@app.route('/api/employees')
def get_employees():
    """Get all employees"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    c.execute("SELECT id, name, status FROM employees ORDER BY name")
    
    employees = []
    for row in c.fetchall():
        employees.append({
            'id': row[0],
            'name': row[1],
            'status': row[2]
        })
    
    conn.close()
    return jsonify(employees)

@app.route('/api/add-employee', methods=['POST'])
def add_employee():
    """Add new employee"""
    data = request.json
    name = data.get('name', '').strip()
    
    if not name:
        return jsonify({'success': False, 'message': 'Name required'}), 400
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    try:
        c.execute("INSERT INTO employees (name, status) VALUES (?, 'Active')", (name,))
        conn.commit()
        return jsonify({'success': True, 'message': 'Employee added successfully'})
    except sqlite3.IntegrityError:
        return jsonify({'success': False, 'message': 'Employee already exists'}), 400
    finally:
        conn.close()

@app.route('/api/mark-attendance', methods=['POST'])
def mark_attendance():
    """Mark attendance for employee"""
    data = request.json
    name = data.get('name', '').strip()
    
    if not name:
        return jsonify({'success': False, 'message': 'Name required'}), 400
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now().strftime("%H:%M:%S")
    
    # Check if already marked today
    c.execute("SELECT id FROM attendance WHERE name=? AND date=? AND status='Present'", (name, today))
    if c.fetchone():
        conn.close()
        return jsonify({'success': False, 'message': 'Already marked present today'}), 400
    
    # Ensure employee exists
    c.execute("INSERT OR IGNORE INTO employees (name, status) VALUES (?, 'Active')", (name,))
    c.execute("SELECT id FROM employees WHERE name=?", (name,))
    emp_id = c.fetchone()[0]
    
    # Insert attendance
    c.execute("INSERT INTO attendance (employee_id, name, date, time, status) VALUES (?, ?, ?, ?, 'Present')",
            (emp_id, name, today, now))
    
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': f'Attendance marked for {name}'})

@app.route('/api/export-attendance', methods=['GET'])
def export_attendance():
    """Export attendance to CSV"""
    date_filter = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    c.execute("SELECT name, date, time, status FROM attendance WHERE date=? ORDER BY time", (date_filter,))
    records = c.fetchall()
    conn.close()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Employee Name', 'Date', 'Time', 'Status'])
    
    for record in records:
        writer.writerow(record)
    
    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'attendance_{date_filter}.csv'
    )

@app.route('/api/delete-record/<int:record_id>', methods=['DELETE'])
def delete_record(record_id):
    """Delete attendance record"""
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    c.execute("DELETE FROM attendance WHERE id=?", (record_id,))
    conn.commit()
    conn.close()
    
    return jsonify({'success': True, 'message': 'Record deleted'})

@app.route('/api/delete-employee/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """Delete an employee"""
    try:
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        
        # Get employee name for verification
        c.execute("SELECT name FROM employees WHERE id=?", (employee_id,))
        result = c.fetchone()
        
        if not result:
            conn.close()
            return jsonify({'success': False, 'message': 'Employee not found'}), 404
        
        employee_name = result[0]
        
        # Delete all attendance records for this employee
        c.execute("DELETE FROM attendance WHERE employee_id=?", (employee_id,))
        
        # Delete the employee
        c.execute("DELETE FROM employees WHERE id=?", (employee_id,))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Employee {employee_name} deleted successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/edit-employee/<int:employee_id>', methods=['PUT'])
def edit_employee(employee_id):
    """Edit employee information"""
    try:
        data = request.json
        new_name = data.get('name', '').strip()
        status = data.get('status', 'Active')
        
        if not new_name:
            return jsonify({'success': False, 'message': 'Name is required'}), 400
        
        conn = sqlite3.connect('attendance.db')
        c = conn.cursor()
        
        # Check if employee exists
        c.execute("SELECT name FROM employees WHERE id=?", (employee_id,))
        result = c.fetchone()
        
        if not result:
            conn.close()
            return jsonify({'success': False, 'message': 'Employee not found'}), 404
        
        old_name = result[0]
        
        # Check if new name already exists (excluding current employee)
        c.execute("SELECT id FROM employees WHERE name=? AND id!=?", (new_name, employee_id))
        if c.fetchone():
            conn.close()
            return jsonify({'success': False, 'message': 'Employee with this name already exists'}), 400
        
        # Update employee
        c.execute("UPDATE employees SET name=?, status=? WHERE id=?", (new_name, status, employee_id))
        
        # Update attendance records with new name
        c.execute("UPDATE attendance SET name=? WHERE employee_id=?", (new_name, employee_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': f'Employee updated from {old_name} to {new_name}'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/attendance-report')
def attendance_report():
    """Get attendance report for date range"""
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    if not start_date or not end_date:
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    
    conn = sqlite3.connect('attendance.db')
    c = conn.cursor()
    
    # Get employee attendance summary
    c.execute("""SELECT name, COUNT(*) as days_present 
                 FROM attendance 
                 WHERE date BETWEEN ? AND ? AND status='Present'
                 GROUP BY name ORDER BY days_present DESC""", (start_date, end_date))
    
    data = []
    for row in c.fetchall():
        data.append({'name': row[0], 'days_present': row[1]})
    
    conn.close()
    return jsonify(data)

@app.route('/api/face-recognition-status')
def face_recognition_status():
    """Check if face recognition is available"""
    try:
        import cv2
        dataset_path = "dataset"
        user_count = len([d for d in os.listdir(dataset_path) if os.path.isdir(os.path.join(dataset_path, d))])
        
        return jsonify({
            'available': True,
            'camera_accessible': True,
            'trained_users': user_count,
            'message': f'Face recognition available with {user_count} trained users'
        })
    except Exception as e:
        return jsonify({
            'available': False,
            'camera_accessible': False,
            'error': str(e)
        })

@app.route('/face-register')
@app.route('/register')
@app.route('/register.html')
def face_register():
    """Serve face registration page"""
    return render_template('face_register.html')

@app.route('/face-recognize')
@app.route('/recognize')
@app.route('/recognize.html')
def face_recognize():
    """Serve face recognition page"""
    return render_template('face_recognize.html')

@app.route('/api/start-face-registration', methods=['POST'])
def start_face_registration():
    """Start face registration process"""
    data = request.json
    name = data.get('name', '').strip()
    
    if not name:
        return jsonify({'success': False, 'message': 'Name is required'}), 400
    
    try:
        # Import and run registration logic
        import subprocess
        import sys
        
        # Run register.py with the name as argument
        result = subprocess.run([
            sys.executable, 'register.py', name
        ], capture_output=True, text=True, cwd=os.getcwd())
        
        if result.returncode == 0:
            # Ensure user exists in database after successful registration
            conn = sqlite3.connect('attendance.db')
            c = conn.cursor()
            c.execute("INSERT OR IGNORE INTO employees (name, status) VALUES (?, 'Active')", (name,))
            conn.commit()
            conn.close()
            return jsonify({'success': True, 'message': f'Face registered for {name}'})
        else:
            return jsonify({'success': False, 'message': f'Registration failed: {result.stderr}'}), 500
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/start-face-recognition')
def start_face_recognition():
    """Start face recognition process"""
    try:
        # Import and run recognition logic
        import subprocess
        import sys
        
        # Run recognize.py in background
        subprocess.Popen([
            sys.executable, 'recognize.py'
        ], cwd=os.getcwd())
        
        return jsonify({'success': True, 'message': 'Face recognition started'})
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    try:
        init_db()
        load_csv_to_db()
        logger.info("✓ Database initialized successfully")
        logger.info("✓ Starting Attendance Management System")
        logger.info("✓ Dashboard available at: http://localhost:5000")
        app.run(debug=True, host='0.0.0.0', port=5000)
    except Exception as e:
        logger.error(f"✗ Error starting application: {str(e)}")
        raise
